"""拖拽区域组件"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, 
    QListWidgetItem, QPushButton, QHBoxLayout, QAbstractItemView
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QFont
from pathlib import Path
from typing import List
from utils.image_utils import is_supported_image


class DropArea(QWidget):
    """拖拽区域"""
    
    files_dropped = Signal(list)  # 文件路径列表
    
    def __init__(self):
        super().__init__()
        self.file_paths = []
        self._init_ui()
        self.setAcceptDrops(True)
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 拖拽提示区域
        self.drop_hint = QWidget()
        self.drop_hint.setObjectName("drop_hint")
        hint_layout = QVBoxLayout(self.drop_hint)
        
        # 图标文字
        icon_label = QLabel("📁")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(48)
        icon_label.setFont(icon_font)
        hint_layout.addWidget(icon_label)
        
        # 提示文字
        hint_text = QLabel("拖拽图片或文件夹到这里\n或点击下方按钮选择文件")
        hint_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint_font = QFont()
        hint_font.setPointSize(12)
        hint_text.setFont(hint_font)
        hint_layout.addWidget(hint_text)
        
        layout.addWidget(self.drop_hint)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        
        select_files_btn = QPushButton("选择文件")
        select_files_btn.clicked.connect(self._select_files)
        btn_layout.addWidget(select_files_btn)
        
        select_folder_btn = QPushButton("选择文件夹")
        select_folder_btn.clicked.connect(self._select_folder)
        btn_layout.addWidget(select_folder_btn)
        
        clear_btn = QPushButton("清空列表")
        clear_btn.clicked.connect(self._clear_list)
        btn_layout.addWidget(clear_btn)
        
        layout.addLayout(btn_layout)
        
        # 文件列表
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        layout.addWidget(self.file_list)
        
        # 文件数量标签
        self.count_label = QLabel("共 0 个文件")
        layout.addWidget(self.count_label)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.drop_hint.setStyleSheet("background-color: rgba(0, 120, 215, 0.1); border: 2px dashed #0078d7; border-radius: 10px;")
    
    def dragLeaveEvent(self, event):
        """拖拽离开事件"""
        self.drop_hint.setStyleSheet("")
    
    def dropEvent(self, event: QDropEvent):
        """放下事件"""
        self.drop_hint.setStyleSheet("")
        
        urls = event.mimeData().urls()
        new_files = []
        
        for url in urls:
            path = Path(url.toLocalFile())
            if path.is_file() and is_supported_image(str(path)):
                new_files.append(str(path))
            elif path.is_dir():
                # 递归扫描文件夹
                for file_path in path.rglob("*"):
                    if file_path.is_file() and is_supported_image(str(file_path)):
                        new_files.append(str(file_path))
        
        if new_files:
            self._add_files(new_files)
    
    def _select_files(self):
        """选择文件"""
        from PySide6.QtWidgets import QFileDialog
        
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "选择图片文件", "",
            "图片文件 (*.jpg *.jpeg *.png *.bmp *.gif *.webp *.tiff *.tif *.heic);;"
            "RAW文件 (*.nef *.cr2 *.cr3 *.arw *.raf *.dng *.raw *.orf *.rw2 *.pef *.srw);;"
            "所有文件 (*)"
        )
        
        if file_paths:
            self._add_files(file_paths)
    
    def _select_folder(self):
        """选择文件夹"""
        from PySide6.QtWidgets import QFileDialog
        
        folder_path = QFileDialog.getExistingDirectory(self, "选择图片文件夹")
        if folder_path:
            folder = Path(folder_path)
            new_files = []
            for file_path in folder.rglob("*"):
                if file_path.is_file() and is_supported_image(str(file_path)):
                    new_files.append(str(file_path))
            
            if new_files:
                self._add_files(new_files)
    
    def _add_files(self, new_files: list):
        """添加文件到列表"""
        # 去重
        existing = set(self.file_paths)
        for file_path in new_files:
            if file_path not in existing:
                self.file_paths.append(file_path)
                item = QListWidgetItem(Path(file_path).name)
                item.setToolTip(file_path)
                self.file_list.addItem(item)
                existing.add(file_path)
        
        self._update_count()
        self.files_dropped.emit(self.file_paths)
    
    def _clear_list(self):
        """清空列表"""
        self.file_paths.clear()
        self.file_list.clear()
        self._update_count()
    
    def _update_count(self):
        """更新数量显示"""
        count = len(self.file_paths)
        self.count_label.setText(f"共 {count} 个文件")
    
    def get_file_paths(self) -> list:
        """获取文件路径列表"""
        return self.file_paths.copy()
