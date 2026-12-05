@echo off
echo Checking Python installation...
python --version

echo.
echo Checking if backend folder exists...
cd backend
echo Backend folder found!

echo.
echo Activating virtual environment...
call .venv\Scripts\activate

echo.
echo Checking installed packages...
pip list | findstr fastapi uvicorn sqlalchemy

echo.
echo Attempting to import app...
python -c "from app.main import app; print('App imported successfully!')"

echo.
echo Starting server...
python run.py

pause
