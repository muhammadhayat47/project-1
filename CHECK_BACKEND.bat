@echo off
REM ------------------------------------------------------------------
REM  CHECK_BACKEND.bat - runs a few checks on the backend and writes the
REM  results to DIAG_RESULT.txt (next to this file). Safe to run any time;
REM  it only starts a short-lived test server on port 8001.
REM ------------------------------------------------------------------
setlocal
set "ROOT=%~dp0"
set "OUT=%ROOT%DIAG_RESULT.txt"

echo ===== Backend check  %date% %time% ===== > "%OUT%"
echo Running checks, please wait about 20 seconds...

echo. >> "%OUT%"
echo [1] Python used by the backend: >> "%OUT%"
"%ROOT%backend\.venv\Scripts\python.exe" --version >> "%OUT%" 2>&1

echo. >> "%OUT%"
echo [2] Can the app code be imported? >> "%OUT%"
pushd "%ROOT%backend"
".venv\Scripts\python.exe" -c "from app.main import app; print('IMPORT OK')" >> "%OUT%" 2>&1
popd

echo. >> "%OUT%"
echo [3] Programs listening on port 8000 (empty = nothing is running): >> "%OUT%"
netstat -ano | findstr ":8000 " >> "%OUT%" 2>&1

echo. >> "%OUT%"
echo [4] Does anything answer on http://127.0.0.1:8000/api/health ? >> "%OUT%"
curl.exe -s -m 5 http://127.0.0.1:8000/api/health >> "%OUT%" 2>&1
echo (curl exit code: %errorlevel%) >> "%OUT%"

echo. >> "%OUT%"
echo [5] Test-start of the server on port 8001 (10 seconds): >> "%OUT%"
start "diag-server" /min /d "%ROOT%backend" cmd /c ".venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 > ..\DIAG_SERVER_LOG.txt 2>&1"
timeout /t 10 /nobreak >nul
curl.exe -s -m 5 http://127.0.0.1:8001/api/health >> "%OUT%" 2>&1
echo (curl exit code: %errorlevel%) >> "%OUT%"
taskkill /fi "WINDOWTITLE eq diag-server*" /t /f >nul 2>&1
timeout /t 2 /nobreak >nul

echo. >> "%OUT%"
echo [6] Output of the test server: >> "%OUT%"
type "%ROOT%DIAG_SERVER_LOG.txt" >> "%OUT%" 2>&1

echo.
echo ================================================
echo  DONE. Now go back to Claude and write: "ho gaya"
echo ================================================
pause
