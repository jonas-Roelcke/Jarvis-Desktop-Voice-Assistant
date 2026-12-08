@echo off
chcp 65001 >nul
title ULTRON AI Setup

echo.
echo ============================================================
echo            ULTRON AI PROVIDER SETUP
echo ============================================================
echo.

:MENU
echo Waehle eine Option:
echo.
echo [1] free-claude-code installieren (Empfohlen - Alle Provider)
echo [2] Ollama installieren (Offline AI)
echo [3] API Keys einrichten (Groq, OpenRouter, Gemini)
echo [4] AI Status testen
echo [5] Beenden
echo.
set /p choice="Deine Wahl (1-5): "

if "%choice%"=="1" goto FREECLAUDE
if "%choice%"=="2" goto OLLAMA
if "%choice%"=="3" goto APIKEYS
if "%choice%"=="4" goto TEST
if "%choice%"=="5" goto END

echo Ungueltige Wahl!
goto MENU

:FREECLAUDE
echo.
echo === FREE-CLAUDE-CODE INSTALLATION ===
echo.

if exist "..\free-claude-code" (
    echo free-claude-code bereits vorhanden!
    cd ..\free-claude-code
    goto STARTSERVER
)

echo Klone Repository...
cd ..
git clone https://github.com/Alishahryar1/free-claude-code.git
cd free-claude-code

echo.
echo Erstelle .env Datei...
if not exist ".env" (
    copy .env.example .env >nul 2>&1
    echo .env erstellt! Bitte API Keys eintragen.
)

echo.
echo Installiere Dependencies...
pip install -r requirements.txt

:STARTSERVER
echo.
echo ============================================================
echo free-claude-code ist bereit!
echo.
echo Starte den Server mit: python main.py
echo Der Server laeuft dann auf http://localhost:4000
echo.
echo ULTRON verbindet sich automatisch!
echo ============================================================
echo.
pause
cd ..\ULTRON
goto MENU

:OLLAMA
echo.
echo === OLLAMA INSTALLATION ===
echo.
echo 1. Oeffne: https://ollama.ai/download
echo 2. Lade Windows Version herunter
echo 3. Installiere Ollama
echo 4. Oeffne CMD und tippe: ollama pull llama3.2
echo.
echo Ollama wird automatisch erkannt wenn es laeuft!
echo.
start https://ollama.ai/download
pause
goto MENU

:APIKEYS
echo.
echo === API KEYS EINRICHTEN ===
echo.
echo Die API Keys werden in der Windows Umgebung gespeichert.
echo.

echo --- GROQ (Kostenlos, sehr schnell) ---
echo Hole Key von: https://console.groq.com/keys
set /p GROQ_KEY="GROQ API Key (Enter zum Ueberspringen): "
if not "%GROQ_KEY%"=="" (
    setx GROQ_API_KEY "%GROQ_KEY%" >nul
    echo GROQ_API_KEY gespeichert!
)

echo.
echo --- OPENROUTER (Kostenlose Models verfuegbar) ---
echo Hole Key von: https://openrouter.ai/keys
set /p OR_KEY="OpenRouter API Key (Enter zum Ueberspringen): "
if not "%OR_KEY%"=="" (
    setx OPENROUTER_API_KEY "%OR_KEY%" >nul
    echo OPENROUTER_API_KEY gespeichert!
)

echo.
echo --- GEMINI (Google, kostenlos) ---
echo Hole Key von: https://aistudio.google.com/app/apikey
set /p GEM_KEY="Gemini API Key (Enter zum Ueberspringen): "
if not "%GEM_KEY%"=="" (
    setx GEMINI_API_KEY "%GEM_KEY%" >nul
    echo GEMINI_API_KEY gespeichert!
)

echo.
echo API Keys gespeichert! Starte CMD neu damit sie aktiv werden.
echo.
pause
goto MENU

:TEST
echo.
echo === AI PROVIDER STATUS ===
echo.
python -c "from modules.ai_providers import show_ai_status; show_ai_status()"
echo.
pause
goto MENU

:END
echo.
echo Auf Wiedersehen!
exit /b 0
