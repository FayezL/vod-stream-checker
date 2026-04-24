@echo off
title VOD Dashboard - Quick Start
color 0B
echo.
echo     ╔════════════════════════════════════════╗
echo     ║          📺 VOD DASHBOARD              ║
echo     ║     Professional Monitoring Suite      ║
echo     ╚════════════════════════════════════════╝
echo.
echo 🚀 Quick Start Options:
echo.
echo [1] Launch Dashboard (Recommended)
echo [2] Test Components
echo [3] Install Dependencies
echo [4] View Documentation
echo.
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto launch
if "%choice%"=="2" goto test
if "%choice%"=="3" goto install
if "%choice%"=="4" goto docs
goto invalid

:launch
echo.
echo 🚀 Launching VOD Dashboard...
python launch.py
goto end

:test
echo.
echo 🧪 Testing Dashboard Components...
python test_dashboard.py
pause
goto end

:install
echo.
echo 📦 Installing Dependencies...
python -m pip install -r requirements.txt
echo.
echo ✅ Dependencies installed successfully!
pause
goto end

:docs
echo.
echo 📖 Opening Documentation...
start README.md
goto end

:invalid
echo.
echo ❌ Invalid choice. Please run the script again.
pause
goto end

:end
echo.
echo 👋 Thank you for using VOD Dashboard!
pause






