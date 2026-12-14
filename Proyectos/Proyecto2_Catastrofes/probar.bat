@echo off
cd /d "%~dp0"
"..\CNN\.venv\Scripts\python.exe" probar_video.py %1
pause
