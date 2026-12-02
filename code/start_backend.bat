@echo off
title Faculty Upgradation Platform - Backend
cd /d "%~dp0"
set "PATH=C:\Users\megha\anaconda3;C:\Users\megha\anaconda3\Scripts;C:\Users\megha\AppData\Local\Python\bin;%PATH%"
echo ======================================================
echo  Starting Faculty Upgradation Platform - Backend API
echo  Directory: %~dp0
echo  URL: http://localhost:5000
echo ======================================================
python run.py
pause
