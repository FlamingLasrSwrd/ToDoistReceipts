@echo off
echo Installing Windows printing dependencies...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo Python found. Installing dependencies...

REM Install core dependencies
echo Installing core dependencies...
pip install -r requirements.txt

REM Install Windows-specific dependencies
echo.
echo Installing Windows printing dependencies...
pip install pywin32>=305

REM Try to install win32printing as alternative
echo Installing alternative Windows printing library...
pip install win32printing>=0.1.3

echo.
echo Installation complete!
echo.
echo To test printing, run: python printTodaysTasks.py
echo.
pause
