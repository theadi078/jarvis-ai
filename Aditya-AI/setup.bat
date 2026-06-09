@echo off
echo ============================================================
echo   Aditya AI (Jarvis) - Setup
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found. Install Python 3.13+ from python.org
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/4] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo [3/4] Setting up directories...
mkdir logs 2>nul
mkdir assets 2>nul
mkdir database 2>nul
mkdir memory 2>nul

echo [4/4] Setup complete!
echo.
echo To start Aditya AI, run:  start.bat
echo Or:  python main.py
echo.
pause
