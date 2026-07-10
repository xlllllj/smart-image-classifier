"""侧边栏组件"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QFileDialog, QComboBox, QGroupBox,
    QLineEdit, QFrame
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont
from pathlib import Path
from core.config import config


class Sidebar(QWidget):
    """侧边栏"""
    
    # 信号
    start_processing = Signal()
    theme_changed = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.file_count = 0
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("智能图片分类助手")
        title_label.setObjectName("title")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)
        
        # 文件信息组
        file_group = QGroupBox("文件信息")
        file_layout = QVBoxLayout(file_group)
        
        self.file_count_label = QLabel("已导入: 0 张图片")
        file_layout.addWidget(self.file_count_label)
        
        layout.addWidget(file_group)
        
        # 输出目录组
        output_group = QGroupBox("输出目录")
        output_layout = QVBoxLayout(output_group)
        
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setPlaceholderText("选择输出目录...")
        self.output_dir_edit.setReadOnly(True)
        output_layout.addWidget(self.output_dir_edit)
        
        select_dir_btn = QPushButton("选择目录")
        select_dir_btn.clicked.connect(self._select_output_dir)
        output_layout.addWidget(select_dir_btn)
        
        layout.addWidget(output_group)
        
        # 分类设置组
        settings_group = QGroupBox("分类设置")
        settings_layout = QVBoxLayout(settings_group)
        
        # 人脸相似度阈值
        face_threshold_label = QLabel("人脸识别阈值:")
        settings_layout.addWidget(face_threshold_label)
        
        self.face_threshold_combo = QComboBox()
        self.face_threshold_combo.addItems(["宽松 (0.7)", "标准 (0.6)", "严格 (0.5)"])
        self.face_threshold_combo.setCurrentIndex(1)
        self.face_threshold_combo.currentIndexChanged.connect(self._update_face_threshold)
        settings_layout.addWidget(self.face_threshold_combo)
        
        # 场景相似度阈值
        scene_threshold_label = QLabel("场景相似度阈值:")
        settings_layout.addWidget(scene_threshold_label)
        
        self.scene_threshold_combo = QComboBox()
        self.scene_threshold_combo.addItems(["宽松 (0.80)", "标准 (0.85)", "严格 (0.90)"])
        self.scene_threshold_combo.setCurrentIndex(1)
        self.scene_threshold_combo.currentIndexChanged.connect(self._update_scene_threshold)
        settings_layout.addWidget(self.scene_threshold_combo)
        
        layout.addWidget(settings_group)
        
        # 主题选择
        theme_group = QGroupBox("界面主题")
        theme_layout = QVBoxLayout(theme_group)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["浅色主题", "深色主题"])
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        theme_layout.addWidget(self.theme_combo)
        
        layout.addWidget(theme_group)
        
        # 弹性空间
        layout.addStretch()
        
        # 开始处理按钮
        self.start_btn = QPushButton("开始处理")
        self.start_btn.setObjectName("start_btn")
        self.start_btn.setMinimumHeight(50)
        self.start_btn.clicked.connect(self._on_start_clicked)
        layout.addWidget(self.start_btn)
    
    def _select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if dir_path:
            self.output_dir_edit.setText(dir_path)
            config.output_dir = dir_path
            config.save()
    
    def _update_face_threshold(self, index: str):
        """更新人脸阈值"""
        thresholds = [0.7, 0.6, 0.5]
        config.face_similarity_threshold = thresholds[index]
        config.save()
    
    def _update_scene_threshold(self, index: str):
        """更新场景阈值"""
        thresholds = [0.80, 0.85, 0.90]
        config.scene_similarity_threshold = thresholds[index]
        config.save()
    
    def _on_theme_changed(self, index: int):
        """主题改变"""
        theme = "light" if index == 0 else "dark"
        self.theme_changed.emit(theme)
    
    def _on_start_clicked(self):
        """开始按钮点击"""
        self.start_processing.emit()
    
    def set_file_count(self, count: int):
        """设置文件数量"""
        self.file_count = count
        self.file_count_label.setText(f"已导入: {count} 张图片")
    
    def get_output_dir(self) -> str:
        """获取输出目录"""
        return self.output_dir_edit.text()
    
    def set_processing_state(self, is_processing: bool):
        """设置处理状态"""
        self.start_btn.setEnabled(not is_processing)
        if is_processing:
            self.start_btn.setText("处理中...")
        else:
            self.start_btn.setText("开始处理")
