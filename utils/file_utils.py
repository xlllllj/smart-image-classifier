"""文件操作工具"""
import shutil
from pathlib import Path
from typing import List
import re


def scan_images(directory: str, supported_formats: List[str]) -> List[str]:
    """递归扫描目录中的所有图片文件"""
    images = []
    dir_path = Path(directory)
    
    if not dir_path.exists():
        return images
    
    for file_path in dir_path.rglob("*"):
        if file_path.is_file() and file_path.suffix.lower() in supported_formats:
            images.append(str(file_path))
    
    return sorted(images)


def create_directory(path: str) -> Path:
    """创建目录（如果不存在）"""
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def safe_filename(name: str) -> str:
    """将字符串转换为安全的文件名"""
    # 移除或替换非法字符
    safe = re.sub(r'[<>:"/\\|?*]', '_', name)
    # 移除首尾空格
    safe = safe.strip()
    # 限制长度
    if len(safe) > 200:
        safe = safe[:200]
    return safe


def copy_file(src: str, dst: str) -> bool:
    """复制文件到目标位置"""
    try:
        dst_path = Path(dst)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return True
    except Exception as e:
        print(f"复制文件失败: {src} -> {dst}, 错误: {e}")
        return False


def get_unique_filename(directory: str, filename: str) -> str:
    """获取唯一的文件名，避免覆盖"""
    dir_path = Path(directory)
    file_path = dir_path / filename
    
    if not file_path.exists():
        return str(file_path)
    
    stem = file_path.stem
    suffix = file_path.suffix
    counter = 1
    
    while file_path.exists():
        new_name = f"{stem}_{counter}{suffix}"
        file_path = dir_path / new_name
        counter += 1
    
    return str(file_path)
