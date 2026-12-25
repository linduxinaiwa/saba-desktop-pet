@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ==================================================
echo   打包 Sameko Saba 桌宠为独立 Windows EXE
echo ==================================================

if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
)

".venv\Scripts\pip.exe" install -r requirements.txt pyinstaller
if errorlevel 1 (
    echo [错误] 依赖安装失败。
    pause
    exit /b 1
)

echo 正在使用 PyInstaller 打包单文件 EXE...
".venv\Scripts\pyinstaller.exe" ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --name "SabaChibiPet" ^
    --icon "assets_chibi\saba_chibi_icon.ico" ^
    --add-data "assets_chibi;assets_chibi" ^
    saba_chibi_pet.py

if errorlevel 1 (
    echo [错误] 打包失败。
    pause
    exit /b 1
)

echo.
echo [完成] 已生成独立可执行文件：dist\SabaChibiPet.exe
echo        你可以直接把 dist\SabaChibiPet.exe 复制到任意位置双击运行！
pause
endlocal
