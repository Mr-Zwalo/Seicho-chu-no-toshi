@echo off
REM Quick Dashboard Launcher for Windows
REM Usage: Run this batch file to start dashboard

cd /d "%~dp0"

echo.
echo ======================================================
echo   Ichimoku Trading Bot - Dashboard Launcher
echo ======================================================
echo.
echo Starting Flask dashboard server...
echo.
echo Dashboard URL: http://127.0.0.1:5000
echo.

timeout /t 2 /nobreak

REM Start Python dashboard in a new window
start "Ichimoku Trading Bot Dashboard" python dashboard.py

REM Wait for server to start
timeout /t 5 /nobreak

REM Open browser
echo Opening browser...
start http://127.0.0.1:5000

echo.
echo ✓ Dashboard started!
echo.
echo Leave this window open for dashboard to keep running
echo Press CTRL+C in the dashboard window to stop
echo.
pause
