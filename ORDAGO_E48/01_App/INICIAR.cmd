@echo off
cd /d "%~dp0"
docker compose up --build -d --wait
if errorlevel 1 (
  echo Revisa Docker Desktop y el mensaje de error.
  pause
  exit /b 1
)
start "" http://127.0.0.1:8000
