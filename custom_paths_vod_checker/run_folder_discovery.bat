@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1

cd /d "%~dp0"

if not exist "folder_discovery_checker.py" (
    echo Error: folder_discovery_checker.py not found!
    echo Current directory: %CD%
    echo Batch file location: %~dp0
    echo.
    echo Please make sure you're running this from the correct directory.
    pause
    exit /b 1
)

set PYTHONIOENCODING=utf-8

set PYTHON_CMD=
set PYTHON_FOUND=0

python --version >nul 2>&1
if %errorlevel% equ 0 (
    python -c "import sys; exit(0)" >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python
        set PYTHON_FOUND=1
        goto :python_found
    )
)

py --version >nul 2>&1
if %errorlevel% equ 0 (
    py -c "import sys; exit(0)" >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=py
        set PYTHON_FOUND=1
        goto :python_found
    )
)

python3 --version >nul 2>&1
if %errorlevel% equ 0 (
    python3 -c "import sys; exit(0)" >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python3
        set PYTHON_FOUND=1
        goto :python_found
    )
)

echo Python not found or not working!
echo.
echo Please install Python 3.7+ and ensure it's accessible.
echo.
echo Tried: python, py, python3
echo Current directory: %CD%
echo.
echo You can also run directly:
echo   python folder_discovery_checker.py --interactive
echo   py folder_discovery_checker.py --interactive
echo.
pause
exit /b 1

:python_found
echo Found Python: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

echo ==========================================
echo FOLDER DISCOVERY VOD CHECKER
echo ==========================================
echo.
echo Automatically discover and check series from folders!
echo Automatic token management enabled
echo Live folder discovery from server
echo.

:MENU
echo Choose an option:
echo 1. Interactive Mode (Guided discovery and selection)
echo 2. Check All Folders (ramadan2022, ramadan2023, etc.)
echo 3. Check All Individual Series
echo 4. Check Specific Folder
echo 5. Exit
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto INTERACTIVE
if "%choice%"=="2" goto ALL_FOLDERS
if "%choice%"=="3" goto INDIVIDUAL_SERIES
if "%choice%"=="4" goto SPECIFIC_FOLDER
if "%choice%"=="5" goto EXIT

echo Invalid choice, please try again.
pause
goto MENU

:INTERACTIVE
echo.
echo Starting interactive discovery mode...
echo This will guide you through folder discovery and selection.
echo Current directory: %CD%
echo Running: %PYTHON_CMD% folder_discovery_checker.py --interactive
echo.

echo Checking dependencies...
%PYTHON_CMD% -c "import requests, tqdm" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo Missing dependencies detected!
    echo Installing required packages...
    %PYTHON_CMD% -m pip install -r requirements.txt --quiet
    if %errorlevel% neq 0 (
        echo Failed to install dependencies!
        echo Please run manually: %PYTHON_CMD% -m pip install -r requirements.txt
        pause
        goto MENU
    )
    echo Dependencies installed successfully!
    echo.
)

%PYTHON_CMD% folder_discovery_checker.py --interactive
set PYTHON_EXIT_CODE=!errorlevel!
if !PYTHON_EXIT_CODE! neq 0 (
    echo.
    echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
    echo Check the error message above.
    echo.
    echo Troubleshooting:
    echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
    echo 2. Check that token_config.json exists and is properly configured
    echo 3. Try running directly: %PYTHON_CMD% folder_discovery_checker.py --interactive
    pause
)
goto CONTINUE

:ALL_FOLDERS
echo.
echo Checking all discovered folders...
echo This will automatically find and check all folder-based series.
echo Current directory: %CD%
echo Running: %PYTHON_CMD% folder_discovery_checker.py --all-folders
echo.
%PYTHON_CMD% folder_discovery_checker.py --all-folders
set PYTHON_EXIT_CODE=!errorlevel!
if !PYTHON_EXIT_CODE! neq 0 (
    echo.
    echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
    echo Check the error message above.
    echo.
    echo Troubleshooting:
    echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
    echo 2. Check that token_config.json exists and is properly configured
    echo 3. Verify server connectivity and token validity
    pause
)
goto CONTINUE

:INDIVIDUAL_SERIES
echo.
echo Checking all individual series...
echo This will check series that are not in year-based folders.
echo Current directory: %CD%
echo Running: %PYTHON_CMD% folder_discovery_checker.py --individual-series
echo.
%PYTHON_CMD% folder_discovery_checker.py --individual-series
set PYTHON_EXIT_CODE=!errorlevel!
if !PYTHON_EXIT_CODE! neq 0 (
    echo.
    echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
    echo Check the error message above.
    echo.
    echo Troubleshooting:
    echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
    echo 2. Check that token_config.json exists and is properly configured
    echo 3. Verify server connectivity and token validity
    pause
)
goto CONTINUE

:SPECIFIC_FOLDER
echo.
set /p folder_name="Enter folder name (e.g., ramadan2022): "
if "!folder_name!"=="" (
    echo No folder name provided!
    pause
    goto MENU
)
echo.
echo Checking folder: !folder_name!
echo Current directory: %CD%
echo Running: %PYTHON_CMD% folder_discovery_checker.py --folder "!folder_name!"
echo.
%PYTHON_CMD% folder_discovery_checker.py --folder "!folder_name!"
set PYTHON_EXIT_CODE=!errorlevel!
if !PYTHON_EXIT_CODE! neq 0 (
    echo.
    echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
    echo Check the error message above.
    echo.
    echo Troubleshooting:
    echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
    echo 2. Check that token_config.json exists and is properly configured
    echo 3. Verify the folder name is correct and exists on the server
    echo 4. Verify server connectivity and token validity
    pause
)
goto CONTINUE

:CONTINUE
echo.
echo ==========================================
echo Check complete! What would you like to do?
echo.
echo 1. Run another check
echo 2. View different discovery mode
echo 3. Exit
echo.
set /p continue_choice="Enter your choice (1-3): "

if "%continue_choice%"=="1" goto MENU
if "%continue_choice%"=="2" goto MENU
goto EXIT

:EXIT
echo.
echo Goodbye!
echo.
echo Tip: The folder discovery checker automatically finds new content
echo    added to your server without any configuration changes!
echo.
timeout 3 > nul
exit /b 0
