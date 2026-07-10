"""EXIF信息读取工具"""
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
import exifread


def read_exif_date(image_path: str) -> Optional[datetime]:
    """读取图片的拍摄时间"""
    try:
        with open(image_path, 'rb') as f:
            tags = exifread.process_file(f, stop_tag='EXIF DateTimeOriginal')
            
        # 尝试获取拍摄时间
        date_tag = tags.get('EXIF DateTimeOriginal')
        if date_tag is None:
            date_tag = tags.get('Image DateTime')
        
        if date_tag:
            date_str = str(date_tag)
            # 格式: 2024:01:15 10:30:45
            try:
                return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
            except ValueError:
                pass
    except Exception:
        pass
    
    # 如果EXIF没有时间信息，使用文件修改时间
    try:
        mtime = Path(image_path).stat().st_mtime
        return datetime.fromtimestamp(mtime)
    except Exception:
        return None


def read_exif_gps(image_path: str) -> Optional[Tuple[float, float]]:
    """读取图片的GPS坐标"""
    try:
        with open(image_path, 'rb') as f:
            tags = exifread.process_file(f)
        
        gps_lat = tags.get('GPS GPSLatitude')
        gps_lat_ref = tags.get('GPS GPSLatitudeRef')
        gps_lon = tags.get('GPS GPSLongitude')
        gps_lon_ref = tags.get('GPS GPSLongitudeRef')
        
        if all([gps_lat, gps_lat_ref, gps_lon, gps_lon_ref]):
            lat = _convert_to_degrees(gps_lat)
            if str(gps_lat_ref) == 'S':
                lat = -lat
            
            lon = _convert_to_degrees(gps_lon)
            if str(gps_lon_ref) == 'W':
                lon = -lon
            
            return (lat, lon)
    except Exception:
        pass
    return None


def _convert_to_degrees(value) -> float:
    """将EXIF GPS值转换为度数"""
    d = float(value.values[0].num) / float(value.values[0].den)
    m = float(value.values[1].num) / float(value.values[1].den)
    s = float(value.values[2].num) / float(value.values[2].den)
    return d + (m / 60.0) + (s / 3600.0)


def read_exif_camera(image_path: str) -> Optional[str]:
    """读取相机型号"""
    try:
        with open(image_path, 'rb') as f:
            tags = exifread.process_file(f)
        
        make = str(tags.get('Image Make', '')).strip()
        model = str(tags.get('Image Model', '')).strip()
        
        if make or model:
            return f"{make} {model}".strip()
    except Exception:
        pass
    return None
