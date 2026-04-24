@echo off
echo ==========================================
echo 📁 FOLDER VOD CHECKER - Interactive Mode
echo ==========================================
echo.
echo This will:
echo ✅ Discover all available folders on your server
echo ✅ Let you pick which folder to check completely
echo ✅ Check ALL series inside that folder
echo ✅ Generate a comprehensive HTML report
echo ✅ Use parallel processing for speed
echo.
echo Perfect for checking entire categories like:
echo   • ramadan2024 (all Ramadan series)
echo   • 2023 (all 2023 series)  
echo   • movies (all movies)
echo   • drama (all drama series)
echo.
echo Just have your authentication token ready!
echo.
pause

:MENU
python folder_vod_checker.py --interactive

echo.
echo 🎉 Folder check complete! Check the HTML report for results.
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

