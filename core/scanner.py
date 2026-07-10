"""图片扫描器"""
from pathlib import Path
from typing import List, Callable, Optional
from utils.image_utils import is_supported_image


class ImageScanner:
    """图片扫描器"""
    
    def __init__(self, supported_formats: List[str] = None):
        self.supported_formats = supported_formats or [
            ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tiff", ".tif", ".heic"
        ]
        self.scanned_files: List[str] = []
    
    def scan_directory(self, directory: str, callback: Optional[Callable[[int, int], None]] = None) -> List[str]:
        """扫描目录中的所有图片
        callback: 进度回调函数 (当前数量, 总数量)
        """
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"目录不存在: {directory}")
        
        # 先统计总数
        all_files = list(dir_path.rglob("*"))
        image_files = [f for f in all_files if f.is_file() and f.suffix.lower() in self.supported_formats]
        
        self.scanned_files = []
        total = len(image_files)
        
        for i, file_path in enumerate(image_files):
            self.scanned_files.append(str(file_path))
            if callback:
                callback(i + 1, total)
        
        return self.scanned_files
    
    def scan_files(self, file_paths: List[str]) -> List[str]:
        """扫描指定的文件列表"""
        self.scanned_files = []
        for file_path in file_paths:
            if Path(file_path).is_file() and is_supported_image(file_path, self.supported_formats):
                self.scanned_files.append(file_path)
        return self.scanned_files
    
    def get_scan_result(self) -> List[str]:
        """获取扫描结果"""
        return self.scanned_files.copy()
    
    def clear(self):
        """清空扫描结果"""
        self.scanned_files = []
