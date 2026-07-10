# 智能图片分类助手

一个基于AI的Windows桌面应用，能够自动扫描、分类、整理图片。

## 功能特性

- **多种导入方式**: 支持文件夹扫描、拖拽导入、文件夹监控
- **智能分类**: 使用CLIP模型识别图片类别（人像、风光、建筑、动物等）
- **人脸识别**: 基于face_recognition识别同一人物并自动分组
- **场景相似度**: 通过CLIP embedding判断是否为同一地点
- **智能归档**: 按照 `日期_类别/分组号` 的目录结构自动整理

## 目录结构规则

```
输出目录/
├── 2026-01-15_人像/          # 第一级：日期_类别
│   ├── 1/                    # 第二级：同一个人/地方的分组
│   │   ├── img001.jpg
│   │   └── img002.jpg
│   └── 2/
│       └── img003.jpg
├── 2026-01-15_风光/
│   ├── 1/
│   └── 2/
└── 2026-01-16_人像/
```

## 安装依赖

### 前置要求

- Python 3.10 或更高版本
- pip 包管理器

### 安装步骤

1. 克隆或下载项目到本地

2. 创建虚拟环境（推荐）：
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

**注意**: 
- `face_recognition` 需要先安装 CMake 和 dlib，Windows用户可能需要安装 Visual Studio Build Tools
- 首次运行时会自动下载CLIP模型文件（约300MB）

## 使用方法

1. 运行应用：
```bash
python main.py
```

2. 在应用中：
   - 拖拽图片或文件夹到拖拽区域
   - 或点击"选择文件"/"选择文件夹"按钮
   - 选择输出目录
   - 调整分类设置（可选）
   - 点击"开始处理"

3. 等待处理完成，图片将自动整理到输出目录

## 配置说明

### 人脸识别阈值
- 宽松 (0.7): 更容易将不同人识别为同一人
- 标准 (0.6): 平衡识别准确率和召回率
- 严格 (0.5): 更严格区分不同人

### 场景相似度阈值
- 宽松 (0.80): 更容易将不同场景识别为同一地点
- 标准 (0.85): 平衡相似度判断
- 严格 (0.90): 更严格区分不同场景

## 打包成EXE

使用PyInstaller打包：

```bash
pyinstaller build.spec
```

打包完成后，可执行文件在 `dist/智能图片分类助手.exe`

## 技术栈

- **GUI**: PySide6 (Qt for Python)
- **图片分类**: OpenAI CLIP
- **人脸识别**: face_recognition
- **图像处理**: OpenCV, Pillow
- **EXIF读取**: exifread

## 支持的图片格式

- JPEG/JPG
- PNG
- BMP
- GIF
- WebP
- TIFF
- HEIC

## 常见问题

### Q: 首次运行很慢？
A: 首次运行需要下载CLIP模型文件，请确保网络连接正常。

### Q: 人脸检测不准确？
A: 可以调整人脸识别阈值，选择"严格"模式可以减少误识别。

### Q: 处理大量图片时内存占用高？
A: CLIP模型需要较多内存，建议处理大量图片时分批进行。

## 许可证

MIT License
