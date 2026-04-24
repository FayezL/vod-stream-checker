# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### ❌ "Python not found in PATH"

**Problem:** The batch file can't find Python.

**Solutions:**
1. **Check if Python is installed:**
   ```cmd
   python --version
   ```
   If this doesn't work, try:
   ```cmd
   py --version
   python3 --version
   ```

2. **Add Python to PATH:**
   - Open System Properties → Environment Variables
   - Add Python installation directory to PATH
   - Restart Command Prompt

3. **Use alternative commands:**
   - Instead of double-clicking `.bat` file, open Command Prompt
   - Navigate to the folder: `cd path\to\custom_paths_vod_checker`
   - Run: `py custom_paths_checker.py --interactive`
   - Or: `python3 custom_paths_checker.py --interactive`

### ❌ "ModuleNotFoundError: No module named 'requests'"

**Problem:** Required Python packages are not installed.

**Solution:**
```cmd
cd custom_paths_vod_checker
pip install -r requirements.txt
```

If `pip` doesn't work, try:
```cmd
py -m pip install -r requirements.txt
python3 -m pip install -r requirements.txt
```

### ❌ "Token authentication failed"

**Problem:** Cannot authenticate with the server.

**Solutions:**
1. **Check token_config.json:**
   - Open `token_config.json`
   - Verify `server_url`, `username`, and `password` are correct
   - Make sure there are no extra spaces or quotes

2. **Test token manually:**
   ```cmd
   python token_manager.py
   ```
   This will test if automatic token acquisition works.

3. **Use manual token:**
   - Get token from browser (F12 → Network tab)
   - Add to `token_config.json` in `saved_token` field

### ❌ "Connection error" or "Timeout"

**Problem:** Cannot connect to the server.

**Solutions:**
1. **Check server URL:**
   - Verify server is accessible: Open `https://your-server.example.com` in browser
   - Check if server URL in `token_config.json` is correct

2. **Check network:**
   - Verify internet connection
   - Check firewall settings
   - Try reducing `--workers` count (default is 8)

3. **Test connectivity:**
   ```cmd
   python -c "import requests; r = requests.get('https://your-server.example.com'); print(r.status_code)"
   ```

### ❌ "No valid paths found"

**Problem:** Series paths are not in the correct format.

**Solutions:**
1. **Check path format:**
   - Valid formats:
     - `series/ramadan2024/series_name`
     - `series/ramadan2024/series_name/series_name`
     - `library/series/series_name`
     - `library/series/series_name/series_name`

2. **Check sample_paths.txt:**
   - Open `sample_paths.txt`
   - Verify paths match your server structure
   - One path per line, no empty lines

### ❌ Batch file closes immediately

**Problem:** Batch file runs but closes before you can see errors.

**Solutions:**
1. **Run from Command Prompt:**
   - Open Command Prompt
   - Navigate to folder: `cd path\to\custom_paths_vod_checker`
   - Run: `run_custom_paths.bat`
   - This way you can see any error messages

2. **Add pause at end:**
   - The batch files already have pause commands
   - If it still closes, there might be a syntax error

### ❌ "UnicodeDecodeError" or encoding issues

**Problem:** Windows console encoding issues with special characters.

**Solutions:**
1. **The batch files now include UTF-8 encoding fix:**
   ```batch
   chcp 65001 >nul 2>&1
   ```

2. **If still having issues:**
   - Run Python script directly: `python custom_paths_checker.py --interactive`
   - Use Command Prompt instead of PowerShell

### ❌ Script runs but finds no episodes

**Problem:** Episodes exist but script can't find them.

**Solutions:**
1. **Check episode naming:**
   - Episodes should be named: `series_name1.mp4`, `series_name2.mp4`, etc.
   - Verify naming matches your server

2. **Check max episodes:**
   - Default is 30 episodes per series
   - Use `--max-episodes 50` to check more

3. **Verify path structure:**
   - Make sure series path matches exactly what's on server
   - Check if series is in `library/series/` or `series/` folder

## Quick Diagnostic Commands

Run these to check your setup:

```cmd
REM Check Python version
python --version

REM Check if packages are installed
python -c "import requests, tqdm; print('Packages OK')"

REM Test script execution
python custom_paths_checker.py --help

REM Test token manager
python token_manager.py

REM Run full setup test
python test_setup.py
```

## Getting Help

If you're still having issues:

1. **Run the setup test:**
   ```cmd
   python test_setup.py
   ```
   This will check all components and report what's wrong.

2. **Check log files:**
   - `custom_paths_checker.log` - Logs from custom paths checker
   - `folder_discovery_checker.log` - Logs from folder discovery checker

3. **Common fixes summary:**
   - ✅ Python 3.7+ installed
   - ✅ Packages installed: `pip install -r requirements.txt`
   - ✅ `token_config.json` configured correctly
   - ✅ Server URL accessible
   - ✅ Paths in correct format

## Windows-Specific Notes

- **Windows Store Python:** If using Windows Store Python, use `py` command instead of `python`
- **PowerShell vs CMD:** Batch files work best in Command Prompt (cmd.exe)
- **Admin Rights:** Usually not needed, but some network/firewall issues might require admin rights
- **Antivirus:** Some antivirus software might block Python scripts - add exception if needed


