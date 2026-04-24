# Simple Flussonic VOD Checker - Quick Setup Guide

## 🚀 This is the SIMPLEST version - just 3 steps!

### Step 1: Get a Fresh Token from Your Browser

1. **Open your Flussonic admin panel** in Chrome/Firefox
2. **Log in** with your admin credentials
3. **Click on any episode** to play it
4. **Press F12** to open Developer Tools
5. **Click the "Network" tab**
6. **Look for a request** that looks like this:
   ```
   /library/series/ramadan2024/al_hashasheen/al_hashasheen1.mp4/tracks-a1/index.fmp4.m3u8?token=your_token_here
   ```
7. **Copy the token part** (everything after `token=`)

### Step 2: Update the Script

Open `simple_vod_checker.py` and change these lines at the top:

```python
# Series to check - CHANGE THIS FOR DIFFERENT SERIES
SERIES_PATH = "series/ramadan2024/al_hashasheen"

# Token from your browser - PASTE YOUR TOKEN HERE
TOKEN = "PASTE_YOUR_TOKEN_HERE"
```

### Step 3: Run the Checker

**Option A: Double-click** `run_simple_checker.bat`

**Option B: Command line:**

```bash
python simple_vod_checker.py
```

## 📝 How to Check Different Series

Just change the `SERIES_PATH` in the script:

```python
# For different series, change this line:
SERIES_PATH = "series/ramadan2024/other_series_name"
```

## 🔧 Customization

### Change Number of Episodes

```python
MAX_EPISODES = 50  # Check episodes 1-50
```

### Change Episode Naming Pattern

If your episodes have different names, modify the `check_episode` function:

```python
# Instead of: al_hashasheen{episode_number}.mp4
# Use: your_series_name{episode_number}.mp4
episode_name = f"{SERIES_PATH}/your_series_name{episode_number}.mp4"
```

## 📊 Output

The script will show:

- Real-time progress: `Checking Episode 1... ✅ Works`
- Summary statistics
- Save results to a text file

## 🆘 Troubleshooting

### "HTTP 403" Error

- Your token expired - get a fresh one from the browser
- Make sure you copied the entire token

### "HTTP 404" Error

- Episode doesn't exist - check the episode number
- Wrong series path - verify the path in admin panel

### "Connection Error"

- Check your internet connection
- Verify the server URL is correct

## 💡 Pro Tips

1. **Tokens expire** - get a fresh one every few hours
2. **Test with 1 episode first** - set `MAX_EPISODES = 1` to test
3. **Check the admin panel** - make sure the series path is correct
4. **Save working tokens** - keep a backup of working tokens

## 🎯 This is the BEST approach because:

✅ **Simple** - Only 100 lines of code
✅ **Easy to modify** - All settings at the top
✅ **Fast** - No complex authentication
✅ **Reliable** - Uses real browser tokens
✅ **Easy to understand** - Clear, commented code
✅ **Easy to build on** - Simple structure for adding features

## 📁 Files Created

- `simple_vod_checker.py` - Main script (SIMPLE VERSION)
- `run_simple_checker.bat` - Windows batch file
- `SIMPLE_SETUP.md` - This guide

## 🔄 Next Steps

Once this works, you can easily add:

- CSV export
- Email notifications
- Multiple series checking
- Automatic token refresh
- Web interface

But start with this simple version first!

