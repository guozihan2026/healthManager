@echo off
setlocal
cd /d "%~dp0"
title healthManager - redis (dev)

netstat -ano | findstr ":6379" | findstr "LISTENING" >nul
if not errorlevel 1 (
  echo [redis] already running on 127.0.0.1:6379
  ping -n 4 127.0.0.1 >nul
  exit /b 0
)

where python >nul 2>nul
if errorlevel 1 (
  echo [error] python not found. Install Python or a real Redis on 127.0.0.1:6379.
  pause
  exit /b 1
)

echo [redis] starting local dev redis on 127.0.0.1:6379
echo Keep this window open while using the app.
python "tools\dev\redis-dev.py"
pause
