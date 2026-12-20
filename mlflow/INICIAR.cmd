@echo off
cd /d "%~dp0"
where docker >nul 2>&1 || (echo Docker Desktop no esta instalado. & pause & exit /b 1)
docker info >nul 2>&1 || (echo Abre Docker Desktop y espera a que inicie. & pause & exit /b 1)
docker compose up -d --build
if errorlevel 1 (echo Error de arranque. & pause & exit /b 1)
echo Abre http://127.0.0.1:5001 cuando termine la importacion.
start "" "http://127.0.0.1:5001"
docker compose logs -f mlflow
pause
