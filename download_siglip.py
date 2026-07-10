"""下载SigLIP模型到E盘（禁用代理）"""
import requests
from pathlib import Path
from tqdm import tqdm

# 模型文件URL（使用镜像站点）
MODEL_URL = 'https://hf-mirror.com/timm/ViT-B-16-SigLIP/resolve/main/open_clip_model.safetensors'

# 保存路径
SAVE_DIR = Path('E:/AI_Models/siglip')
SAVE_PATH = SAVE_DIR / 'open_clip_model.safetensors'

def download_without_proxy():
    """禁用代理下载模型"""
    print("=" * 60)
    print("SigLIP模型下载脚本")
    print("=" * 60)
    print(f"URL: {MODEL_URL}")
    print(f"保存路径: {SAVE_PATH}")
    print()
    
    # 创建目录
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    
    # 临时文件
    temp_path = SAVE_PATH.with_suffix('.tmp')
    
    # 创建禁用代理的session
    session = requests.Session()
    session.trust_env = False  # 禁用系统代理
    
    try:
        print("正在连接...")
        response = session.get(MODEL_URL, stream=True, timeout=120)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        print(f"文件大小: {total_size / 1024 / 1024:.1f} MB")
        print()
        
        # 下载文件
        with open(temp_path, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc="下载进度") as pbar:
                for chunk in response.iter_content(chunk_size=1024*1024):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))
        
        # 重命名为正式文件
        if temp_path.exists():
            temp_path.rename(SAVE_PATH)
        
        print()
        print("=" * 60)
        print(f"✓ 下载完成！")
        print(f"文件位置: {SAVE_PATH}")
        print(f"文件大小: {SAVE_PATH.stat().st_size / 1024 / 1024:.1f} MB")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        return False
    finally:
        if temp_path.exists() and not SAVE_PATH.exists():
            temp_path.unlink()

if __name__ == "__main__":
    download_without_proxy()
