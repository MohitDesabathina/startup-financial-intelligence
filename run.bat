@echo off
cd /d "%~dp0"
set "RUNWAY_SUITE=%1"
.venv\Scripts\python.exe server.py
exit /b %errorlevel%
