"""基于OpenCV的本地图像分类器"""
import cv2
import numpy as np
from PIL import Image
from typing import Tuple, List, Dict


class LocalImageClassifier:
    """基于OpenCV的本地图像分类器"""
    
    def __init__(self):
        self._face_cascade = None
    
    def _get_face_cascade(self):
        """获取人脸检测器"""
        if self._face_cascade is None:
            self._face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        return self._face_cascade
    
    def classify_image(self, image: Image.Image, categories: Dict[str, List[str]] = None) -> Tuple[str, float]:
        """对图片进行分类"""
        try:
            img_array = np.array(image)
            
            # 检测人脸
            has_face = self._detect_face(img_array)
            if has_face:
                return "人像", 0.90
            
            # 分析图像特征
            features = self._extract_features(img_array)
            
            # 基于特征分类
            category = self._classify_by_features(features)
            
            return category, 0.70
        except Exception as e:
            print(f"分类失败: {e}")
            return "其他", 0.30
    
    def _detect_face(self, img_array: np.ndarray) -> bool:
        """检测是否有人脸"""
        try:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            gray = cv2.equalizeHist(gray)
            
            face_cascade = self._get_face_cascade()
            faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(30, 30))
            
            return len(faces) > 0
        except Exception:
            return False
    
    def _extract_features(self, img_array: np.ndarray) -> dict:
        """提取图像特征"""
        h, w = img_array.shape[:2]
        
        # 转换为HSV
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # 转换为灰度
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # 1. 颜色特征
        # 绿色占比（植被/自然）
        green_mask = cv2.inRange(hsv, np.array([35, 40, 40]), np.array([85, 255, 255]))
        green_ratio = np.sum(green_mask > 0) / (h * w)
        
        # 蓝色占比（天空/水）
        blue_mask = cv2.inRange(hsv, np.array([100, 40, 40]), np.array([130, 255, 255]))
        blue_ratio = np.sum(blue_mask > 0) / (h * w)
        
        # 棕色/黄色占比（食物/土地）
        brown_mask = cv2.inRange(hsv, np.array([10, 40, 40]), np.array([30, 255, 255]))
        brown_ratio = np.sum(brown_mask > 0) / (h * w)
        
        # 红色占比
        red_mask1 = cv2.inRange(hsv, np.array([0, 40, 40]), np.array([10, 255, 255]))
        red_mask2 = cv2.inRange(hsv, np.array([160, 40, 40]), np.array([180, 255, 255]))
        red_ratio = (np.sum(red_mask1 > 0) + np.sum(red_mask2 > 0)) / (h * w)
        
        # 2. 纹理特征
        # 边缘密度
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / (h * w)
        
        # 3. 亮度特征
        brightness = np.mean(gray)
        
        # 4. 颜色丰富度
        color_std = np.std(hsv[:, :, 0])
        
        return {
            'green_ratio': green_ratio,
            'blue_ratio': blue_ratio,
            'brown_ratio': brown_ratio,
            'red_ratio': red_ratio,
            'edge_density': edge_density,
            'brightness': brightness,
            'color_std': color_std,
            'width': w,
            'height': h
        }
    
    def _classify_by_features(self, features: dict) -> str:
        """基于特征分类"""
        
        # 风光判断：大量绿色或蓝色
        nature_ratio = features['green_ratio'] + features['blue_ratio']
        if nature_ratio > 0.4:
            return "风光"
        
        # 风光判断：天空（蓝色在上半部分）
        if features['blue_ratio'] > 0.2 and features['edge_density'] < 0.1:
            return "风光"
        
        # 建筑判断：高边缘密度
        if features['edge_density'] > 0.15:
            return "建筑"
        
        # 夜景判断：低亮度
        if features['brightness'] < 80:
            return "夜景"
        
        # 美食判断：高颜色丰富度，暖色调
        if features['color_std'] > 50 and (features['brown_ratio'] > 0.2 or features['red_ratio'] > 0.1):
            return "美食"
        
        # 交通工具判断：金属质感（低颜色丰富度，中等边缘密度）
        if features['color_std'] < 30 and features['edge_density'] > 0.08:
            return "交通工具"
        
        return "其他"


# 全局分类器实例
classifier = LocalImageClassifier()
