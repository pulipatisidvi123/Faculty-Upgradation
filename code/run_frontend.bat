@echo off
set "PATH=C:\Users\megha\.gemini\antigravity\scratch\nodejs;%PATH%"
cd /d "C:\Users\megha\.gemini\antigravity\scratch\faculty-upgradation-platform\frontend"
echo [Node] Using node from:
where node
echo [NPM] Installing frontend dependencies...
call npm install --legacy-peer-deps
echo [Vite] Starting frontend dev server on port 3000...
call npm run dev -- --host 0.0.0.0 --port 3000
