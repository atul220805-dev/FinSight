@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto install
python -m venv .venv || py -3 -m venv .venv || goto fail
:install
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe run.py || goto fail
exit /b 0
:fail
echo Startup failed. Check the error above.
pause
exit /b 1
