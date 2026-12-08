@echo off
chcp 65001 >nul
title ULTRON AI Installer

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║   ██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗     ║
echo ║   ██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║     ║
echo ║   ██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║     ║
echo ║   ██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║     ║
echo ║   ╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║     ║
echo ║    ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝     ║
echo ║                                                           ║
echo ║              🤖 ULTRON AI Installer v2.0                  ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python ist nicht installiert!
    echo.
    echo 📥 Bitte Python herunterladen von:
    echo    https://www.python.org/downloads/
    echo.
    echo ⚠️  WICHTIG: Bei der Installation "Add Python to PATH" ankreuzen!
    echo.
    pause
    start https://www.python.org/downloads/
    exit /b 1
)

echo ✅ Python gefunden!
python --version
echo.

:: Check for pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip nicht gefunden, versuche zu installieren...
    python -m ensurepip --upgrade
)

echo.
echo 📦 Installiere Pakete... (kann 1-2 Minuten dauern)
echo.

:: Install requirements
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ⚠️  Einige Pakete konnten nicht installiert werden.
    echo    ULTRON startet trotzdem - manche Features fehlen evtl.
    echo.
)

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo ✅ Installation abgeschlossen!
echo.
echo 🚀 Starte ULTRON...
echo.
echo ════════════════════════════════════════════════════════════
echo.

:: Start ULTRON
python ultron_v2.py

:: If ULTRON exits, pause so user can see any errors
echo.
echo.
echo ULTRON wurde beendet.
pause
