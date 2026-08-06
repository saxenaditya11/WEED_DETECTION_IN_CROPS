@echo off
REM setup.bat — one command to start WeedVision on Windows
REM Usage: double-click this file or run  setup.bat  in Command Prompt

cd /d "%~dp0"

echo.
echo  WeedVision — Crop vs. Weed Detection
echo  ======================================
echo.

REM Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not on PATH.
    echo         Download from https://www.python.org/downloads/
    echo         Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)

REM Create virtual environment on first run
if not exist ".venv" (
    echo [1/3] Creating virtual environment...
    python -m venv .venv
    echo [2/3] Upgrading pip...
    .venv\Scripts\pip install --upgrade pip
    echo [3/3] Installing dependencies...
    .venv\Scripts\pip install -r requirements.txt
) else (
    echo [OK] Virtual environment already exists.
)

echo.
echo  Starting server at http://127.0.0.1:8000
echo  Press Ctrl+C to stop.
echo.

.venv\Scripts\uvicorn app:app --host 127.0.0.1 --port 8000 --reload

pause
