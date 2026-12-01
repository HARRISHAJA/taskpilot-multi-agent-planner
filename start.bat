@echo off
title TaskPilot AI Launcher
cd /d "%~dp0"

echo =====================================================================
echo           Starting TaskPilot AI (Backend + Frontend)
echo =====================================================================
echo.

:: 1. Launch FastAPI Backend Server in a new window
echo [*] Launching TaskPilot FastAPI Backend on http://127.0.0.1:8000 ...
start "TaskPilot Backend" /d "%~dp0" cmd /k "python run.py --backend"

:: 2. Launch React + Vite Frontend Server in a new window
echo [*] Launching TaskPilot React Frontend on http://127.0.0.1:5173 ...
start "TaskPilot Frontend" /d "%~dp0frontend" cmd /k "npm.cmd run dev"

:: 3. Wait for servers to initialize
echo.
echo [*] Waiting for services to initialize...
timeout /t 4 /nobreak >nul

:: 4. Automatically open default web browser
echo [*] Opening TaskPilot Web UI in your default browser...
start http://127.0.0.1:5173

echo.
echo =====================================================================
echo [SUCCESS] TaskPilot AI is up and running!
echo   - Frontend: http://127.0.0.1:5173
echo   - Backend:  http://127.0.0.1:8000
echo   - API Docs: http://127.0.0.1:8000/docs
echo =====================================================================
echo.
echo (Keep the backend and frontend terminal windows open while using TaskPilot.)
echo Press any key to close this launcher window...
pause >nul
