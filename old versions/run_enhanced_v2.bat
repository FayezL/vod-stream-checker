@echo off
echo ========================================
echo Enhanced VOD Checker v2 - Interactive Mode
echo ========================================
echo.
echo This enhanced version will:
echo - Auto-discover all series from your server
echo - Let you easily select which series to check
echo - Generate beautiful HTML reports
echo - Use parallel processing for faster checking
echo - Handle tokens and episode patterns automatically
echo.
echo Starting interactive setup...
echo.

:MENU
python enhanced_vod_checker_v2.py --interactive

echo.
echo 🎉 Check complete! Check the HTML reports for results.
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
