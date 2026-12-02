@echo off
setlocal
cd /d "%~dp0frontend"
title healthManager - frontend 5173

if not exist node_modules (
  echo [npm] installing dependencies ...
  call npm install
  if errorlevel 1 (
    echo [error] npm install failed
    pause
    exit /b 1
  )
)

echo [frontend] http://localhost:5173
call npm run dev
pause
