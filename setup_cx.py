"""cx_Freeze打包配置"""
import sys
from cx_Freeze import setup, Executable
from pathlib import Path

# 项目根目录
project_root = Path(__file__).parent

# 包含的文件
include_files = [
    (str(project_root / 'ui' / 'styles'), 'ui/styles'),
]

# 构建选项
build_exe_options = {
    "packages": [
        "torch",
        "torchvision",
        "open_clip",
        "insightface",
        "onnxruntime",
        "cv2",
        "PIL",
        "exifread",
        "watchdog",
        "numpy",
        "scipy",
        "PySide6",
    ],
    "excludes": [
        "matplotlib",
        "ipython",
        "jupyter",
        "notebook",
        "pandas",
        "scikit-learn",
        "tkinter",
    ],
    "include_files": include_files,
    "build_exe": "dist/智能图片分类助手",
}

# 可执行文件
base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(
    name="智能图片分类助手",
    version="1.0.0",
    description="基于AI的智能图片分类管理应用",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            str(project_root / "main.py"),
            base=base,
            target_name="智能图片分类助手.exe",
            icon=None,
        )
    ],
)
