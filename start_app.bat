@echo off
echo Starting Print Shop System...

:: Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH.
    pause
    exit /b
)

:: Install dependencies
echo Installing requirements...
pip install -r requirements.txt

:: Start the Application
echo Starting Server...
python app.py
pause
