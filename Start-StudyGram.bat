@echo off
title StudyGram App Server
cd /d "%~dp0"
echo Starting StudyGram...
start "" "http://127.0.0.1:5000"
".\venv\Scripts\python.exe" -m backend.app
pause
