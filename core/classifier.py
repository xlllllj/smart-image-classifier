"""图片分类器 - 使用CLIP本地模型"""
from typing import List, Optional, Callable, Tuple, Any
from PIL import Image
import numpy as np
import cv2
from collections import defaultdict
from core.analyzer import ImageAnalysisResult
from core.config import config


class ImageClassifier:
    """图片分类器"""
    
    def __init__(self):
        self._classifier = None
        self._face_detector = None
    
    def _get_classifier(self):
        """获取CLIP分类器"""
        if self._classifier is None:
            from models.clip_model import classifier
            self._classifier = classifier
        return self._classifier
    
    def _get_face_detector(self):
        """获取人脸检测器"""
        if self._face_detector is None:
            from models.face_model import face_detector
            self._face_detector = face_detector
        return self._face_detector
    
    def _process_faces(self, result: ImageAnalysisResult, image: Image.Image) -> List[Tuple[int, Tuple[int, int, int, int]]]:
        """处理人脸，返回人脸结果列表 [(face_id, (top, right, bottom, left)), ...]"""
        try:
            face_detector = self._get_face_detector()
            face_results = face_detector.process_image(image)
            
            if face_results and len(face_results) > 0:
                result.has_faces = True
                result.face_count = len(face_results)
                result.face_ids = [fid for fid, _ in face_results]
                return face_results
            else:
                result.has_faces = False
                result.face_count = 0
                result.face_ids = []
                return []
        except Exception as e:
            print(f"人脸识别失败: {result.file_path}, 错误: {e}")
            result.has_faces = False
            result.face_count = 0
            result.face_ids = []
            return []
    
    def _classify_portrait_type(self, image: Image.Image, face_results: List[Tuple[int, Tuple[int, int, int, int]]]) -> Tuple[str, float]:
        """判断人像类型：单人照 or 合照
        返回: (类别, 置信度)
        """
        img_array = np.array(image)
        img_h, img_w = img_array.shape[:2]
        img_area = img_h * img_w
        
        # 计算人脸总面积
        total_face_area = 0
        for face_id, (top, right, bottom, left) in face_results:
            face_h = bottom - top
            face_w = right - left
            total_face_area += face_h * face_w
        
        face_ratio = total_face_area / img_area
        
        # 判断是否为合照：多人且人脸占比>=50%
        if len(face_results) >= 2 and face_ratio >= 0.5:
            return "合照", 0.90
        
        # 判断是否为单人照：人脸占比>=30%
        if face_ratio >= 0.3:
            return "人像", 0.90
        
        # 人脸占比太小，可能是背景人物，仍然判断为人像但置信度较低
        return "人像", 0.70
    
    def _is_likely_landscape(self, image: Image.Image) -> bool:
        """判断图片是否更可能是风光"""
        try:
            img_array = np.array(image)
            hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
            
            # 绿色占比
            green_mask = cv2.inRange(hsv, np.array([35, 40, 40]), np.array([85, 255, 255]))
            green_ratio = np.sum(green_mask > 0) / (img_array.shape[0] * img_array.shape[1])
            
            # 蓝色占比
            blue_mask = cv2.inRange(hsv, np.array([100, 40, 40]), np.array([130, 255, 255]))
            blue_ratio = np.sum(blue_mask > 0) / (img_array.shape[0] * img_array.shape[1])
            
            # 如果绿色或蓝色占比超过30%，很可能是风光
            if green_ratio > 0.3 or blue_ratio > 0.3:
                return True
            
            return False
        except Exception:
            return False
    
    def _compute_all_embeddings(self, results: List[ImageAnalysisResult], 
                               callback: Optional[Callable[[int, int, str], None]] = None):
        """批量计算所有图片的特征向量"""
        classifier = self._get_classifier()
        if not classifier:
            print("CLIP分类器未加载，无法计算特征向量")
            return
        
        total = len(results)
        for i, result in enumerate(results):
            try:
                image = Image.open(result.file_path).convert("RGB")
                result.image_embedding = classifier.encode_image(image)
                if callback:
                    callback(i + 1, total, f"计算特征: {result.file_name}")
            except Exception as e:
                print(f"计算特征向量失败: {result.file_path}, 错误: {e}")
                result.image_embedding = None
    
    def _cluster_by_similarity(self, results: List[ImageAnalysisResult], 
                               threshold: float = 0.5) -> List[List[ImageAnalysisResult]]:
        """基于特征相似度进行聚类
        相似度 > threshold 的图片归为同一组
        """
        # 分离有embedding和无embedding的结果
        with_embedding = [r for r in results if r.image_embedding is not None]
        without_embedding = [r for r in results if r.image_embedding is None]
        
        groups = []
        used = set()
        
        # 基于embedding进行聚类
        for i, result_i in enumerate(with_embedding):
            if i in used:
                continue
            
            current_group = [result_i]
            used.add(i)
            
            for j, result_j in enumerate(with_embedding):
                if j in used:
                    continue
                
                # 计算余弦相似度
                similarity = np.dot(result_i.image_embedding, result_j.image_embedding)
                
                if similarity >= threshold:
                    current_group.append(result_j)
                    used.add(j)
            
            groups.append(current_group)
        
        # 没有embedding的结果各自成组
        for result in without_embedding:
            groups.append([result])
        
        return groups
    
    def classify_batch(self, results: List[ImageAnalysisResult], 
                      callback: Optional[Callable[[int, int, str], None]] = None) -> List[ImageAnalysisResult]:
        """批量分类图片 - 新的分类流程
        1. 先进行人像检测
        2. 人像照片单独用人像分类逻辑
        3. 非人像照片用CLIP分类和聚类
        """
        # 初始化人脸检测器
        self._get_face_detector().reset()
        
        print("=" * 50)
        print("开始分类图片...")
        print("=" * 50)
        
        total = len(results)
        
        # 第一步：人像检测
        print("第一步：人像检测...")
        portrait_results = []
        non_portrait_results = []
        
        for i, result in enumerate(results):
            try:
                image = Image.open(result.file_path).convert("RGB")
                face_results = self._process_faces(result, image)
                
                if face_results:
                    # 检测到人脸，进行人像分类
                    portrait_type, confidence = self._classify_portrait_type(image, face_results)
                    result.category = portrait_type
                    result.category_confidence = confidence
                    result.portrait_type = portrait_type
                    portrait_results.append(result)
                    print(f"  → 人像: {portrait_type} ({result.file_name})")
                else:
                    non_portrait_results.append(result)
                
                if callback:
                    callback(i + 1, total * 2, f"人像检测: {result.file_name}")
            except Exception as e:
                print(f"人像检测失败: {result.file_path}, 错误: {e}")
                non_portrait_results.append(result)
        
        print(f"  人像检测完成: {len(portrait_results)}张人像, {len(non_portrait_results)}张非人像")
        
        # 第二步：人像照片按人脸ID分组
        print("第二步：人像照片分组...")
        portrait_group_id = 0
        if portrait_results:
            # 按face_id分组
            face_id_groups = defaultdict(list)
            for result in portrait_results:
                if result.face_ids:
                    # 使用第一个face_id作为分组依据
                    face_id_groups[result.face_ids[0]].append(result)
                else:
                    face_id_groups[0].append(result)
            
            # 为每组分配group_id
            for face_id, group in face_id_groups.items():
                portrait_group_id += 1
                for result in group:
                    result.group_id = portrait_group_id
            
            print(f"  人像分组完成: {portrait_group_id}组")
        
        # 第三步：非人像照片计算特征向量
        print("第三步：计算非人像照片特征向量...")
        if non_portrait_results:
            self._compute_all_embeddings(non_portrait_results, 
                                        lambda c, t, msg: callback(c + len(portrait_results), total * 2, msg))
        
        # 第四步：非人像照片聚类
        print("第四步：非人像照片聚类...")
        non_portrait_group_id = portrait_group_id
        if non_portrait_results:
            similarity_threshold = config.scene_similarity_threshold
            clusters = self._cluster_by_similarity(non_portrait_results, threshold=similarity_threshold)
            print(f"  聚类完成，共 {len(clusters)} 组")
            
            # 第五步：对每个聚类进行CLIP分类
            print("第五步：非人像照片分类...")
            classifier = self._get_classifier()
            
            for cluster in clusters:
                non_portrait_group_id += 1
                
                # 对代表图片进行分类
                representative = cluster[0]
                image = Image.open(representative.file_path).convert("RGB")
                
                if classifier:
                    clip_category, clip_confidence = classifier.classify_image(image, config.category_prompts)
                    
                    # 后处理修正
                    if clip_category == "交通工具" and self._is_likely_landscape(image):
                        category = "风光"
                    else:
                        category = clip_category
                else:
                    category = "其他"
                
                # 将分类结果应用到整组
                for result in cluster:
                    result.group_id = non_portrait_group_id
                    result.category = category
                    result.category_confidence = 0.90
                
                if callback:
                    callback(non_portrait_group_id, total * 2, f"分类组: {category}")
        
        # 统计分类结果
        categories = {}
        for r in results:
            cat = r.category or "其他"
            categories[cat] = categories.get(cat, 0) + 1
        
        print("=" * 50)
        print("分类统计:")
        for cat, count in sorted(categories.items()):
            print(f"  {cat}: {count}张")
        print("=" * 50)
        
        return results
    
    def compute_embedding(self, image_path: str):
        """计算图片的特征向量"""
        classifier = self._get_classifier()
        
        try:
            image = Image.open(image_path).convert("RGB")
            if classifier and hasattr(classifier, 'encode_image'):
                return classifier.encode_image(image)
            return None
        except Exception as e:
            print(f"计算特征向量失败: {image_path}, 错误: {e}")
            return None


# 全局分类器实例
image_classifier = ImageClassifier()
