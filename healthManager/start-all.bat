@echo off
setlocal
cd /d "%~dp0"
echo Starting healthManager ...
echo   backend  http://localhost:8080
echo   frontend http://localhost:5173
start "healthManager-backend" cmd /k "%~dp0start-backend.bat"
echo waiting for backend to boot ...
ping -n 13 127.0.0.1 >nul
start "healthManager-frontend" cmd /k "%~dp0start-frontend.bat"
echo.
echo Open http://localhost:5173 and login: 13812341234 / 123456
ping -n 6 127.0.0.1 >nul
