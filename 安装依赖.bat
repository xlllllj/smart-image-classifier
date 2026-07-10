@echo off
chcp 65001 >nul
echo ========================================
echo   安装依赖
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

:: 升级pip
echo 升级pip...
python -m pip install --upgrade pip

:: 安装依赖
echo 安装依赖...
pip install -r requirements.txt

echo.
echo ========================================
echo   安装完成！
echo ========================================
echo.
echo 运行应用: 双击 "启动应用.bat"
echo.
pause
