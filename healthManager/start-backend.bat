@echo off
setlocal
cd /d "%~dp0"
title healthManager - backend 8080

REM 1) build jar if missing
if not exist "backend\target\health-manager-1.1.0.jar" (
  echo [build] jar not found, running maven package ...
  call "output\codegen\tools\apache-maven-3.9.9\bin\mvn.cmd" -s "output\codegen\tools\settings.xml" -f "backend\pom.xml" -DskipTests package
  if errorlevel 1 (
    echo [error] maven build failed
    pause
    exit /b 1
  )
)

REM 2) start local dev redis if 6379 is not listening
netstat -ano | findstr ":6379" | findstr "LISTENING" >nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo [warn] Redis is NOT running and python not found.
    echo        Please start a real Redis on 127.0.0.1:6379.
    pause
  ) else (
    echo [redis] starting local dev redis on 127.0.0.1:6379
    start "redis-dev" /min python "tools\dev\redis-dev.py"
    ping -n 3 127.0.0.1 >nul
  )
)

REM 3) start backend (workdir must be backend so that ./files is found)
echo [backend] http://localhost:8080
cd backend
java -jar target\health-manager-1.1.0.jar --server.port=8080
pause
