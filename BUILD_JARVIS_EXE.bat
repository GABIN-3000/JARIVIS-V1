@echo off
chcp 65001 >nul 2>&1
title J.A.R.V.I.S. - Build EXE
color 0B

cd /d "%~dp0"

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║     J.A.R.V.I.S. OMEGA - Compilation en .EXE (PyInstaller)  ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERREUR] Python requis.
    pause
    exit /b 1
)

cd backend\python

echo Installation PyInstaller...
python -m pip install -q pyinstaller flask flask-cors python-dotenv requests

echo.
echo Compilation en cours (peut prendre 2-5 minutes)...
echo.

python -m PyInstaller ^
    --onefile ^
    --name JARVIS_OMEGA ^
    --add-data "static;static" ^
    --add-data "systems;systems" ^
    --hidden-import=systems ^
    --hidden-import=systems.omega_orchestrator ^
    --hidden-import=systems.sentinel_system ^
    --hidden-import=systems.netwatch_system ^
    --hidden-import=systems.powergrid_system ^
    --hidden-import=systems.eyecore_system ^
    --hidden-import=systems.vox_system ^
    --hidden-import=systems.omega_ai_system ^
    --hidden-import=systems.homemind_system ^
    --hidden-import=systems.bluelink_system ^
    --hidden-import=systems.extended_systems ^
    --console ^
    jarvis_launcher.py

if %ERRORLEVEL% equ 0 (
    echo.
    echo ══════════════════════════════════════════════════════════
    echo   SUCCES! Executable cree:
    echo   backend\python\dist\JARVIS_OMEGA.exe
    echo ══════════════════════════════════════════════════════════
    echo.
    echo Copie vers la racine du projet...
    copy /Y "dist\JARVIS_OMEGA.exe" "..\..\JARVIS_OMEGA.exe" >nul
    echo   JARVIS_OMEGA.exe disponible a la racine du projet.
) else (
    echo [ERREUR] Compilation echouee.
)

cd ..\..
pause
