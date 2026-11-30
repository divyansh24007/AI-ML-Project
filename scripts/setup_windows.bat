@echo off
setlocal
cd /d "%~dp0.."
echo ============================================================
echo CineRate - Windows Setup (Python 3.13)
echo ============================================================
if exist ".venv" (
    .venv\Scripts\python.exe -c "import sys" >nul 2>nul
    if errorlevel 1 (
        echo Removing incompatible virtual environment...
        rmdir /s /q ".venv"
    )
)
if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>nul
    if %errorlevel%==0 (
        py -3.13 -m venv .venv 2>nul || py -m venv .venv
    ) else (
        python -m venv .venv
    )
)
if not exist ".venv\Scripts\activate.bat" (
    echo Could not create the virtual environment. Check your Python 3.13 installation.
    pause
    exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto failed
python -m pip install -r requirements.txt
if errorlevel 1 goto failed
python scripts\download_dataset.py
if errorlevel 1 goto failed
python main.py --train
if errorlevel 1 goto failed
echo.
echo SETUP COMPLETE. Double-click run_app.bat to launch CineRate.
pause
exit /b 0
:failed
echo.
echo Setup failed. Read the error output above.
pause
exit /b 1
