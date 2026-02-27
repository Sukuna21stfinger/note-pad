@echo off
REM Quick rebuild script - closes any running notepad before rebuilding

echo ========================================
echo Advanced Notepad - Quick Rebuild
echo ========================================
echo.
echo Closing any running Advanced Notepad instances...

taskkill /IM AdvancedNotepad.exe /F /T >nul 2>&1

echo.
echo Waiting for cleanup...
timeout /t 2 /nobreak >nul

echo.
echo Rebuilding executable...
echo.

REM Build using PyInstaller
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
    echo ✓ Build completed successfully!
    echo ========================================
    echo.
    echo Launching application...
    timeout /t 2 /nobreak >nul
    start "" "dist\AdvancedNotepad.exe"
) else (
    echo.
    echo ✗ Build failed
    pause
    exit /b 1
)
