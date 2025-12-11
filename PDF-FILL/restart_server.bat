@echo off
echo ============================================================
echo DocuMind Backend Server Restart Script
echo ============================================================
echo.

echo [1] Stopping any existing server on port 5000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do (
    echo    Killing process %%a
    taskkill /F /PID %%a 2>nul
)
timeout /t 2 /nobreak >nul

echo.
echo [2] Starting backend server...
echo    Server will start on http://localhost:5000
echo    Press Ctrl+C to stop the server
echo.

python backend_app.py

pause
