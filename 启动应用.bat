@echo off
chcp 65001 >nul
echo ========================================
echo   智能图片分类助手
echo ========================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.10+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 检查依赖是否安装
echo 检查依赖...
python -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo 安装依赖...
    pip install -r requirements.txt
)

:: 启动应用
echo 启动应用...
python main.py
pause
