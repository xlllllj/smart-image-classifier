"""图片分析器"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Tuple
from pathlib import Path
import numpy as np


@dataclass
class ImageAnalysisResult:
    """图片分析结果"""
    file_path: str
    file_name: str
    file_size: int
    
    # EXIF信息
    capture_time: Optional[datetime] = None
    gps_coordinates: Optional[Tuple[float, float]] = None
    camera_model: Optional[str] = None
    
    # AI分析结果
    category: Optional[str] = None
    category_confidence: float = 0.0
    
    # 人脸信息
    has_faces: bool = False
    face_ids: List[int] = field(default_factory=list)
    face_count: int = 0
    
    # 人像子类型
    portrait_type: Optional[str] = None  # "人像" or "合照"
    
    # 特征向量
    image_embedding: Optional[np.ndarray] = None
    
    # 分组信息
    group_id: Optional[int] = None


class ImageAnalyzer:
    """图片分析器 - 整合EXIF和AI分析"""
    
    def __init__(self):
        self.results: List[ImageAnalysisResult] = []
    
    def analyze_image(self, file_path: str) -> ImageAnalysisResult:
        """分析单张图片"""
        from utils.exif_reader import read_exif_date, read_exif_gps, read_exif_camera
        
        path = Path(file_path)
        
        result = ImageAnalysisResult(
            file_path=file_path,
            file_name=path.name,
            file_size=path.stat().st_size
        )
        
        # 读取EXIF信息
        result.capture_time = read_exif_date(file_path)
        result.gps_coordinates = read_exif_gps(file_path)
        result.camera_model = read_exif_camera(file_path)
        
        return result
    
    def analyze_batch(self, file_paths: list, callback=None) -> List[ImageAnalysisResult]:
        """批量分析图片"""
        self.results = []
        total = len(file_paths)
        
        for i, file_path in enumerate(file_paths):
            try:
                result = self.analyze_image(file_path)
                self.results.append(result)
            except Exception as e:
                print(f"分析图片失败: {file_path}, 错误: {e}")
            
            if callback:
                callback(i + 1, total)
        
        return self.results
    
    def get_results(self) -> List[ImageAnalysisResult]:
        """获取分析结果"""
        return self.results.copy()
    
    def clear(self):
        """清空结果"""
        self.results = []
