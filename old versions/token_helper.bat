@echo off
echo ==========================================
echo 🔑 FLUSSONIC TOKEN HELPER
echo ==========================================
echo.
echo Choose how you want to manage your authentication token:
echo.
echo 1. 🤖 Auto Token Manager (Try to get token automatically)
echo 2. 💾 Save Token for Session (Set environment variable)  
echo 3. 📝 Save Token to File (Permanent storage)
echo 4. ❓ Help - How to get token manually
echo 5. 🧪 Test Current Token
echo 6. 🗑️  Clear Saved Tokens
echo 7. ❌ Exit
echo.
set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto AUTO_TOKEN
if "%choice%"=="2" goto SESSION_TOKEN  
if "%choice%"=="3" goto SAVE_TOKEN
if "%choice%"=="4" goto HELP
if "%choice%"=="5" goto TEST_TOKEN
if "%choice%"=="6" goto CLEAR_TOKENS
if "%choice%"=="7" goto EXIT

echo Invalid choice, please try again.
pause
goto START

:AUTO_TOKEN
echo.
echo 🤖 Running Auto Token Manager...
if exist token_manager.py (
    python token_manager.py
) else (
    echo ❌ token_manager.py not found!
    echo Please make sure token_manager.py is in the same directory.
)
pause
goto START

:SESSION_TOKEN
echo.
echo 💾 Setting token for this session...
set /p FLUSSONIC_TOKEN="Enter your token: "
if "%FLUSSONIC_TOKEN%"=="" (
    echo ❌ No token provided!
    pause
    goto START
)
echo ✅ Token set: %FLUSSONIC_TOKEN:~0,20%...
echo This token will be used automatically until you close this window.
pause
goto START

:SAVE_TOKEN
echo.
echo 📝 Saving token to file...
set /p TOKEN="Enter your token: "
if "%TOKEN%"=="" (
    echo ❌ No token provided!
    pause
    goto START
)

echo {> saved_token.json
echo   "token": "%TOKEN%",>> saved_token.json
echo   "created_at": "%date% %time%",>> saved_token.json
echo   "expires_at": "24 hours from now">> saved_token.json
echo }>> saved_token.json

echo ✅ Token saved to saved_token.json
echo This token will be used automatically by all checkers.
pause
goto START

:HELP
echo.
echo ❓ How to get your authentication token:
echo ==========================================
echo.
echo 1. 🌐 Open your Flussonic admin panel in Chrome/Firefox
echo    URL: https://your-server.example.com/admin/
echo.
echo 2. 🔐 Log in with your admin credentials
echo    Username: your_username
echo    Password: your_password
echo.
echo 3. 📺 Click on any episode to play it
echo.
echo 4. 🔧 Press F12 to open Developer Tools
echo.
echo 5. 📡 Click the "Network" tab
echo.
echo 6. 🔍 Look for a request that contains "token="
echo    Example: /library/series/.../index.fmp4.m3u8?token=ADM1-1234567890...
echo.
echo 7. 📋 Copy everything after "token=" 
echo    Example: ADM1-1234567890-your_token_hash_here
echo.
echo 8. ✅ That's your token! Use it in any of the checkers.
echo.
echo 💡 Pro Tip: Tokens usually last 24 hours, then you need a new one.
echo.
pause
goto START

:TEST_TOKEN
echo.
echo 🧪 Testing current token...
if defined FLUSSONIC_TOKEN (
    echo Testing environment token: %FLUSSONIC_TOKEN:~0,20%...
    python -c "
import requests
token = '%FLUSSONIC_TOKEN%'
    url = 'https://your-server.example.com/library/series/?token=' + token
try:
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        print('✅ Token is VALID')
    elif response.status_code == 403:
        print('❌ Token is INVALID/EXPIRED')
    else:
        print(f'⚠️  Unexpected response: {response.status_code}')
except Exception as e:
    print(f'❌ Error testing token: {e}')
"
) else (
    echo ❌ No token set in environment variable.
    echo Try option 2 to set a token first.
)
pause
goto START

:CLEAR_TOKENS
echo.
echo 🗑️  Clearing saved tokens...
if exist saved_token.json (
    del saved_token.json
    echo ✅ Deleted saved_token.json
) else (
    echo ℹ️  No saved_token.json found
)

if exist token_config.json (
    echo ℹ️  token_config.json still exists (edit manually if needed)
) else (
    echo ℹ️  No token_config.json found
)

set FLUSSONIC_TOKEN=
echo ✅ Cleared environment token
pause
goto START

:START
cls
echo ==========================================
echo 🔑 FLUSSONIC TOKEN HELPER
echo ==========================================
echo.
echo Choose how you want to manage your authentication token:
echo.
echo 1. 🤖 Auto Token Manager (Try to get token automatically)
echo 2. 💾 Save Token for Session (Set environment variable)  
echo 3. 📝 Save Token to File (Permanent storage)
echo 4. ❓ Help - How to get token manually
echo 5. 🧪 Test Current Token
echo 6. 🗑️  Clear Saved Tokens
echo 7. ❌ Exit
echo.
set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto AUTO_TOKEN
if "%choice%"=="2" goto SESSION_TOKEN  
if "%choice%"=="3" goto SAVE_TOKEN
if "%choice%"=="4" goto HELP
if "%choice%"=="5" goto TEST_TOKEN
if "%choice%"=="6" goto CLEAR_TOKENS
if "%choice%"=="7" goto EXIT

echo Invalid choice, please try again.
pause
goto START

:EXIT
echo.
echo 👋 Goodbye!
timeout 2 > nul

