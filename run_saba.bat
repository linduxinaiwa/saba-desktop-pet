@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================
echo   Sameko Saba Q-Version Desktop Pet (Windows)
echo ============================================

where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先从 https://www.python.org/downloads/ 安装 Python 3.10+
    echo        安装时请务必勾选 "Add python.exe to PATH"！
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] 首次运行，正在创建虚拟环境...
    python -m venv .venv
    if errorlevel 1 (
        echo [错误] 创建虚拟环境失败。
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" -c "import PyQt6" >nul 2>nul
if errorlevel 1 (
    echo [2/2] 正在安装 PyQt6（仅首次运行需要）...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\pip.exe" install -r requirements.txt
    if errorlevel 1 (
        echo [错误] PyQt6 安装失败，请检查网络连接。
        pause
        exit /b 1
    )
)

echo 正在启动 Saba 桌宠... yoho!
start "" ".venv\Scripts\pythonw.exe" "saba_chibi_pet.py"
endlocal
