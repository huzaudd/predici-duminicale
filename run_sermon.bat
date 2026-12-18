@echo off
cd /d "%~dp0src"

"..\.venv\Scripts\python.exe" "main.py" >> "%~dp0sermon_log.txt" 2>&1

exit /b %errorlevel%