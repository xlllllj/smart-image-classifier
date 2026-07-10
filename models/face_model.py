"""人脸识别模型封装 - 使用insightface"""
import os
import numpy as np
from PIL import Image
from typing import List, Tuple, Optional
import cv2

# 设置insightface模型目录为E盘
os.environ['INSIGHTFACE_HOME'] = 'E:/AI_Models/insightface'


class FaceDetector:
    """人脸检测和识别器 - 使用insightface"""
    
    def __init__(self, tolerance: float = 0.4):
        self.tolerance = tolerance
        self.known_faces: List[np.ndarray] = []  # 已知人脸特征
        self.known_face_ids: List[int] = []       # 对应的人脸ID
        self.known_body_embeddings: List[np.ndarray] = []  # 已知身体区域特征
        self._app = None
        self._clip_classifier = None
    
    def _get_app(self):
        """获取insightface应用"""
        if self._app is None:
            try:
                from insightface.app import FaceAnalysis
                
                # 使用E盘的模型目录
                model_root = 'E:/AI_Models/insightface'
                print(f"从 {model_root} 加载insightface模型...")
                
                # 初始化人脸分析器
                self._app = FaceAnalysis(
                    name='buffalo_l',
                    root=model_root,
                    providers=['CPUExecutionProvider']
                )
                self._app.prepare(ctx_id=-1, det_size=(640, 640))
                print("✓ insightface人脸检测器初始化成功")
            except Exception as e:
                print(f"✗ insightface初始化失败: {e}")
                self._app = None
        return self._app
    
    def _get_clip_classifier(self):
        """获取CLIP分类器"""
        if self._clip_classifier is None:
            try:
                from models.clip_model import classifier
                self._clip_classifier = classifier
            except Exception as e:
                print(f"CLIP分类器加载失败: {e}")
        return self._clip_classifier
    
    def _expand_bbox(self, bbox: Tuple[int, int, int, int], img_h: int, img_w: int, scale: float = 2.0) -> Tuple[int, int, int, int]:
        """扩大边界框
        bbox: (x1, y1, x2, y2)
        scale: 扩大倍数
        """
        x1, y1, x2, y2 = bbox
        w = x2 - x1
        h = y2 - y1
        
        # 计算中心点
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        
        # 扩大
        new_w = w * scale
        new_h = h * scale
        
        # 计算新的边界框
        new_x1 = max(0, int(cx - new_w / 2))
        new_y1 = max(0, int(cy - new_h / 2))
        new_x2 = min(img_w, int(cx + new_w / 2))
        new_y2 = min(img_h, int(cy + new_h / 2))
        
        return (new_x1, new_y1, new_x2, new_y2)
    
    def _crop_image(self, image: Image.Image, bbox: Tuple[int, int, int, int]) -> Image.Image:
        """裁剪图片
        bbox: (x1, y1, x2, y2)
        """
        x1, y1, x2, y2 = bbox
        return image.crop((x1, y1, x2, y2))
    
    def _compute_cosine_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """计算余弦相似度"""
        norm1 = embedding1 / np.linalg.norm(embedding1)
        norm2 = embedding2 / np.linalg.norm(embedding2)
        return float(np.dot(norm1, norm2))
    
    def find_matching_face_with_body(self, face_encoding: np.ndarray, body_embedding: np.ndarray) -> Optional[int]:
        """查找匹配的已知人脸（结合身体区域特征）
        1. 先比较身体区域相似度（阈值30%）
        2. 如果身体相似度>30%，进一步比较脸部特征（阈值45%）
        3. 如果脸部特征未达到阈值，使用CLIP比较服装背景（阈值50%）
        """
        if not self.known_faces:
            return None
        
        clip_classifier = self._get_clip_classifier()
        
        # 第一步：比较身体区域相似度
        for i, known_body in enumerate(self.known_body_embeddings):
            body_similarity = self._compute_cosine_similarity(body_embedding, known_body)
            
            if body_similarity > 0.3:  # 身体相似度阈值30%
                # 第二步：进一步比较脸部特征
                known_face = self.known_faces[i]
                face_similarity = self._compute_cosine_similarity(face_encoding, known_face)
                
                if face_similarity > 0.45:  # 人脸特征相似度阈值45%
                    return self.known_face_ids[i]
                
                # 第三步：脸部特征未达到阈值，使用CLIP比较服装背景
                if clip_classifier and body_embedding is not None:
                    # 比较身体区域的CLIP embedding（包含服装、背景等信息）
                    clip_similarity = self._compute_cosine_similarity(body_embedding, known_body)
                    if clip_similarity > 0.5:  # CLIP相似度阈值50%
                        return self.known_face_ids[i]
        
        return None
    
    def find_matching_face(self, face_encoding: np.ndarray) -> Optional[int]:
        """查找匹配的已知人脸（仅使用脸部特征）
        返回: 匹配的人脸ID，如果没有匹配返回None
        """
        if not self.known_faces:
            return None
        
        # 计算余弦相似度
        similarities = []
        for known_face in self.known_faces:
            similarity = self._compute_cosine_similarity(face_encoding, known_face)
            similarities.append(similarity)
        
        # 找到最高的相似度
        max_similarity_idx = np.argmax(similarities)
        max_similarity = similarities[max_similarity_idx]
        
        # 如果相似度大于阈值，认为是同一人
        if max_similarity > 0.5:
            return self.known_face_ids[max_similarity_idx]
        
        return None
    
    def register_face(self, face_encoding: np.ndarray, body_embedding: np.ndarray = None) -> int:
        """注册一个新的人脸
        返回: 分配的人脸ID
        """
        # 检查是否已经存在相似的人脸
        existing_id = self.find_matching_face(face_encoding)
        if existing_id is not None:
            return existing_id
        
        # 分配新的ID
        new_id = len(self.known_faces) + 1
        self.known_faces.append(face_encoding)
        self.known_face_ids.append(new_id)
        
        # 存储身体区域特征
        if body_embedding is not None:
            self.known_body_embeddings.append(body_embedding)
        else:
            # 如果没有身体特征，使用人脸特征作为占位符
            self.known_body_embeddings.append(face_encoding)
        
        return new_id
    
    def process_image(self, image: Image.Image) -> List[Tuple[int, Tuple[int, int, int, int]]]:
        """处理一张图片，返回所有人脸的ID和位置
        返回: [(face_id, (top, right, bottom, left)), ...]
        """
        results = []
        
        app = self._get_app()
        if app is None:
            return results
        
        # PIL Image转numpy array (BGR格式)
        img_array = np.array(image)
        img_h, img_w = img_array.shape[:2]
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        # 检测人脸
        faces = app.get(img_bgr)
        
        # 获取CLIP分类器
        clip_classifier = self._get_clip_classifier()
        
        # 为每个人脸分配ID
        for face in faces:
            encoding = face.embedding
            bbox = face.bbox.astype(int)
            x1, y1, x2, y2 = bbox
            location = (y1, x2, y2, x1)  # (top, right, bottom, left)
            
            # 计算身体区域embedding（扩大边界框）
            body_bbox = self._expand_bbox((x1, y1, x2, y2), img_h, img_w, scale=2.0)
            body_image = self._crop_image(image, body_bbox)
            
            # 获取身体区域的CLIP embedding
            body_embedding = None
            if clip_classifier and hasattr(clip_classifier, 'encode_image'):
                try:
                    body_embedding = clip_classifier.encode_image(body_image)
                except Exception:
                    pass
            
            # 查找匹配的人脸
            if body_embedding is not None:
                face_id = self.find_matching_face_with_body(encoding, body_embedding)
            else:
                face_id = self.find_matching_face(encoding)
            
            if face_id is None:
                face_id = self.register_face(encoding, body_embedding)
            results.append((face_id, location))
        
        return results
    
    def reset(self):
        """重置人脸库"""
        self.known_faces = []
        self.known_face_ids = []
        self.known_body_embeddings = []


# 全局人脸检测器实例
face_detector = FaceDetector()
