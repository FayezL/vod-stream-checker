#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup Verification Script
Tests all components to ensure everything is working correctly
"""

import sys
import os

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

def test_python_version():
    """Test Python version"""
    print("🐍 Testing Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.7+")
        return False

def test_imports():
    """Test required imports"""
    print("\n📦 Testing required packages...")
    required = ['requests', 'tqdm', 'python_dateutil']
    all_ok = True
    
    for package in required:
        try:
            if package == 'python_dateutil':
                import dateutil
                print(f"   ✅ {package} - OK")
            else:
                __import__(package)
                print(f"   ✅ {package} - OK")
        except ImportError:
            print(f"   ❌ {package} - MISSING (run: pip install {package})")
            all_ok = False
    
    return all_ok

def test_local_modules():
    """Test local module imports"""
    print("\n📄 Testing local modules...")
    modules = ['token_manager', 'custom_paths_checker', 'folder_discovery_checker']
    all_ok = True
    
    for module in modules:
        try:
            __import__(module)
            print(f"   ✅ {module}.py - OK")
        except ImportError as e:
            print(f"   ❌ {module}.py - ERROR: {e}")
            all_ok = False
        except Exception as e:
            print(f"   ⚠️  {module}.py - WARNING: {e}")
    
    return all_ok

def test_config_files():
    """Test configuration files"""
    print("\n⚙️  Testing configuration files...")
    files = ['token_config.json', 'sample_paths.txt']
    all_ok = True
    
    for file in files:
        if os.path.exists(file):
            print(f"   ✅ {file} - EXISTS")
        else:
            print(f"   ⚠️  {file} - NOT FOUND (optional)")
    
    return True

def test_batch_files():
    """Test batch files"""
    print("\n🔧 Testing batch files...")
    files = ['run_custom_paths.bat', 'run_folder_discovery.bat']
    all_ok = True
    
    for file in files:
        if os.path.exists(file):
            print(f"   ✅ {file} - EXISTS")
        else:
            print(f"   ❌ {file} - MISSING")
            all_ok = False
    
    return all_ok

def test_python_execution():
    """Test if Python scripts can execute"""
    print("\n▶️  Testing script execution...")
    
    # Test custom_paths_checker.py
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, 'custom_paths_checker.py', '--help'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("   ✅ custom_paths_checker.py - EXECUTABLE")
        else:
            print(f"   ❌ custom_paths_checker.py - ERROR: {result.stderr[:100]}")
            return False
    except Exception as e:
        print(f"   ⚠️  custom_paths_checker.py - WARNING: {e}")
    
    # Test folder_discovery_checker.py
    try:
        result = subprocess.run(
            [sys.executable, 'folder_discovery_checker.py', '--help'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("   ✅ folder_discovery_checker.py - EXECUTABLE")
        else:
            print(f"   ❌ folder_discovery_checker.py - ERROR: {result.stderr[:100]}")
            return False
    except Exception as e:
        print(f"   ⚠️  folder_discovery_checker.py - WARNING: {e}")
    
    return True

def main():
    """Run all tests"""
    print("=" * 70)
    print("🔍 SETUP VERIFICATION TEST")
    print("=" * 70)
    
    results = []
    
    results.append(("Python Version", test_python_version()))
    results.append(("Required Packages", test_imports()))
    results.append(("Local Modules", test_local_modules()))
    results.append(("Config Files", test_config_files()))
    results.append(("Batch Files", test_batch_files()))
    results.append(("Script Execution", test_python_execution()))
    
    print("\n" + "=" * 70)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 70)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
        if not passed:
            all_passed = False
    
    print("=" * 70)
    
    if all_passed:
        print("\n🎉 All tests passed! Your setup is ready to use.")
        print("\n💡 Next steps:")
        print("   1. Configure token_config.json with your server credentials")
        print("   2. Run run_custom_paths.bat or run_folder_discovery.bat")
        print("   3. Or use: python custom_paths_checker.py --interactive")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\n💡 Common fixes:")
        print("   • Missing packages: pip install -r requirements.txt")
        print("   • Python not in PATH: Add Python to system PATH")
        print("   • File not found: Make sure you're in the correct directory")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

