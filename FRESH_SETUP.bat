@echo off
cd /d "C:\Users\LAPTOPS HUB\Desktop\project 1"

echo ========================================
echo CareerNova AI - Complete Fresh Setup
echo ========================================
echo.

echo Step 1: Installing Python packages globally...
python -m pip install --upgrade pip

echo.
echo Installing required packages...
python -m pip install fastapi uvicorn sqlalchemy pydantic pydantic-settings python-multipart python-jose cryptography passlib bcrypt python-dotenv pandas numpy scikit-learn pdfplumber python-docx requests openai email-validator

echo.
echo Step 2: Checking installation...
python -c "import fastapi; import uvicorn; print('✓ All packages installed successfully')"

if errorlevel 1 (
    echo ✗ Installation failed. Try running as Administrator.
    pause
    exit /b 1
)

echo.
echo Step 3: Starting Backend...
echo.
cd backend
python run.py

pause
