@echo off
chcp 65001 >nul 2>&1
title J.A.R.V.I.S. OMEGA - Terminal Complet
color 0A
cd /d "%~dp0"
cd backend\python
echo.
echo  JARVIS OMEGA TERMINAL — 120+ commandes
echo  Tapez: help | jarvis doctor | jarvis scene cinema
echo.
python jarvis_launcher.py --cli
cd ..\..
pause
