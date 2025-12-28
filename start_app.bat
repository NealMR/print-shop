@echo off
cd /d "%~dp0"
echo Starting Print Shop System...

:: Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH.
    pause
    exit /b
)

:: Install dependencies (Skipped to avoid encoding errors - already installed)
:: pip install -r requirements.txt

:: Start the DNS Server (New Window)
echo Starting DNS Server...
start "DNS Server" python dns_server.py

:: Start the Application
echo Starting Server (Port 80)...
python app.py
pause
