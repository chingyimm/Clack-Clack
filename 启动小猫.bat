@echo off
chcp 65001 >nul
cd /d "%~dp0"
where pythonw >nul 2>nul
if not errorlevel 1 (
    start "" pythonw "%~dp0cat_pet.py"
    exit /b
)
where python >nul 2>nul
if not errorlevel 1 (
    start "" python "%~dp0cat_pet.py"
    exit /b
)
echo 没有检测到 Python。
echo 请先到 python.org 安装 Python 3，安装时勾选 Add Python to PATH。
pause
