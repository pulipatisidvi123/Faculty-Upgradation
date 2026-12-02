@echo off
title Faculty Upgradation Platform - Frontend
cd /d "%~dp0frontend"
set "PATH=C:\Program Files\nodejs;C:\Users\megha\.gemini\antigravity\scratch\nodejs;%PATH%"
echo ======================================================
echo  Starting Faculty Upgradation Platform - Frontend UI
echo  Directory: %~dp0frontend
echo  URL: http://localhost:3000
echo ======================================================
call npm run dev -- --host 0.0.0.0 --port 3000
pause
