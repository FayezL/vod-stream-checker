@echo off
echo 📺 VOD Dashboard Launcher
echo ========================

cd /d "%~dp0"

echo 🔍 Testing Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python first.
    pause
    exit /b 1
)

echo ✅ Python found
echo 🔍 Checking Streamlit...

python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Streamlit not found, installing...
    python -m pip install streamlit plotly pandas requests tqdm
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
    echo ✅ Dependencies installed
)

echo 🚀 Starting VOD Dashboard...
echo 🌐 Dashboard will open at: http://localhost:8501
echo ⏹️ Press Ctrl+C to stop the dashboard
echo.

python -m streamlit run main.py
pause




