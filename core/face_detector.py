"""人脸检测与识别"""
from typing import List, Optional, Callable, Any
from PIL import Image
from core.analyzer import ImageAnalysisResult
from models.face_model import face_detector
from core.config import config


class FaceDetectorService:
    """人脸检测服务"""
    
    def __init__(self):
        self.face_detector = face_detector
        self.face_detector.tolerance = config.face_similarity_threshold
    
    def detect_faces_single(self, result: ImageAnalysisResult) -> ImageAnalysisResult:
        """检测单张图片中的人脸"""
        try:
            image = Image.open(result.file_path).convert("RGB")
            face_results = self.face_detector.process_image(image)
            
            result.has_faces = len(face_results) > 0
            result.face_count = len(face_results)
            result.face_ids = [fid for fid, _ in face_results]
            
        except Exception as e:
            print(f"人脸检测失败: {result.file_path}, 错误: {e}")
            result.has_faces = False
            result.face_count = 0
            result.face_ids = []
        
        return result
    
    def detect_faces_batch(self, results: List[ImageAnalysisResult],
                          callback: Optional[Callable[[int, int], None]] = None) -> List[ImageAnalysisResult]:
        """批量检测人脸"""
        # 重置人脸检测器，重新建立人脸库
        self.face_detector.reset()
        
        total = len(results)
        for i, result in enumerate(results):
            self.detect_faces_single(result)
            if callback:
                callback(i + 1, total)
        
        return results
    
    def compute_scene_embedding(self, result: ImageAnalysisResult, clip_classifier) -> ImageAnalysisResult:
        """计算场景特征向量（用于判断是否为同一地点）"""
        try:
            image = Image.open(result.file_path).convert("RGB")
            result.image_embedding = clip_classifier.encode_image(image)
        except Exception as e:
            print(f"计算场景特征失败: {result.file_path}, 错误: {e}")
        
        return result


# 全局人脸检测服务实例
face_service = FaceDetectorService()
