@echo off
echo ==========================================
echo 🎯 CUSTOM PATHS VOD CHECKER - Interactive
echo ==========================================
echo.
echo This will check multiple series using exact paths like:
echo   • series/ramadan2024/al_atawla/al_atawla
echo   • library/series/alwgh_ela25er/alwgh_ela25er
echo.
echo ✅ Uses the SAME working logic as simple_vod_checker.py
echo ✅ Enter multiple series paths manually
echo ✅ Generate comprehensive HTML report
echo ✅ Fast parallel processing
echo ✅ Perfect for checking series from different folders
echo.
echo IMPORTANT: Use the same path format as your working simple_vod_checker.py
echo If simple_vod_checker.py uses: SERIES_PATH = "series/ramadan2024/al_hashasheen"
echo Then enter: series/ramadan2024/al_hashasheen/al_hashasheen
echo.
pause

:MENU
python custom_paths_checker.py --interactive

echo.
echo 🎉 Custom paths check complete! Check the HTML report for results.
echo.
echo ==========================================
echo What would you like to do?
echo ==========================================
echo 1. Run another check
echo 2. Exit
echo.
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" goto MENU
if "%choice%"=="2" goto EXIT

echo Invalid choice, exiting...
:EXIT
