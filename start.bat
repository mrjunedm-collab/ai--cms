@echo off
REM College Complaint Management System - Windows Startup Script

echo === College Complaint Management System Startup ===

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed. Please install Python 3.7 or higher.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create necessary directories
echo Creating necessary directories...
if not exist "instance" mkdir instance
if not exist "logs" mkdir logs
if not exist "uploads" mkdir uploads
if not exist "models" mkdir models

REM Initialize database
echo Initializing database...
python init_db.py

REM Start the application
echo Starting application...
echo Access the application at: http://localhost:5000
echo Press Ctrl+C to stop the application

REM Run the Flask application
python run.py

pause
