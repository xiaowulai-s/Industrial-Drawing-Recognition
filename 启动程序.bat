@echo off
REM 启动脚本 - 使用正确的Python版本

echo ============================================================
echo 开关通断图OCR识别工具 - 启动中...
echo ============================================================
echo.

REM 使用当前目录的Python
set PYTHON_PATH=%~dp0python

REM 检查Python
if exist "%PYTHON_PATH%\python.exe" (
    echo [OK] 使用本地Python: %PYTHON_PATH%\python.exe
    "%PYTHON_PATH%\python.exe" gui.py
) else (
    REM 尝试使用系统的Python 3.12
    set PYTHON312=C:\Users\XHTS\AppData\Local\Programs\Python\Python312\python.exe

    if exist "%PYTHON312%" (
        echo [OK] 使用Python 3.12: %PYTHON312%
        "%PYTHON312%" gui.py
    ) else (
        echo [X] 未找到Python
        echo.
        echo 请安装Python 3.8或更高版本
        echo https://www.python.org/downloads/
        pause
        exit /b 1
    )
)

pause
