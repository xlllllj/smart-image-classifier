"""手动下载CLIP模型脚本"""
import os
import requests
from pathlib import Path
from tqdm import tqdm

# 设置镜像站点
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

def download_file(url: str, dest_path: Path, desc: str = ""):
    """下载文件并显示进度"""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 临时文件
    temp_path = dest_path.with_suffix('.tmp')
    
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(temp_path, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc=desc) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))
        
        # 重命名为正式文件
        temp_path.rename(dest_path)
        return True
    except Exception as e:
        print(f"下载失败: {e}")
        if temp_path.exists():
            temp_path.unlink()
        return False

def main():
    # 模型文件URL（使用镜像）
    base_url = "https://hf-mirror.com/laion/CLIP-ViT-B-32-laion2B-s34B-b79K/resolve/main"
    
    files_to_download = [
        ("open_clip_model.safetensors", "模型权重"),
        ("open_clip_pytorch_model.bin", "PyTorch模型"),
    ]
    
    # 缓存目录
    cache_dir = Path.home() / '.cache' / 'huggingface' / 'hub' / 'models--laion--CLIP-ViT-B-32-laion2B-s34B-b79K'
    blobs_dir = cache_dir / 'blobs'
    refs_dir = cache_dir / 'refs'
    
    print("=" * 50)
    print("CLIP模型手动下载脚本")
    print("=" * 50)
    print(f"镜像站点: {os.environ['HF_ENDPOINT']}")
    print(f"缓存目录: {cache_dir}")
    print()
    
    # 创建目录
    blobs_dir.mkdir(parents=True, exist_ok=True)
    refs_dir.mkdir(parents=True, exist_ok=True)
    
    # 下载模型文件
    for filename, desc in files_to_download:
        url = f"{base_url}/{filename}"
        dest = blobs_dir / filename
        
        if dest.exists():
            print(f"✓ {filename} 已存在，跳过")
            continue
        
        print(f"下载 {desc} ({filename})...")
        print(f"URL: {url}")
        
        success = download_file(url, dest, desc)
        if success:
            print(f"✓ {filename} 下载完成")
        else:
            print(f"✗ {filename} 下载失败")
            return False
    
    # 创建refs/main文件
    ref_file = refs_dir / 'main'
    ref_file.write_text("main")
    print("✓ refs/main 创建完成")
    
    print()
    print("=" * 50)
    print("下载完成！")
    print("=" * 50)
    return True

if __name__ == "__main__":
    main()
