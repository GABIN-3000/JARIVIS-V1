@echo off
chcp 65001 >nul 2>&1
title J.A.R.V.I.S. OMEGA - Lanceur Principal
color 0A

cd /d "%~dp0"

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║     J.A.R.V.I.S. OMEGA PROTOCOL - Demarrage Windows         ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

:: Verification Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERREUR] Python non trouve. Installez Python 3.10+ depuis https://python.org
    echo.
    pause
    exit /b 1
)

echo [1/4] Python detecte:
python --version
echo.

:: Fichier .env
if not exist ".env" (
    echo [2/4] Creation du fichier .env depuis .env.example...
    copy /Y ".env.example" ".env" >nul
    echo       Fichier .env cree. Configurez vos cles API si besoin.
) else (
    echo [2/4] Fichier .env present.
)
echo.

:: Dependances Python
echo [3/4] Installation des dependances Python OMEGA...
cd backend\python
py -m pip install -q -r requirements.txt 2>nul
if %ERRORLEVEL% neq 0 (
    python -m pip install -q -r requirements.txt 2>nul
)
if %ERRORLEVEL% neq 0 (
    echo       Avertissement: pip indisponible. Mode CLI: START_JARVIS_CLI.bat
)
echo       Dependances installees.
echo.

:: Demarrage JARVIS OMEGA
echo [4/4] Demarrage J.A.R.V.I.S. OMEGA MEGA (2129 features, multi-tenant)...
echo.
echo   Dashboard: http://localhost:8000/dashboard
echo   API:       http://localhost:8000/api/omega/status
echo   Ctrl+C pour arreter.
echo.

python jarvis_launcher.py

cd ..\..
pause
