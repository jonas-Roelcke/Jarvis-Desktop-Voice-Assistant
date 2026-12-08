@echo off
title ULTRON AI Assistant
color 0A

echo.
echo ██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
echo ██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
echo ██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
echo ██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
echo ╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
echo  ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
echo.
echo Starting ULTRON AI Assistant...
echo.

REM Check if venv exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated.
) else (
    echo No virtual environment found. Using system Python.
)

REM Start ULTRON
python ultron.py

pause
