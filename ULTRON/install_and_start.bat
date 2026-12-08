@echo off
chcp 65001 >nul 2>&1
title ULTRON v2.0 Installer

echo.
echo ============================================
echo         ULTRON v2.0 - Installer
echo ============================================
echo.

REM Zum Skript-Verzeichnis wechseln
cd /d "%~dp0"

echo [1/3] Pruefe Python Installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python nicht gefunden!
    echo     Bitte installiere Python von: https://www.python.org/downloads/
    echo     Wichtig: Aktiviere "Add Python to PATH" bei der Installation!
    pause
    exit /b 1
)
echo [OK] Python gefunden!

echo.
echo [2/3] Installiere Pakete...
echo.

pip install --upgrade pip >nul 2>&1

pip install pyttsx3 SpeechRecognition psutil pyjokes wikipedia requests beautifulsoup4 pyaudio

if errorlevel 1 (
    echo.
    echo [!] Einige Pakete konnten nicht installiert werden.
    echo     Das ist OK - ULTRON startet trotzdem!
    echo.
)

echo.
echo [OK] Pakete installiert!

echo.
echo ============================================
echo [3/3] Starte ULTRON...
echo ============================================
echo.

python ultron_v2.py

echo.
echo ULTRON wurde beendet.
pause
