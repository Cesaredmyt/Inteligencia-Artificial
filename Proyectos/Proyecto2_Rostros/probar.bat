@echo off
cd /d "%~dp0"
"..\CNN\.venv\Scripts\python.exe" reconocer.py %1
pause
