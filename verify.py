"""项目结构验证脚本"""
import sys
from pathlib import Path

def verify_structure():
    """验证项目结构"""
    project_root = Path(__file__).parent
    
    # 检查必要的目录
    required_dirs = [
        "ui",
        "ui/styles",
        "core",
        "models",
        "utils"
    ]
    
    print("检查项目结构...")
    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists():
            print(f"✓ {dir_name}/")
        else:
            print(f"✗ {dir_name}/ - 不存在")
    
    # 检查必要的文件
    required_files = [
        "main.py",
        "requirements.txt",
        "build.spec",
        "README.md",
        "ui/__init__.py",
        "ui/main_window.py",
        "ui/sidebar.py",
        "ui/drop_area.py",
        "ui/progress_widget.py",
        "ui/styles/theme.qss",
        "ui/styles/dark_theme.qss",
        "core/__init__.py",
        "core/config.py",
        "core/scanner.py",
        "core/analyzer.py",
        "core/classifier.py",
        "core/face_detector.py",
        "core/organizer.py",
        "models/__init__.py",
        "models/clip_model.py",
        "models/face_model.py",
        "utils/__init__.py",
        "utils/exif_reader.py",
        "utils/image_utils.py",
        "utils/file_utils.py"
    ]
    
    print("\n检查文件...")
    missing_files = []
    for file_name in required_files:
        file_path = project_root / file_name
        if file_path.exists():
            print(f"✓ {file_name}")
        else:
            print(f"✗ {file_name} - 不存在")
            missing_files.append(file_name)
    
    print("\n" + "="*50)
    if not missing_files:
        print("✓ 项目结构完整!")
        print("\n可以运行以下命令启动应用:")
        print("  python main.py")
        print("\n或安装依赖:")
        print("  pip install -r requirements.txt")
    else:
        print(f"✗ 缺少 {len(missing_files)} 个文件:")
        for f in missing_files:
            print(f"  - {f}")
    
    return len(missing_files) == 0


if __name__ == "__main__":
    success = verify_structure()
    sys.exit(0 if success else 1)
