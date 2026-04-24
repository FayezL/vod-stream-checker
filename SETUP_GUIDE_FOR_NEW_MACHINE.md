# 🚀 Setup Guide for Custom Paths VOD Checker on New Machine

This guide will help you set up the Custom Paths VOD Checker scripts on a new machine.

## 📋 What You Need to Copy

Copy the entire `custom_paths_vod_checker` folder to your new machine. This includes:

### ✅ Essential Files (Must Copy):

```
custom_paths_vod_checker/
├── custom_paths_checker.py      # Main custom paths checker
├── folder_discovery_checker.py  # Automatic folder discovery checker
├── token_manager.py              # Automatic token management
├── requirements.txt              # Python dependencies
├── README.md                     # Documentation
├── run_custom_paths.bat          # Windows launcher for custom paths
├── run_folder_discovery.bat      # Windows launcher for folder discovery
└── sample_paths.txt              # Example series paths
```

### ⚙️ Configuration Files (Copy and Modify):

```
├── token_config.json             # Server credentials (EDIT THIS!)
└── saved_token.json              # Token cache (optional, will be recreated)
```

## 🛠️ Step-by-Step Setup

### Step 1: Install Python Requirements

Open Command Prompt/Terminal in the `custom_paths_vod_checker` folder and run:

```bash
pip install -r requirements.txt
```

**Dependencies installed:**

- `requests>=2.25.0` - For HTTP requests
- `tqdm>=4.60.0` - For progress bars
- `python-dateutil>=2.8.0` - For date/time handling

### Step 2: Configure Server Credentials

Edit `token_config.json` with your server details:

```json
{
  "server_url": "https://your-server.example.com",
  "username": "your_username",
  "password": "your_password",
  "saved_token": "",
  "token_created": "",
  "token_expires": "",
  "auto_refresh": true
}
```

**⚠️ IMPORTANT:** Replace `your_username` and `your_password` with your actual credentials!

### Step 3: Test the Setup

#### Option A: Windows Users (Easiest)

Double-click one of these batch files:

- `run_folder_discovery.bat` - For automatic folder discovery (recommended)
- `run_custom_paths.bat` - For manual path entry

#### Option B: Command Line Users

```bash
# Test folder discovery (automatic)
python folder_discovery_checker.py --interactive

# Test custom paths (manual)
python custom_paths_checker.py --interactive
```

## 🎯 Usage Options

### 🔍 Folder Discovery Checker (Recommended)

**Automatically discovers all folders and series from your server:**

```bash
# Interactive mode - guided setup
python folder_discovery_checker.py --interactive

# Check all folders automatically
python folder_discovery_checker.py --all-folders

# Check specific folder
python folder_discovery_checker.py --folder ramadan2022
```

### 📝 Custom Paths Checker

**For checking specific series paths you define:**

```bash
# Interactive mode - enter paths manually
python custom_paths_checker.py --interactive

# Use paths from file
python custom_paths_checker.py --paths-file sample_paths.txt

# Advanced options
python custom_paths_checker.py --paths-file my_paths.txt --workers 10 --max-episodes 25
```

## 📁 Creating Your Own Paths File

Create a text file (e.g., `my_series.txt`) with one path per line:

```
series/ramadan2024/al_atawla/al_atawla
series/ramadan2024/al_hashasheen/al_hashasheen
library/series/alwgh_ela25er/alwgh_ela25er
series/2023/drama_series/drama_series
```

## 🤖 How Automatic Token Management Works

1. **No Manual Token Copying Needed!**

   - Scripts automatically get fresh tokens using your username/password
   - Tokens are cached and auto-refreshed when expired

2. **Token Flow:**

   - Uses credentials from `token_config.json`
   - Makes API call to `/streamer/api/v3/admin_view_token`
   - Caches token in `saved_token.json`
   - Auto-refreshes when token expires

3. **Fallback Options:**
   - If automatic fails, you can manually set `saved_token` in `token_config.json`
   - Or use environment variable: `set FLUSSONIC_TOKEN=your_token`

## 📊 Understanding the Reports

The checker generates HTML reports showing:

- ✅ **Working Episodes** - Episodes that stream correctly
- ❌ **Failed Episodes** - Episodes with errors
- 📈 **Success Rates** - Percentage of working episodes per series
- ⚡ **Performance Metrics** - Response times and statistics
- 🎯 **VLC Compatibility** - Which episodes work in VLC player

## 🛠️ Troubleshooting

### ❌ "Token authentication failed"

1. Check username/password in `token_config.json`
2. Verify server URL is correct and accessible
3. Try manual token method as fallback

### ❌ "No valid paths found"

1. Check path format matches your server structure
2. Ensure series names match folder names exactly
3. Verify paths exist on the server

### ❌ "Connection errors"

1. Check internet connection
2. Verify server URL is accessible
3. Try reducing `--workers` count (default is 8)

### ❌ Python/pip not found

1. Install Python 3.7+ from python.org
2. Make sure Python is added to system PATH
3. Try `python3` instead of `python` on Linux/Mac

## 💡 Tips for Best Results

1. **Use Folder Discovery First** - It automatically finds all available content
2. **Start Small** - Test with a few episodes before running large batches
3. **Monitor Performance** - Adjust `--workers` based on your connection
4. **Regular Checks** - Run periodically to catch new content or issues
5. **Save Configurations** - Keep your paths files for repeated checks

## 🔧 Advanced Configuration

### Custom Settings:

```bash
# More parallel workers (faster, but uses more resources)
python custom_paths_checker.py --workers 15 --timeout 15

# Check more episodes per series
python custom_paths_checker.py --max-episodes 50

# Use specific server
python custom_paths_checker.py --server https://your-server.com
```

### Environment Variables:

```bash
# Override token
set FLUSSONIC_TOKEN=your_manual_token

# Override server
set FLUSSONIC_SERVER=https://your-server.com
```

## 📞 Support

- Check the generated HTML reports for detailed error information
- Look at the log files (`*.log`) for technical details
- Ensure your server credentials are correct and have proper permissions

---

🎉 **You're all set!** The scripts will now work on your new machine with automatic token management and comprehensive VOD checking capabilities.






