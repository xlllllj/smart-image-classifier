"""进度显示组件"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QProgressBar, 
    QLabel, QFrame
)
from PySide6.QtGui import QFont


class ProgressWidget(QWidget):
    """进度显示组件"""
    
    def __init__(self):
        super().__init__()
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 外框
        frame = QFrame()
        frame.setObjectName("progress_frame")
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame_layout = QVBoxLayout(frame)
        
        # 进度标签
        self.progress_label = QLabel("准备处理...")
        progress_font = QFont()
        progress_font.setPointSize(10)
        self.progress_label.setFont(progress_font)
        frame_layout.addWidget(self.progress_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMinimumHeight(25)
        frame_layout.addWidget(self.progress_bar)
        
        # 详细信息标签
        self.detail_label = QLabel("")
        self.detail_label.setStyleSheet("color: gray;")
        frame_layout.addWidget(self.detail_label)
        
        layout.addWidget(frame)
    
    def set_progress(self, value: int, message: str = ""):
        """设置进度"""
        self.progress_bar.setValue(value)
        if message:
            self.progress_label.setText(message)
        
        # 更新详细信息
        if value == 0:
            self.detail_label.setText("准备中...")
        elif value < 100:
            self.detail_label.setText(f"进度: {value}%")
        else:
            self.detail_label.setText("处理完成!")
    
    def set_detail(self, detail: str):
        """设置详细信息"""
        self.detail_label.setText(detail)
    
    def reset(self):
        """重置进度"""
        self.progress_bar.setValue(0)
        self.progress_label.setText("准备处理...")
        self.detail_label.setText("")
