@echo off
chcp 65001 >nul 2>&1
title J.A.R.V.I.S. OMEGA - Mode CLI Terminal
color 0A
cd /d "%~dp0"
cd backend\python
python jarvis_launcher.py --cli
cd ..\..
pause
