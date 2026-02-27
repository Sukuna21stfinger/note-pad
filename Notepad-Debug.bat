@echo off
REM Debug launcher for Advanced Notepad
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo Launching Advanced Notepad (Debug Mode)...
echo.

REM Try to run the exe
if exist "dist\AdvancedNotepad.exe" (
    echo Found executable at: dist\AdvancedNotepad.exe
    echo Launching...
    start "Advanced Notepad" "dist\AdvancedNotepad.exe"
    timeout /t 3
    echo If the app didn't open, check:
    echo 1. Windows firewall isn't blocking it
    echo 2. Your keyboard/mouse are responsive
    echo 3. Check taskbar for the window
    pause
) else (
    echo ERROR: dist\AdvancedNotepad.exe not found!
    echo Please rebuild using: _project-files\build.bat
    pause
    exit /b 1
)
