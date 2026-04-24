@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1

cd /d "%~dp0"

if not exist "custom_paths_checker.py" (
    echo Error: custom_paths_checker.py not found!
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
echo   python custom_paths_checker.py --interactive
echo   py custom_paths_checker.py --interactive
echo.
pause
exit /b 1

:python_found
echo Found Python: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

echo ==========================================
echo CUSTOM PATHS VOD CHECKER
echo ==========================================
echo.
echo This will check multiple series by specifying exact paths.
echo Automatic token management is enabled!
echo.
echo Sample paths file: sample_paths.txt
echo Config file: token_config.json
echo.

:MENU
echo Choose an option:
echo 1. Interactive Mode (Enter paths manually)
echo 2. Use paths from sample_paths.txt
echo 3. Use custom paths file
echo 4. Exit
echo.
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto INTERACTIVE
if "%choice%"=="2" goto SAMPLE_FILE
if "%choice%"=="3" goto CUSTOM_FILE
if "%choice%"=="4" goto EXIT

echo Invalid choice, please try again.
pause
goto MENU

:INTERACTIVE
echo.
echo Starting interactive mode...
echo Current directory: %CD%
echo Running: %PYTHON_CMD% custom_paths_checker.py --interactive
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

%PYTHON_CMD% custom_paths_checker.py --interactive
set PYTHON_EXIT_CODE=!errorlevel!
if !PYTHON_EXIT_CODE! neq 0 (
    echo.
    echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
    echo Check the error message above.
    echo.
    echo Troubleshooting:
    echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
    echo 2. Check that token_config.json exists and is properly configured
    echo 3. Try running directly: %PYTHON_CMD% custom_paths_checker.py --interactive
    pause
)
goto CONTINUE

:SAMPLE_FILE
echo.
echo Using sample_paths.txt...
if exist sample_paths.txt (
    echo Current directory: %CD%
    echo Running: %PYTHON_CMD% custom_paths_checker.py --paths-file sample_paths.txt
    echo.
    %PYTHON_CMD% custom_paths_checker.py --paths-file sample_paths.txt
    set PYTHON_EXIT_CODE=!errorlevel!
    if !PYTHON_EXIT_CODE! neq 0 (
        echo.
        echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
        echo Check the error message above.
        echo.
        echo Troubleshooting:
        echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
        echo 2. Check that token_config.json exists and is properly configured
        echo 3. Verify sample_paths.txt contains valid paths
        pause
    )
) else (
    echo sample_paths.txt not found!
    echo Current directory: %CD%
    echo Please create it with your series paths, one per line.
    pause
)
goto CONTINUE

:CUSTOM_FILE
echo.
set /p filepath="Enter path to your paths file: "
if "!filepath!"=="" (
    echo No file path provided!
    pause
    goto MENU
)
if exist "!filepath!" (
    echo Current directory: %CD%
    echo Running: %PYTHON_CMD% custom_paths_checker.py --paths-file "!filepath!"
    echo.
    %PYTHON_CMD% custom_paths_checker.py --paths-file "!filepath!"
    set PYTHON_EXIT_CODE=!errorlevel!
    if !PYTHON_EXIT_CODE! neq 0 (
        echo.
        echo Error running script (Exit code: !PYTHON_EXIT_CODE!).
        echo Check the error message above.
        echo.
        echo Troubleshooting:
        echo 1. Make sure all required Python packages are installed: pip install -r requirements.txt
        echo 2. Check that token_config.json exists and is properly configured
        echo 3. Verify the paths file contains valid paths
        pause
    )
) else (
    echo File not found: !filepath!
    echo Current directory: %CD%
    pause
)
goto CONTINUE

:CONTINUE
echo.
echo ==========================================
echo Check complete! What would you like to do?
echo.
echo 1. Run another check
echo 2. Exit
echo.
set /p continue_choice="Enter your choice (1-2): "

if "%continue_choice%"=="1" goto MENU
goto EXIT

:EXIT
echo.
echo Goodbye!
timeout 2 > nul
exit /b 0
