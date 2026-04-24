#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Diagnostic Script for VOD Checker
Tests all components and provides actionable recommendations
"""

import sys
import os
import json
import requests
import ssl
from datetime import datetime
from typing import Dict, List, Tuple

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

def print_header(text: str):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f" {text}")
    print("=" * 70)

def print_section(text: str):
    """Print a formatted section"""
    print(f"\n--- {text} ---")

def test_python_version() -> Tuple[bool, str]:
    """Test Python version"""
    print_section("Python Version Check")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.7+")
        return False, f"Python {version.major}.{version.minor}.{version.micro}"

def test_imports() -> Tuple[bool, List[str]]:
    """Test required imports"""
    print_section("Required Packages Check")
    required = {
        'requests': 'requests',
        'tqdm': 'tqdm',
        'dateutil': 'python-dateutil'
    }
    missing = []
    all_ok = True
    
    for package_name, import_name in required.items():
        try:
            if import_name == 'python-dateutil':
                import dateutil
            else:
                __import__(import_name)
            print(f"✅ {package_name} - OK")
        except ImportError:
            print(f"❌ {package_name} - MISSING")
            missing.append(package_name)
            all_ok = False
    
    return all_ok, missing

def test_local_modules() -> Tuple[bool, List[str]]:
    """Test local module imports"""
    print_section("Local Modules Check")
    modules = ['token_manager', 'custom_paths_checker', 'folder_discovery_checker']
    failed = []
    all_ok = True
    
    for module in modules:
        try:
            __import__(module)
            print(f"✅ {module}.py - OK")
        except ImportError as e:
            print(f"❌ {module}.py - ERROR: {e}")
            failed.append(module)
            all_ok = False
        except Exception as e:
            print(f"⚠️  {module}.py - WARNING: {e}")
    
    return all_ok, failed

def test_config_files() -> Tuple[bool, Dict]:
    """Test configuration files"""
    print_section("Configuration Files Check")
    config_status = {
        'token_config.json': False,
        'saved_token.json': False,
        'sample_paths.txt': False
    }
    all_ok = True
    
    # Check token_config.json
    if os.path.exists('token_config.json'):
        try:
            with open('token_config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            config_status['token_config.json'] = True
            
            # Validate required fields
            server_url = config.get('server_url')
            username = config.get('username')
            password = config.get('password')
            
            print("✅ token_config.json - EXISTS")
            if server_url:
                print(f"   Server URL: {server_url}")
            else:
                print("   ⚠️  Missing: server_url")
            
            if username:
                print(f"   Username: {username}")
            else:
                print("   ⚠️  Missing: username")
                all_ok = False
            
            if password:
                print(f"   Password: {'*' * len(password)}")
            else:
                print("   ⚠️  Missing: password")
                all_ok = False
        except json.JSONDecodeError as e:
            print(f"❌ token_config.json - CORRUPTED: {e}")
            all_ok = False
        except Exception as e:
            print(f"⚠️  token_config.json - ERROR: {e}")
            all_ok = False
    else:
        print("❌ token_config.json - NOT FOUND")
        all_ok = False
    
    # Check saved_token.json
    if os.path.exists('saved_token.json'):
        try:
            with open('saved_token.json', 'r', encoding='utf-8') as f:
                token_data = json.load(f)
            config_status['saved_token.json'] = True
            
            token = token_data.get('token')
            expires_at = token_data.get('expires_at')
            
            print("✅ saved_token.json - EXISTS")
            if token:
                print(f"   Token: {token[:20]}...")
                if token.startswith('ADM1-'):
                    print("   ✅ Token format valid")
                else:
                    print("   ⚠️  Token format invalid")
            else:
                print("   ⚠️  No token found")
            
            if expires_at:
                try:
                    from datetime import datetime
                    exp_dt = datetime.fromisoformat(expires_at)
                    now = datetime.now()
                    if exp_dt > now:
                        print(f"   ✅ Token expires: {expires_at}")
                    else:
                        print(f"   ⚠️  Token expired: {expires_at}")
                except:
                    print(f"   ⚠️  Could not parse expiry: {expires_at}")
        except json.JSONDecodeError as e:
            print(f"⚠️  saved_token.json - CORRUPTED: {e}")
        except Exception as e:
            print(f"⚠️  saved_token.json - ERROR: {e}")
    else:
        print("ℹ️  saved_token.json - NOT FOUND (will be created automatically)")
    
    # Check sample_paths.txt
    if os.path.exists('sample_paths.txt'):
        config_status['sample_paths.txt'] = True
        print("✅ sample_paths.txt - EXISTS")
    else:
        print("ℹ️  sample_paths.txt - NOT FOUND (optional)")
    
    return all_ok, config_status

def test_network_connectivity(server_url: str = None) -> Tuple[bool, str]:
    """Test network connectivity"""
    print_section("Network Connectivity Check")
    
    if not server_url:
        # Try to get from config
        if os.path.exists('token_config.json'):
            try:
                with open('token_config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                server_url = config.get('server_url', 'https://your-server.example.com')
            except:
                server_url = 'https://your-server.example.com'
        else:
            server_url = 'https://your-server.example.com'
    
    print(f"Testing connectivity to: {server_url}")
    
    try:
        response = requests.get(server_url, timeout=10, verify=True)
        print(f"✅ Server reachable - HTTP {response.status_code}")
        return True, f"HTTP {response.status_code}"
    except requests.exceptions.SSLError as e:
        print(f"❌ SSL Certificate error: {e}")
        print("   Tip: Server may use self-signed certificate")
        return False, f"SSL Error: {e}"
    except requests.exceptions.Timeout:
        print(f"❌ Connection timeout")
        return False, "Timeout"
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {e}")
        print("   Tip: Check internet connection and server URL")
        return False, f"Connection Error: {e}"
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False, str(e)

def test_token_acquisition() -> Tuple[bool, str]:
    """Test token acquisition"""
    print_section("Token Acquisition Test")
    
    try:
        from token_manager import FlussonicTokenManager
    except ImportError:
        print("❌ Cannot import token_manager")
        return False, "Import error"
    
    # Load config
    if not os.path.exists('token_config.json'):
        print("❌ token_config.json not found")
        return False, "Config file missing"
    
    try:
        with open('token_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Error reading config: {e}")
        return False, str(e)
    
    server_url = config.get('server_url', 'https://your-server.example.com')
    username = config.get('username')
    password = config.get('password')
    
    if not username or not password:
        print("❌ Username or password missing in config")
        return False, "Credentials missing"
    
    print(f"Server: {server_url}")
    print(f"Username: {username}")
    print("Attempting token acquisition...")
    
    try:
        token_manager = FlussonicTokenManager(server_url, username, password)
        token = token_manager.get_valid_token()
        
        if token:
            print(f"✅ Token acquired successfully: {token[:30]}...")
            
            # Test the token
            print("Testing token...")
            if token_manager.test_token(token):
                print("✅ Token test successful")
                return True, "Token acquired and tested"
            else:
                print("⚠️  Token acquired but test failed")
                return False, "Token test failed"
        else:
            print("❌ Token acquisition failed")
            return False, "Token acquisition failed"
    except Exception as e:
        import traceback
        print(f"❌ Error during token acquisition: {e}")
        print(f"Traceback:\n{traceback.format_exc()}")
        return False, str(e)

def test_ssl_certificates() -> Tuple[bool, str]:
    """Test SSL certificate handling"""
    print_section("SSL Certificate Check")
    
    try:
        import ssl
        import socket
        
        # Get server URL from config
        server_url = 'https://your-server.example.com'
        if os.path.exists('token_config.json'):
            try:
                with open('token_config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                server_url = config.get('server_url', server_url)
            except:
                pass
        
        # Extract hostname
        from urllib.parse import urlparse
        parsed = urlparse(server_url)
        hostname = parsed.hostname
        port = parsed.port or 443
        
        print(f"Testing SSL certificate for: {hostname}:{port}")
        
        context = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                print("✅ SSL certificate validated successfully")
                print(f"   Subject: {cert.get('subject', 'Unknown')}")
                return True, "SSL OK"
    except ssl.SSLError as e:
        print(f"❌ SSL Certificate error: {e}")
        return False, f"SSL Error: {e}"
    except Exception as e:
        print(f"⚠️  SSL check failed: {e}")
        return False, str(e)

def test_windows_specific() -> Tuple[bool, List[str]]:
    """Test Windows-specific issues"""
    print_section("Windows-Specific Checks")
    issues = []
    
    if sys.platform != 'win32':
        print("ℹ️  Not running on Windows, skipping Windows-specific checks")
        return True, []
    
    # Check encoding
    try:
        import locale
        encoding = locale.getpreferredencoding()
        print(f"✅ System encoding: {encoding}")
        if encoding.lower() not in ['utf-8', 'utf8', 'cp65001']:
            print(f"⚠️  Encoding may cause issues: {encoding}")
            issues.append(f"Encoding: {encoding}")
    except:
        pass
    
    # Check Python executable
    python_exe = sys.executable
    print(f"✅ Python executable: {python_exe}")
    
    # Check if Python is in PATH
    import shutil
    if shutil.which('python'):
        print("✅ 'python' command available")
    else:
        print("⚠️  'python' command not in PATH")
        issues.append("Python not in PATH")
    
    return len(issues) == 0, issues

def main():
    """Run all diagnostic tests"""
    print_header("VOD Checker Diagnostic Tool")
    print(f"Running diagnostics at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    recommendations = []
    
    # Test Python version
    py_ok, py_info = test_python_version()
    results['python_version'] = py_ok
    if not py_ok:
        recommendations.append("Upgrade to Python 3.7 or higher")
    
    # Test imports
    imports_ok, missing = test_imports()
    results['imports'] = imports_ok
    if not imports_ok:
        recommendations.append(f"Install missing packages: pip install {' '.join(missing)}")
    
    # Test local modules
    modules_ok, failed = test_local_modules()
    results['local_modules'] = modules_ok
    if not modules_ok:
        recommendations.append(f"Fix import errors in: {', '.join(failed)}")
    
    # Test config files
    config_ok, config_status = test_config_files()
    results['config_files'] = config_ok
    if not config_ok:
        recommendations.append("Fix token_config.json - ensure username and password are set")
    
    # Test network connectivity
    network_ok, network_info = test_network_connectivity()
    results['network'] = network_ok
    if not network_ok:
        recommendations.append(f"Fix network connectivity: {network_info}")
    
    # Test SSL certificates
    ssl_ok, ssl_info = test_ssl_certificates()
    results['ssl'] = ssl_ok
    if not ssl_ok:
        recommendations.append(f"Fix SSL certificate issues: {ssl_info}")
    
    # Test Windows-specific
    windows_ok, windows_issues = test_windows_specific()
    results['windows'] = windows_ok
    if not windows_ok:
        recommendations.append(f"Fix Windows-specific issues: {', '.join(windows_issues)}")
    
    # Test token acquisition (only if config is OK)
    if config_ok:
        token_ok, token_info = test_token_acquisition()
        results['token_acquisition'] = token_ok
        if not token_ok:
            recommendations.append(f"Fix token acquisition: {token_info}")
    else:
        print_section("Token Acquisition Test")
        print("⏭️  Skipped - config file issues need to be fixed first")
        results['token_acquisition'] = None
    
    # Print summary
    print_header("Diagnostic Summary")
    
    all_passed = all(v for v in results.values() if v is not None)
    
    for test_name, passed in results.items():
        if passed is None:
            status = "⏭️  SKIPPED"
        elif passed:
            status = "✅ PASS"
        else:
            status = "❌ FAIL"
        print(f"{status} - {test_name.replace('_', ' ').title()}")
    
    print_header("Recommendations")
    
    if all_passed:
        print("🎉 All tests passed! Your setup is ready to use.")
        print("\nNext steps:")
        print("  1. Run: python custom_paths_checker.py --interactive")
        print("  2. Or run: python folder_discovery_checker.py --interactive")
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nRecommended fixes:")
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

