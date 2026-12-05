@echo off
cd /d "%~dp0"
start /B python -m uvicorn app:app --host 127.0.0.1 --port 8050
timeout /t 10 /nobreak >nul
start "" "http://127.0.0.1:8050"
pause
