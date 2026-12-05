@echo off
REM ------------------------------------------------------------------
REM  One-click launcher: starts the backend (port 8000) and the frontend
REM  (port 5173) in two separate windows, each in the correct folder,
REM  then opens the app in your browser.
REM  Keep BOTH black windows open while you use the app.
REM ------------------------------------------------------------------
title App launcher

if not exist "%~dp0backend\.venv\Scripts\activate.bat" (
  echo.
  echo [ERROR] Backend virtual environment not found at:
  echo   %~dp0backend\.venv
  echo Create it once with:
  echo   cd "%~dp0backend"
  echo   python -m venv .venv
  echo   .venv\Scripts\activate
  echo   pip install -r requirements.txt
  echo.
  pause
  exit /b 1
)

if not exist "%~dp0frontend\node_modules" (
  echo.
  echo [ERROR] Frontend packages not installed. Run once:
  echo   cd "%~dp0frontend"
  echo   npm install
  echo.
  pause
  exit /b 1
)

echo Starting backend on http://127.0.0.1:8000 ...
start "BACKEND - port 8000 (keep open)" /d "%~dp0backend" cmd /k "call .venv\Scripts\activate.bat && python run.py"

echo Starting frontend on http://localhost:5173 ...
start "FRONTEND - port 5173 (keep open)" /d "%~dp0frontend" cmd /k "npm run dev"

echo Waiting for the servers to come up...
timeout /t 10 /nobreak >nul

start "" "http://localhost:5173"
echo.
echo Done. Two windows are running: BACKEND and FRONTEND. Do not close them.
timeout /t 5 >nul
