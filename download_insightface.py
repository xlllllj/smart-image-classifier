"""下载insightface模型到E盘"""
import os
import requests
from pathlib import Path
from tqdm import tqdm

# 设置代理（根据你的代理端口修改）
PROXY = "http://127.0.0.1:7897"

# 模型下载URL
MODEL_URL = "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip"

# 保存路径
SAVE_DIR = Path("E:/AI_Models/insightface/models")
SAVE_PATH = SAVE_DIR / "buffalo_l.zip"

def download_with_proxy():
    """使用代理下载模型"""
    print("=" * 60)
    print("insightface模型下载脚本")
    print("=" * 60)
    print(f"代理: {PROXY}")
    print(f"保存路径: {SAVE_PATH}")
    print(f"模型URL: {MODEL_URL}")
    print()
    
    # 创建目录
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    
    # 临时文件
    temp_path = SAVE_PATH.with_suffix('.tmp')
    
    # 设置代理
    proxies = {
        "http": PROXY,
        "https": PROXY
    }
    
    try:
        print("正在连接...")
        response = requests.get(
            MODEL_URL, 
            stream=True, 
            proxies=proxies,
            timeout=60
        )
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        print(f"文件大小: {total_size / 1024 / 1024:.1f} MB")
        print()
        
        # 下载文件
        with open(temp_path, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc="下载进度") as pbar:
                for chunk in response.iter_content(chunk_size=1024*1024):  # 1MB chunks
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
        
        # 解压
        print("正在解压...")
        import zipfile
        with zipfile.ZipFile(SAVE_PATH, 'r') as zip_ref:
            zip_ref.extractall(SAVE_DIR)
        print("✓ 解压完成")
        
        # 删除zip文件
        SAVE_PATH.unlink()
        print("✓ 已删除zip文件")
        
        return True
        
    except requests.exceptions.ProxyError as e:
        print(f"✗ 代理连接失败: {e}")
        print("请检查代理是否正常运行")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"✗ 连接失败: {e}")
        return False
    except requests.exceptions.Timeout as e:
        print(f"✗ 连接超时: {e}")
        return False
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        return False
    finally:
        # 清理临时文件
        if temp_path.exists() and not SAVE_PATH.exists():
            temp_path.unlink()
            print("已清理临时文件")

if __name__ == "__main__":
    download_with_proxy()
