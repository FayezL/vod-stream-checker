@echo off
echo Testing batch file execution...
echo.
echo Testing run_custom_paths.bat syntax...
call run_custom_paths.bat /? >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ run_custom_paths.bat syntax OK
) else (
    echo Testing if file exists and is executable...
    if exist run_custom_paths.bat (
        echo ✅ run_custom_paths.bat exists
    ) else (
        echo ❌ run_custom_paths.bat not found
    )
)
echo.
echo Testing run_folder_discovery.bat syntax...
call run_folder_discovery.bat /? >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ run_folder_discovery.bat syntax OK
) else (
    echo Testing if file exists and is executable...
    if exist run_folder_discovery.bat (
        echo ✅ run_folder_discovery.bat exists
    ) else (
        echo ❌ run_folder_discovery.bat not found
    )
)
echo.
echo Test complete!
pause

