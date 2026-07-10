"""主窗口"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QStatusBar, QLabel, QMessageBox
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from pathlib import Path
from typing import List

from ui.sidebar import Sidebar
from ui.drop_area import DropArea
from ui.progress_widget import ProgressWidget
from core.config import config


class ProcessingThread(QThread):
    """处理线程"""
    progress = Signal(int, int, str)  # current, total, message
    finished = Signal(dict)  # results
    error = Signal(str)
    
    def __init__(self, file_paths, output_dir):
        super().__init__()
        self.file_paths = file_paths
        self.output_dir = output_dir
    
    def run(self):
        try:
            from core.scanner import ImageScanner
            from core.analyzer import ImageAnalyzer
            from core.classifier import image_classifier
            from core.organizer import ImageOrganizer
            
            # 1. 扫描图片
            self.progress.emit(0, 100, "正在扫描图片...")
            scanner = ImageScanner(config.supported_formats)
            scanner.scan_files(self.file_paths)
            files = scanner.get_scan_result()
            
            if not files:
                self.error.emit("未找到支持的图片文件")
                return
            
            # 2. 读取EXIF信息
            self.progress.emit(0, 100, "正在读取图片信息...")
            analyzer = ImageAnalyzer()
            results = analyzer.analyze_batch(files, 
                callback=lambda c, t: self.progress.emit(int(c/t*30), 100, f"读取信息: {c}/{t}"))
            
            # 3. 分类（已包含特征计算、聚类、分类）
            self.progress.emit(30, 100, "正在智能分类...")
            results = image_classifier.classify_batch(results,
                callback=lambda c, t, msg: self.progress.emit(30 + int(c/t*50), 100, msg))
            
            # 4. 整理文件
            self.progress.emit(80, 100, "正在整理文件...")
            organizer = ImageOrganizer(self.output_dir)
            organized = organizer.organize(results, 
                callback=lambda c, t, msg: self.progress.emit(80 + int(c/t*20), 100, msg))
            
            stats = organizer.get_stats()
            stats["total_files"] = len(files)
            self.finished.emit(stats)
            
        except Exception as e:
            import traceback
            self.error.emit(f"{str(e)}\n{traceback.format_exc()}")
    


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("智能图片分类助手")
        self.setMinimumSize(1000, 700)
        
        # 初始化UI
        self._init_ui()
        
        # 加载样式
        self._load_styles()
        
        # 处理线程
        self.processing_thread = None
    
    def _init_ui(self):
        """初始化UI"""
        # 中央widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 侧边栏
        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(280)
        main_layout.addWidget(self.sidebar)
        
        # 右侧内容区
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        
        # 拖拽区域
        self.drop_area = DropArea()
        content_layout.addWidget(self.drop_area)
        
        # 进度组件
        self.progress_widget = ProgressWidget()
        self.progress_widget.hide()
        content_layout.addWidget(self.progress_widget)
        
        main_layout.addWidget(content_widget)
        
        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        
        # 连接信号
        self._connect_signals()
    
    def _connect_signals(self):
        """连接信号槽"""
        # 侧边栏信号
        self.sidebar.start_processing.connect(self._start_processing)
        self.sidebar.theme_changed.connect(self._change_theme)
        
        # 拖拽区域信号
        self.drop_area.files_dropped.connect(self._on_files_dropped)
    
    def _load_styles(self):
        """加载样式"""
        style_path = Path(__file__).parent / "styles" / "theme.qss"
        if style_path.exists():
            with open(style_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
    
    def _change_theme(self, theme: str):
        """切换主题"""
        config.theme = theme
        config.save()
        # 重新加载样式
        self._load_styles()
    
    def _on_files_dropped(self, file_paths: list):
        """文件拖入处理"""
        self.sidebar.set_file_count(len(file_paths))
        self.status_label.setText(f"已导入 {len(file_paths)} 个文件")
    
    def _start_processing(self):
        """开始处理"""
        file_paths = self.drop_area.get_file_paths()
        output_dir = self.sidebar.get_output_dir()
        
        if not file_paths:
            QMessageBox.warning(self, "提示", "请先导入图片文件")
            return
        
        if not output_dir:
            QMessageBox.warning(self, "提示", "请选择输出目录")
            return
        
        # 显示进度
        self.progress_widget.show()
        self.progress_widget.set_progress(0, "准备处理...")
        self.sidebar.set_processing_state(True)
        
        # 启动处理线程
        self.processing_thread = ProcessingThread(file_paths, output_dir)
        self.processing_thread.progress.connect(self._on_progress)
        self.processing_thread.finished.connect(self._on_processing_finished)
        self.processing_thread.error.connect(self._on_processing_error)
        self.processing_thread.start()
    
    def _on_progress(self, current: int, total: int, message: str):
        """更新进度"""
        progress = int(current / total * 100) if total > 0 else 0
        self.progress_widget.set_progress(progress, message)
        self.status_label.setText(message)
    
    def _on_processing_finished(self, stats: dict):
        """处理完成"""
        self.progress_widget.set_progress(100, "处理完成!")
        self.sidebar.set_processing_state(False)
        
        message = f"处理完成!\n\n"
        message += f"总文件数: {stats.get('total_files', 0)}\n"
        message += f"已整理: {stats.get('organized', 0)}\n"
        message += f"跳过: {stats.get('skipped', 0)}"
        
        QMessageBox.information(self, "完成", message)
        self.status_label.setText("处理完成")
    
    def _on_processing_error(self, error_msg: str):
        """处理出错"""
        self.progress_widget.hide()
        self.sidebar.set_processing_state(False)
        QMessageBox.critical(self, "错误", f"处理失败: {error_msg}")
        self.status_label.setText("处理失败")
