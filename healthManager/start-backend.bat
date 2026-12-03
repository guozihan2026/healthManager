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

REM 3) first run: create database and import demo data
REM    health_manager.sql already shifts dates to today and fills 90 days of history
set "MYSQL_EXE="
where mysql >nul 2>nul && set "MYSQL_EXE=mysql"
if not defined MYSQL_EXE if exist "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" set "MYSQL_EXE=C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
if not defined MYSQL_EXE goto :db_skip

"%MYSQL_EXE%" -uroot -p123456 -N -B -e "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name='health_manager';" > "%TEMP%\hm_db_flag.txt" 2>nul
set "DB_EXISTS="
set /p DB_EXISTS=<"%TEMP%\hm_db_flag.txt"
del "%TEMP%\hm_db_flag.txt" >nul 2>nul

if not "%DB_EXISTS%"=="0" goto :db_ready

echo [db] first run: creating database health_manager and importing demo data ...
"%MYSQL_EXE%" -uroot -p123456 --default-character-set=utf8mb4 < "output\codegen\health_manager.sql"
if errorlevel 1 (
  echo [error] import failed, please check MySQL account in backend\src\main\resources\application.yml
  pause
  exit /b 1
)
"%MYSQL_EXE%" -uroot -p123456 --default-character-set=utf8mb4 health_manager < "backend\sql\dept_emp.sql"
echo [db] done: 90 days of demo data imported.

:db_ready
:db_skip

REM 4) start backend (workdir must be backend so that ./files is found)
echo [backend] http://localhost:8080
cd backend
java -jar target\health-manager-1.1.0.jar --server.port=8080
pause
