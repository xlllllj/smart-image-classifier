"""图片处理工具"""
from pathlib import Path
from typing import List
import cv2
import numpy as np
from PIL import Image

# RAW格式列表
RAW_FORMATS = [".nef", ".cr2", ".cr3", ".arw", ".raf", ".dng", ".raw", ".orf", ".rw2", ".pef", ".srw"]


def is_supported_image(file_path: str, supported_formats: List[str] = None) -> bool:
    """检查文件是否为支持的图片格式"""
    if supported_formats is None:
        supported_formats = [".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tiff", ".tif", ".heic"] + RAW_FORMATS
    
    suffix = Path(file_path).suffix.lower()
    return suffix in supported_formats


def is_raw_format(file_path: str) -> bool:
    """检查是否为RAW格式"""
    suffix = Path(file_path).suffix.lower()
    return suffix in RAW_FORMATS


def load_image_pil(image_path: str) -> Image.Image:
    """使用PIL加载图片，支持RAW格式"""
    if is_raw_format(image_path):
        return load_raw_image(image_path)
    return Image.open(image_path).convert("RGB")


def load_raw_image(image_path: str) -> Image.Image:
    """加载RAW格式图片"""
    try:
        import rawpy
        
        with rawpy.imread(image_path) as raw:
            # 处理RAW数据，转换为RGB
            rgb = raw.postprocess(
                use_camera_wb=True,      # 使用相机白平衡
                half_size=False,         # 全尺寸
                no_auto_bright=False,    # 自动亮度
                output_bps=8            # 8位输出
            )
        
        # 转换为PIL Image
        return Image.fromarray(rgb)
    except Exception as e:
        print(f"RAW格式加载失败: {image_path}, 错误: {e}")
        raise


def load_image_cv2(image_path: str) -> np.ndarray:
    """使用OpenCV加载图片，支持RAW格式"""
    if is_raw_format(image_path):
        pil_image = load_raw_image(image_path)
        return np.array(pil_image)
    
    img = cv2.imread(image_path)
    if img is not None:
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return None


def resize_image(image: np.ndarray, max_size: int = 800) -> np.ndarray:
    """调整图片大小，保持宽高比"""
    h, w = image.shape[:2]
    if max(h, w) <= max_size:
        return image
    
    scale = max_size / max(h, w)
    new_w = int(w * scale)
    new_h = int(h * scale)
    
    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)


def get_image_hash(image_path: str) -> str:
    """计算图片的感知哈希值，用于检测重复图片"""
    try:
        if is_raw_format(image_path):
            img_pil = load_raw_image(image_path).convert("L")
            img = np.array(img_pil)
        else:
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        if img is None:
            return ""
        
        # 缩放到8x8
        img = cv2.resize(img, (8, 8), interpolation=cv2.INTER_AREA)
        
        # 计算平均值
        avg = img.mean()
        
        # 生成哈希
        hash_str = ""
        for row in img:
            for pixel in row:
                hash_str += "1" if pixel > avg else "0"
        
        return hash_str
    except Exception:
        return ""


def hamming_distance(hash1: str, hash2: str) -> int:
    """计算两个哈希值的汉明距离"""
    if len(hash1) != len(hash2):
        return float('inf')
    return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
