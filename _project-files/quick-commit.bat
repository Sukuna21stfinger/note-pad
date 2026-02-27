@echo off
REM Quick Git Commit and Push Script
REM Simple version for quick saves

setlocal enabledelayedexpansion

cls
echo.
echo ╔════════════════════════════════════════╗
echo ║  Advanced Notepad - Quick Git Commit   ║
echo ╚════════════════════════════════════════╝
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git is not installed
    pause
    exit /b 1
)

REM Show current status
echo [STATUS]
for /f "tokens=*" %%i in ('git status --short') do (
    if "%%i"=="" (
        echo No changes detected
    ) else (
        echo %%i
    )
)

echo.
set /p MSG="Enter commit message (or leave blank): "

if "!MSG!"=="" (
    set MSG=Update Advanced Notepad
)

echo.
echo [COMMITTING]
git add -A
git commit -m "!MSG!" 2>nul
if errorlevel 1 echo Note: No new changes

echo.
echo [PUSHING]
git push origin HEAD 2>nul
if errorlevel 1 (
    echo Tip: Run "git push --set-upstream origin main" or "git push --set-upstream origin master"
) else (
    echo ✓ Pushed successfully
)

echo.
echo [DONE]
echo.
pause
