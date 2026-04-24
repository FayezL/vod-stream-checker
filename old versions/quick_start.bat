@echo off
echo ==========================================
echo 🎬 QUICK START - Enhanced VOD Checker
echo ==========================================
echo.
echo This will automatically:
echo ✅ Discover all series from your server
echo ✅ Let you pick which ones to check
echo ✅ Generate beautiful HTML reports
echo ✅ Handle all the technical stuff for you
echo.
echo Just have your authentication token ready!
echo (Get it from browser dev tools when playing any episode)
echo.
pause

:MENU
python enhanced_vod_checker_v2.py --interactive

echo.
echo 🎉 All done! Check the HTML reports for results.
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

