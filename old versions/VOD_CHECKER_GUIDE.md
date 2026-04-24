# 🎬 VOD Checker Suite - Complete Guide

## 📋 Overview

You now have **three powerful VOD checkers** for different use cases:

### 1. **Enhanced VOD Checker v2** (`enhanced_vod_checker_v2.py`)

- ✅ Check **specific series** you select
- ✅ Auto-discover all available series
- ✅ Check multiple series at once
- ✅ Perfect for **selective checking**

### 2. **Folder VOD Checker** (`folder_vod_checker.py`)

- ✅ Check **entire folders/categories**
- ✅ Perfect for bulk checking (e.g., all Ramadan 2024 series)
- ✅ Comprehensive folder reports
- ✅ Ideal for **complete category analysis**

### 3. **Custom Paths Checker** (`custom_paths_checker.py`) - **NEW!**

- ✅ Check **specific series by exact paths**
- ✅ Support multiple path formats
- ✅ Perfect for **mixed series from different folders**
- ✅ Ideal when you **know exact paths**

---

## 🚀 Quick Start Options

### **Option 1: Check Specific Series (Enhanced v2)**

```bash
# Double-click this file:
quick_start.bat
# OR
run_enhanced_v2.bat
# OR
python enhanced_vod_checker_v2.py --interactive
```

### **Option 2: Check Entire Folder**

```bash
# Double-click this file:
run_folder_checker.bat
# OR
python folder_vod_checker.py --interactive
```

### **Option 3: Check Custom Paths (NEW!)**

```bash
# Double-click this file:
run_custom_paths.bat
# OR
python custom_paths_checker.py --interactive
```

---

## 🎯 When to Use Which?

### Use **Enhanced VOD Checker v2** when:

- 🎯 You want to check **specific series**
- 🔍 You want to **browse and select** from available series
- 📊 You need **individual series reports**
- ⚡ You want to check **a few selected series quickly**

### Use **Folder VOD Checker** when:

- 📁 You want to check **entire categories** (e.g., all ramadan2024)
- 🔄 You need **complete folder analysis**
- 📊 You want **comprehensive folder reports**
- 🎯 You're doing **quality assurance** on entire categories

### Use **Custom Paths Checker** when:

- 🎯 You know **exact series paths** you want to check
- 📁 You need to check **series from different folders**
- 🔀 You want **mixed series** (ramadan2024 + 2023 + movies)
- 📝 You have a **specific list** of series to verify

---

## 📊 Example Use Cases

### **Scenario 1: Check specific series**

_"I want to check just al_hashasheen and al_atawla"_

```bash
python enhanced_vod_checker_v2.py --interactive
# Select: 1,2 (for specific series)
```

### **Scenario 2: Check entire Ramadan 2024 collection**

_"I want to check ALL series in ramadan2024 folder"_

```bash
python folder_vod_checker.py --interactive
# Select: ramadan2024 folder
```

### **Scenario 3: Check specific custom paths**

_"I want to check al_atawla, alwgh_ela25er, and a 2023 series"_

```bash
python custom_paths_checker.py --interactive
# Enter paths:
# series/ramadan2024/al_atawla/al_atawla
# library/series/alwgh_ela25er/alwgh_ela25er
# series/2023/drama_series/drama_series
```

### **Scenario 4: Quality check all 2023 content**

_"I need to verify all 2023 series are working"_

```bash
python folder_vod_checker.py --interactive
# Select: 2023 folder
```

---

## 🎮 Interactive Setup Process

Both scripts have **guided setup** that walks you through:

### **Step 1: Token** 🔑

- Get from browser dev tools (F12 → Network tab)
- Copy the token from any episode request

### **Step 2: Server** 🌐

- Defaults to: `https://your-server.example.com`
- Just press Enter to use default

### **Step 3: Selection** 📁

**Enhanced v2:** Choose specific series

- Shows numbered list of available series
- Pick: `1,3,5` for specific ones or `all`

**Folder Checker:** Choose entire folder

- Shows available folders (ramadan2024, 2023, etc.)
- Pick one folder to check completely

### **Step 4: Settings** ⚙️

- Episodes per series (default: 30)
- Parallel workers (default: 5-8)
- Timeout and retries

---

## 📄 Report Types

### **Enhanced v2 Reports:**

- ✅ Individual HTML report per series
- ✅ Console summary with statistics
- ✅ Perfect for series-specific analysis

### **Folder Reports:**

- ✅ Comprehensive folder HTML report
- ✅ All series in one report with expandable sections
- ✅ Overall folder statistics
- ✅ Perfect for category-wide analysis

---

## 🎯 HTML Report Features

Both generate **beautiful HTML reports** with:

- 📊 **Visual statistics** and progress bars
- 📋 **Detailed episode tables** with status
- ⚡ **Performance metrics** (response times)
- 🎨 **Professional styling** and responsive design
- 📱 **Mobile-friendly** layout

---

## 🛠️ Advanced Usage

### **Command Line (Enhanced v2):**

```bash
python enhanced_vod_checker_v2.py --token YOUR_TOKEN --series-path "series/ramadan2024/al_hashasheen" --html-report
```

### **Command Line (Folder Checker):**

```bash
python folder_vod_checker.py --token YOUR_TOKEN --folder ramadan2024 --max-episodes 30 --workers 8
```

---

## 📦 Installation

### **Quick Setup:**

```bash
pip install requests tqdm
```

### **Full Setup:**

```bash
pip install -r enhanced_requirements.txt
# OR for folder checker
pip install -r folder_checker_requirements.txt
```

---

## 🎉 Summary

### **For Individual Series:** Use Enhanced VOD Checker v2

- Perfect for targeted checking
- Great for testing specific series
- Individual detailed reports

### **For Bulk Checking:** Use Folder VOD Checker

- Perfect for category-wide analysis
- Great for quality assurance
- Comprehensive folder reports

### **Both Feature:**

- ✅ Interactive setup (no command line complexity)
- ✅ Auto-discovery of available content
- ✅ Parallel processing for speed
- ✅ Beautiful HTML reports
- ✅ Professional error handling
- ✅ Real-time progress tracking

**Choose the right tool for your needs and enjoy easy VOD checking!** 🚀
