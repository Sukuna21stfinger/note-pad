@echo off
REM Advanced Notepad - Git Commit and Push Script
REM This script commits changes and pushes to the remote repository

setlocal enabledelayedexpansion

echo ========================================
echo Advanced Notepad - Git Operations
echo ========================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo Error: Git is not installed or not in PATH
    echo Please install Git and try again
    pause
    exit /b 1
)

REM Check if we're in a git repository
git rev-parse --git-dir >nul 2>&1
if errorlevel 1 (
    echo Error: Not in a git repository
    echo Please run this script from the project root directory
    pause
    exit /b 1
)

echo.
echo Current status:
git status --short
echo.

REM Get current branch
for /f "tokens=*" %%i in ('git rev-parse --abbrev-ref HEAD') do set CURRENT_BRANCH=%%i

REM Prompt for commit message if not provided
set COMMIT_MSG=%1
if "!COMMIT_MSG!"=="" (
    echo Enter commit message (or press Enter for default):
    set /p COMMIT_MSG="Commit message: "
)

if "!COMMIT_MSG!"=="" (
    set COMMIT_MSG=Update: Advanced Notepad - Added features and improvements
)

echo.
echo ========== OPERATIONS ==========
echo Branch: !CURRENT_BRANCH!
echo Commit message: !COMMIT_MSG!
echo.

REM Stage all changes
echo [1/3] Staging changes...
git add -A
if errorlevel 1 (
    echo Error: Failed to stage changes
    pause
    exit /b 1
)
echo ✓ Changes staged

echo.
echo [2/3] Committing changes...
git commit -m "!COMMIT_MSG!"
if errorlevel 1 (
    echo Note: No changes to commit
    echo (This is not an error if there are no new changes)
)

echo.
echo [3/3] Pushing to remote...
git push origin !CURRENT_BRANCH!
if errorlevel 1 (
    echo Warning: Failed to push to remote
    echo You may need to configure the remote repository
    echo Try: git remote add origin &lt;repository-url&gt;
    echo Or: git push --set-upstream origin !CURRENT_BRANCH!
    echo.
    pause
) else (
    echo ✓ Successfully pushed to remote
)

echo.
echo ========================================
echo Git operations completed!
echo ========================================
echo.

pause
