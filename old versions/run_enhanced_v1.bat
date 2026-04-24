@echo off
echo ========================================
echo Enhanced VOD Checker v1 - Configuration Based
echo ========================================

REM Check if config exists
if not exist "vod_checker_config.json" (
    echo Creating default configuration...
    python enhanced_vod_checker_v1.py --create-config
    echo.
    echo Please edit vod_checker_config.json with your settings
    echo Then run this batch file again
    pause
    exit /b
)

echo Starting enhanced VOD checker...
python enhanced_vod_checker_v1.py --series al_hashasheen --verbose

echo.
echo Check complete! Press any key to exit...
pause

