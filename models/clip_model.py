"""图像分类模型封装 - 仅使用CLIP"""
import os
from pathlib import Path
from PIL import Image
from typing import List, Tuple, Optional, Dict, Any
import numpy as np

# 禁止在线下载
os.environ['HF_HUB_OFFLINE'] = '1'

# 本地模型路径
CLIP_MODEL_PATH = Path("E:/AI_Models/CLIP/open_clip_model.safetensors")


class ImageClassifier:
    """图像分类器 - 仅使用CLIP"""
    
    def __init__(self):
        self._loaded = False
        self._load_failed = False
        self.model: Any = None
        self.preprocess: Any = None
        self.tokenizer: Any = None
        self.device = "cpu"
    
    def load_model(self) -> bool:
        """加载CLIP模型"""
        if self._loaded:
            return True
        
        if self._load_failed:
            return False
        
        try:
            import torch
            import open_clip
            
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            
            # 加载CLIP模型
            if CLIP_MODEL_PATH.exists():
                print(f"从本地加载CLIP模型: {CLIP_MODEL_PATH}")
                print(f"文件大小: {CLIP_MODEL_PATH.stat().st_size / 1024 / 1024:.1f} MB")
                
                self.model, _, self.preprocess = open_clip.create_model_and_transforms(
                    'ViT-B-32', 
                    pretrained=str(CLIP_MODEL_PATH),
                    device=self.device
                )
                self.tokenizer = open_clip.get_tokenizer('ViT-B-32')
                print("✓ CLIP模型加载完成")
            else:
                print(f"✗ CLIP模型文件不存在: {CLIP_MODEL_PATH}")
                self._load_failed = True
                return False
            
            self.model.eval()
            self._loaded = True
            return True
                
        except Exception as e:
            print(f"模型加载失败: {e}")
            self._load_failed = True
            return False
    
    def is_loaded(self) -> bool:
        """检查模型是否已加载"""
        return self._loaded
    
    def encode_image(self, image: Image.Image) -> Optional[np.ndarray]:
        """将图片编码为特征向量"""
        if not self._loaded:
            if not self.load_model():
                return None
        
        import torch
        image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            image_features = self.model.encode_image(image_tensor)
            image_features /= image_features.norm(dim=-1, keepdim=True)
        
        return image_features.cpu().numpy().flatten()
    
    def encode_text(self, text: str) -> Optional[np.ndarray]:
        """将文本编码为特征向量"""
        if not self._loaded:
            if not self.load_model():
                return None
        
        import torch
        text_tensor = self.tokenizer([text]).to(self.device)
        
        with torch.no_grad():
            text_features = self.model.encode_text(text_tensor)
            text_features /= text_features.norm(dim=-1, keepdim=True)
        
        return text_features.cpu().numpy().flatten()
    
    def classify_image(self, image: Image.Image, categories: Dict[str, List[str]] = None) -> Tuple[str, float]:
        """对图片进行分类"""
        if not self._loaded:
            if not self.load_model():
                return "其他", 0.3
        
        if categories is None:
            return "其他", 0.3
        
        image_features = self.encode_image(image)
        if image_features is None:
            return "其他", 0.3
        
        best_category = "其他"
        best_score = -1.0
        
        for category, prompts in categories.items():
            category_scores = []
            for prompt in prompts:
                text_features = self.encode_text(prompt)
                if text_features is not None:
                    similarity = np.dot(image_features, text_features)
                    category_scores.append(similarity)
            
            if category_scores:
                avg_score = np.mean(category_scores)
                if avg_score > best_score:
                    best_score = avg_score
                    best_category = category
        
        return best_category, float(best_score)
    
    def compute_similarity(self, image1: Image.Image, image2: Image.Image) -> float:
        """计算两张图片的相似度"""
        features1 = self.encode_image(image1)
        features2 = self.encode_image(image2)
        
        if features1 is None or features2 is None:
            return 0.0
        
        return float(np.dot(features1, features2))


# 全局分类器实例
classifier = ImageClassifier()
