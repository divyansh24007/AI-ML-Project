@echo off
setlocal
cd /d "%~dp0.."
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)
python main.py --serve --open --host 127.0.0.1 --port 8000
if errorlevel 1 (
    echo.
    echo Could not start CineRate. Run setup_windows.bat first.
    pause
)
