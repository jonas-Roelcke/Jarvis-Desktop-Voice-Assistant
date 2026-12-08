@echo off
title ULTRON AI Installer

echo.
echo ============================================================
echo.
echo     U L T R O N   A I   -   I n s t a l l e r   v 2 . 0
echo.
echo ============================================================
echo.

:: Wechsle in den Ordner wo das Script liegt
cd /d "%~dp0"

echo [INFO] Aktueller Ordner: %CD%
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [FEHLER] Python ist nicht installiert!
    echo.
    echo Bitte Python herunterladen von:
    echo    https://www.python.org/downloads/
    echo.
    echo WICHTIG: Bei der Installation "Add Python to PATH" ankreuzen!
    echo.
    pause
    start https://www.python.org/downloads/
    exit /b 1
)

echo [OK] Python gefunden!
python --version
echo.

:: Check for pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo [INFO] pip nicht gefunden, versuche zu installieren...
    python -m ensurepip --upgrade
)

echo.
echo [INFO] Installiere Pakete... (kann 1-2 Minuten dauern)
echo.

:: Check if requirements.txt exists
if not exist "requirements.txt" (
    echo [FEHLER] requirements.txt nicht gefunden!
    echo [INFO] Stelle sicher dass du im ULTRON Ordner bist.
    echo.
    pause
    exit /b 1
)

:: Install requirements
pip install -r requirements.txt

echo.
echo ============================================================
echo.
echo [OK] Installation abgeschlossen!
echo.
echo [INFO] Starte ULTRON...
echo.
echo ============================================================
echo.

:: Check if ultron_v2.py exists
if not exist "ultron_v2.py" (
    echo [FEHLER] ultron_v2.py nicht gefunden!
    echo [INFO] Stelle sicher dass du im ULTRON Ordner bist.
    echo.
    pause
    exit /b 1
)

:: Start ULTRON
python ultron_v2.py

:: If ULTRON exits, pause so user can see any errors
echo.
echo.
echo ULTRON wurde beendet.
pause
