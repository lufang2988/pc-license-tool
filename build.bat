@echo off
chcp 65001 >nul
echo ========================================
echo   PC授权工装工具 - Windows打包脚本
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 安装依赖
echo [1/3] 安装依赖...
pip install -r requirements.txt
pip install pyinstaller

REM 清理旧构建
echo [2/3] 清理旧构建...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist *.spec del /q *.spec

REM 打包
echo [3/3] 正在打包...
python -m PyInstaller --onefile --windowed --name="PC授权工具" main.py

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo ========================================
echo   打包完成！
echo   输出文件: dist\PC授权工具.exe
echo ========================================
echo.
pause
