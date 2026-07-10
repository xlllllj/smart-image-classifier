"""测试处理流程"""
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("1. 测试导入模块...")
try:
    from core.scanner import ImageScanner
    print("   ✓ ImageScanner")
except Exception as e:
    print(f"   ✗ ImageScanner: {e}")

try:
    from core.analyzer import ImageAnalyzer
    print("   ✓ ImageAnalyzer")
except Exception as e:
    print(f"   ✗ ImageAnalyzer: {e}")

try:
    from core.classifier import image_classifier
    print("   ✓ image_classifier")
except Exception as e:
    print(f"   ✗ image_classifier: {e}")

try:
    from core.face_detector import face_service
    print("   ✓ face_service")
except Exception as e:
    print(f"   ✗ face_service: {e}")

try:
    from models.clip_model import classifier
    print("   ✓ CLIP classifier")
except Exception as e:
    print(f"   ✗ CLIP classifier: {e}")

try:
    from core.organizer import ImageOrganizer
    print("   ✓ ImageOrganizer")
except Exception as e:
    print(f"   ✗ ImageOrganizer: {e}")

print("\n2. 测试CLIP模型加载...")
try:
    from models.clip_model import classifier
    classifier.load_model()
    print("   ✓ CLIP模型加载成功")
except Exception as e:
    print(f"   ✗ CLIP模型加载失败: {e}")

print("\n3. 测试face_recognition...")
try:
    import face_recognition
    print("   ✓ face_recognition导入成功")
except Exception as e:
    print(f"   ✗ face_recognition导入失败: {e}")

print("\n测试完成!")
