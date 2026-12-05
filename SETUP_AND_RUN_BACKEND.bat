@echo off
title CareerNova AI - Backend Setup & Start
color 0A

echo ============================================
echo CareerNova AI - Backend Setup
echo ============================================
echo.

REM Go to backend folder
cd backend

REM Check if venv exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        echo Make sure Python is installed and in PATH
        pause
        exit /b 1
    )
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ============================================
echo Starting CareerNova AI Backend...
echo ============================================
echo API will be available at: http://127.0.0.1:8000
echo API Docs at: http://127.0.0.1:8000/docs
echo.

python run.py

pause
