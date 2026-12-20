@echo off
cd /d "%~dp0"
docker compose exec -T ordago python comprobar_demo.py
if errorlevel 1 echo Revisa INICIAR.cmd y los mensajes anteriores.
pause
