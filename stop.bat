@echo off
title TaskPilot AI Stopper
cd /d "%~dp0"

echo =====================================================================
echo                Stopping TaskPilot AI Services
echo =====================================================================
echo.

echo [*] Stopping backend and frontend processes on ports 8000 and 5173...

for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000 "') do (
    taskkill /f /pid %%a 2>nul
)

for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5173 "') do (
    taskkill /f /pid %%a 2>nul
)

echo [SUCCESS] All TaskPilot AI services stopped cleanly.
echo.
pause
