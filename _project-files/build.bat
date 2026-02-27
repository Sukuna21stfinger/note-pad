@echo off
REM Build script for Advanced Notepad
REM This script creates a standalone executable using PyInstaller

echo ========================================
echo Advanced Notepad - Build Script
echo ========================================
echo.

REM Check if PyInstaller is installed
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    python -m pip install pyinstaller
)

echo.
echo Building executable...
echo.

REM Create the executable
python -m PyInstaller --onefile ^
    --windowed ^
    --icon=data/notepad_icon.png ^
    --name AdvancedNotepad ^
    --distpath ./dist ^
    --workpath ./build ^
    --specpath . ^
    --add-data "data;data" ^
    --add-data "src;src" ^
    src/main.py

if errorlevel 0 (
    echo.
    echo ========================================
    echo Build completed successfully!
    echo ========================================
    echo.
    echo Executable location: dist/AdvancedNotepad.exe
    echo.
    pause
) else (
    echo.
    echo Build failed!
    pause
    exit /b 1
)
