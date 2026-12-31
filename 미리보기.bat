@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
python -B build\feeds.py
python -B build\build.py --out "..\홈페이지 시안" --preview
if errorlevel 1 (pause & exit /b 1)
start "" "..\홈페이지 시안\index.html"
