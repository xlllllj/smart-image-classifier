"""文件整理器 - 按规则整理图片到目录结构"""
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Callable
from collections import defaultdict
import numpy as np
from core.analyzer import ImageAnalysisResult
from core.config import config
from utils.file_utils import safe_filename, get_unique_filename
from utils.image_utils import is_raw_format


class ImageOrganizer:
    """图片整理器"""
    
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.organized_count = 0
        self.skipped_count = 0
    
    def organize(self, results: List[ImageAnalysisResult], 
                callback: Optional[Callable[[int, int, str], None]] = None) -> Dict[str, List[str]]:
        """
        整理图片到输出目录
        输出结构: 输出目录/当天日期/拍摄日期/类别/图片
        RAW格式照片单独放在"类别_raw"文件夹
        如果某类别下有多组照片，创建数字编号的子目录
        合照统一放在"合照"文件夹
        返回: {"目标路径": ["源文件路径", ...]}
        """
        # 创建当天日期的总文件夹
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_dir = self.output_dir / today_str
        today_dir.mkdir(parents=True, exist_ok=True)
        
        # 按拍摄日期、类别、group_id分组
        date_category_groups = self._group_by_date_category_groupid(results)
        
        # 整理文件
        organized_files = {}
        total = len(results)
        current = 0
        
        # 按拍摄日期遍历
        for date_str, category_groups in date_category_groups.items():
            date_dir = today_dir / safe_filename(date_str)
            
            # 按类别遍历
            for category, group_items in category_groups.items():
                # 分离RAW和非RAW格式
                raw_items = []
                non_raw_items = []
                
                for group_results in group_items:
                    raw_group = []
                    non_raw_group = []
                    for result in group_results:
                        if is_raw_format(result.file_path):
                            raw_group.append(result)
                        else:
                            non_raw_group.append(result)
                    
                    if raw_group:
                        raw_items.append(raw_group)
                    if non_raw_group:
                        non_raw_items.append(non_raw_group)
                
                # 处理非RAW格式
                if non_raw_items:
                    category_dir = date_dir / safe_filename(category)
                    current = self._process_items(non_raw_items, category_dir, organized_files, current, total, callback)
                
                # 处理RAW格式
                if raw_items:
                    raw_category_dir = date_dir / safe_filename(f"{category}_raw")
                    current = self._process_items(raw_items, raw_category_dir, organized_files, current, total, callback)
        
        return organized_files
    
    def _process_items(self, items: List[List[ImageAnalysisResult]], category_dir: Path, 
                      organized_files: Dict[str, List[str]], current: int, total: int,
                      callback: Optional[Callable[[int, int, str], None]] = None) -> int:
        """处理一组图片"""
        # 合照特殊处理：统一放在"合照"文件夹，不创建子目录
        if len(items) == 1 and len(items[0]) > 0 and items[0][0].category == "合照":
            category_dir.mkdir(parents=True, exist_ok=True)
            for result in items[0]:
                current += 1
                dst_path = get_unique_filename(str(category_dir), result.file_name)
                
                try:
                    shutil.copy2(result.file_path, dst_path)
                    self.organized_count += 1
                    
                    if dst_path not in organized_files:
                        organized_files[dst_path] = []
                    organized_files[dst_path].append(result.file_path)
                    
                    if callback:
                        callback(current, total, f"已整理: {result.file_name}")
                except Exception as e:
                    self.skipped_count += 1
                    print(f"复制文件失败: {result.file_path}, 错误: {e}")
                    if callback:
                        callback(current, total, f"跳过: {result.file_name}")
        elif len(items) == 1:
            # 只有一组照片，直接放在类别目录下
            for result in items[0]:
                current += 1
                dst_path = get_unique_filename(str(category_dir), result.file_name)
                
                try:
                    category_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(result.file_path, dst_path)
                    self.organized_count += 1
                    
                    if dst_path not in organized_files:
                        organized_files[dst_path] = []
                    organized_files[dst_path].append(result.file_path)
                    
                    if callback:
                        callback(current, total, f"已整理: {result.file_name}")
                except Exception as e:
                    self.skipped_count += 1
                    print(f"复制文件失败: {result.file_path}, 错误: {e}")
                    if callback:
                        callback(current, total, f"跳过: {result.file_name}")
        else:
            # 有多组照片，创建数字编号的子目录
            for group_idx, group_results in enumerate(items, 1):
                group_dir = category_dir / str(group_idx)
                group_dir.mkdir(parents=True, exist_ok=True)
                
                for result in group_results:
                    current += 1
                    dst_path = get_unique_filename(str(group_dir), result.file_name)
                    
                    try:
                        shutil.copy2(result.file_path, dst_path)
                        self.organized_count += 1
                        
                        if dst_path not in organized_files:
                            organized_files[dst_path] = []
                        organized_files[dst_path].append(result.file_path)
                        
                        if callback:
                            callback(current, total, f"已整理: {result.file_name}")
                    except Exception as e:
                        self.skipped_count += 1
                        print(f"复制文件失败: {result.file_path}, 错误: {e}")
                        if callback:
                            callback(current, total, f"跳过: {result.file_name}")
        
        return current
    
    def _group_by_date_category_groupid(self, results: List[ImageAnalysisResult]) -> Dict[str, Dict[str, List[List[ImageAnalysisResult]]]]:
        """按拍摄日期、类别、group_id分组
        返回: {日期: {类别: [[同组图片], [同组图片]]}}
        合照特殊处理：所有合照放在一个组
        """
        # 先按日期和类别分组
        date_category = defaultdict(lambda: defaultdict(list))
        
        for result in results:
            # 获取日期字符串
            if result.capture_time:
                date_str = result.capture_time.strftime("%Y-%m-%d")
            else:
                # 使用文件修改时间
                mtime = Path(result.file_path).stat().st_mtime
                date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
            
            # 获取类别
            category = result.category or "其他"
            
            date_category[date_str][category].append(result)
        
        # 在每个日期+类别内，按group_id分组
        result = {}
        for date_str, category_items in date_category.items():
            result[date_str] = {}
            for category, items in category_items.items():
                # 合照特殊处理：不按group_id分组，全部放在一个组
                if category == "合照":
                    result[date_str][category] = [items]
                else:
                    # 按group_id分组
                    group_id_groups = defaultdict(list)
                    for item in items:
                        group_id = item.group_id if item.group_id is not None else 0
                        group_id_groups[group_id].append(item)
                    
                    # 转换为列表
                    result[date_str][category] = list(group_id_groups.values())
        
        return result
    
    def get_stats(self) -> Dict[str, int]:
        """获取整理统计信息"""
        return {
            "organized": self.organized_count,
            "skipped": self.skipped_count,
            "total": self.organized_count + self.skipped_count
        }
