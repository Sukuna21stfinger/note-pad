@echo off
REM ═══════════════════════════════════════════════════════════
REM   NOTEPAD - Advanced Notepad Application
REM ═══════════════════════════════════════════════════════════

setlocal enabledelayedexpansion
cd /d "%~dp0"

REM Check if the built executable exists
if exist "dist\AdvancedNotepad.exe" (
    start "" "dist\AdvancedNotepad.exe"
    exit /b 0
)

REM Otherwise, run from Python source
echo Running from Python source...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org
    echo.
    pause
    exit /b 1
)

REM Install dependencies if needed
python -c "import PyQt5" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r _project-files\requirements.txt
)

REM Launch the application
python src\main.py

