@echo off
echo ==========================================
echo 🎯 CUSTOM PATHS FROM FILE - VOD Checker
echo ==========================================
echo.
echo This will check series paths from a file:
echo.
echo 1. Edit 'sample_paths.txt' with your series paths
echo 2. Run this batch file
echo 3. Get comprehensive HTML report
echo.
echo Path formats supported:
echo   • series/ramadan2024/al_atawla/al_atawla
echo   • library/series/alwgh_ela25er/alwgh_ela25er
echo   • series/2023/drama_series/drama_series
echo.

if not exist "sample_paths.txt" (
    echo ❌ sample_paths.txt not found!
    echo Please create the file with your series paths.
    pause
    exit /b
)

echo Found sample_paths.txt file.
echo.
set /p TOKEN="Enter your authentication token: "
if "%TOKEN%"=="" (
    echo Token is required!
    pause
    exit /b
)

echo.
echo Starting custom paths checker...

:MENU
python custom_paths_checker.py --paths-file sample_paths.txt --token %TOKEN%

echo.
echo 🎉 Check complete! Look for the HTML report.
echo.
echo ==========================================
echo What would you like to do?
echo ==========================================
echo 1. Run another check
echo 2. Exit
echo.
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo.
    set /p TOKEN="Enter your authentication token: "
    if "%TOKEN%"=="" (
        echo Token is required!
        pause
        goto EXIT
    )
    goto MENU
)
if "%choice%"=="2" goto EXIT

echo Invalid choice, exiting...
:EXIT
