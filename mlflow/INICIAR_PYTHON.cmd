@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if errorlevel 1 (pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (pause & exit /b 1)
echo Abre http://127.0.0.1:5001 cuando aparezca ORDAGO MLflow listo.
.venv\Scripts\python.exe arrancar.py
pause
