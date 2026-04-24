# 🎯 Custom Paths VOD Checker Suite

**Complete automated VOD checking suite with folder discovery and automatic token management.**

## ✨ Features

### 🎯 **Two Powerful Checkers:**

#### **1. Custom Paths Checker** (`custom_paths_checker.py`)

- 📝 **Manual Path Entry** - Specify exact series paths
- 🔧 **Custom Series Lists** - Check mixed series from different folders

#### **2. Folder Discovery Checker** (`folder_discovery_checker.py`) ⭐ **NEW!**

- 🔍 **Automatic Folder Discovery** - Finds all folders and series automatically
- 📂 **Live Server Scanning** - Discovers ramadan2022, ramadan2023, etc.
- 🎯 **Smart Selection** - Browse and select entire folders or individual series
- 🆕 **Auto-Detection of New Content** - Finds new folders/series automatically

### 🚀 **Shared Features:**

- 🤖 **Automatic Token Management** - No more manual token copying!
- ⚡ **Parallel Processing** - Fast concurrent episode checking
- 📊 **Beautiful HTML Reports** - Interactive reports with statistics
- 🔄 **Auto Token Refresh** - Tokens refreshed automatically when expired

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Credentials

Edit `token_config.json` with your server details:

```json
{
  "server_url": "https://your-server.example.com",
  "username": "your_username",
  "password": "your_password"
}
```

### 3. Run the Checkers

#### **🔍 Folder Discovery Checker (Recommended for most users)**

```bash
# Windows - Easy GUI with folder discovery
run_folder_discovery.bat

# Command Line - Interactive folder discovery
python folder_discovery_checker.py --interactive

# Command Line - Check all folders automatically
python folder_discovery_checker.py --all-folders

# Command Line - Check specific folder
python folder_discovery_checker.py --folder ramadan2022
```

#### **📝 Custom Paths Checker (For specific path lists)**

```bash
# Windows - Easy GUI
run_custom_paths.bat

# Command Line - Interactive mode
python custom_paths_checker.py --interactive

# Command Line - Use paths file
python custom_paths_checker.py --paths-file sample_paths.txt
```

## 📁 File Structure

```
custom_paths_vod_checker/
├── folder_discovery_checker.py  # NEW! Automatic folder discovery checker
├── custom_paths_checker.py      # Manual paths checker
├── token_manager.py              # Automatic token management
├── token_config.json             # Server credentials
├── sample_paths.txt              # Example series paths
├── requirements.txt              # Python dependencies
├── run_folder_discovery.bat      # NEW! Windows launcher for folder discovery
├── run_custom_paths.bat          # Windows launcher for custom paths
└── README.md                     # This file
```

## 📝 Series Path Formats

The checker supports various path formats:

```
series/ramadan2024/al_atawla/al_atawla
library/series/alwgh_ela25er/alwgh_ela25er
series/2023/drama_series/drama_series
```

## 🔧 How Automatic Discovery & Tokens Work

### **🔍 Folder Discovery:**

1. **Live API scanning** of `/streamer/api/v3/vods/library/storages/0/files?folder=series`
2. **Automatic categorization** of folders vs individual series
3. **Smart folder detection** (ramadan2022, ramadan2023, etc.)
4. **Real-time content discovery** - finds new content immediately
5. **No configuration needed** - discovers everything automatically!

### **🤖 Token Management:**

1. **Credentials** are stored in `token_config.json`
2. **API calls** are made to `/streamer/api/v3/admin_view_token`
3. **Tokens are cached** in `saved_token.json` with expiry
4. **Auto-refresh** happens when tokens expire
5. **No manual intervention** needed!

## 📊 Reports

The checker generates beautiful HTML reports showing:

- ✅ Working episodes per series
- ❌ Failed episodes with error details
- 📈 Success rates and statistics
- ⚡ Response time metrics

## 🔄 Usage Examples

### Interactive Mode

```bash
python custom_paths_checker.py --interactive
```

### Batch Mode with File

```bash
python custom_paths_checker.py --paths-file my_series.txt --max-episodes 20
```

### Custom Settings

```bash
python custom_paths_checker.py --paths-file paths.txt --workers 10 --timeout 15
```

## 🛠️ Troubleshooting

### Token Issues

- Check `token_config.json` has correct username/password
- Verify server URL is accessible
- Look at logs for API errors

### Path Issues

- Ensure paths match your server structure
- Check series names match folder names
- Verify episode numbering format

## 📞 Support

This checker uses the same validation logic as the working `simple_vod_checker.py`, ensuring reliable results for your VOD content.
