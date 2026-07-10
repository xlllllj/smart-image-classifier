@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动智能图片分类助手...
python main.py
pause
