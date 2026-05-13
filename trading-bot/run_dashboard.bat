@echo off
REM Simple Flask Test Launcher
REM This starts the dashboard and keeps the window open

cd /d "%~dp0"

echo.
echo Starting Ichimoku Trading Bot Dashboard...
echo.

python dashboard.py

echo.
echo Dashboard stopped. Press any key to exit.
pause
