#!/usr/bin/env python3
"""
Test script for the enhanced VOD checker
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from enhanced_vod_checker_v2 import discover_series_from_server

def test_series_discovery():
    """Test the series discovery function"""
    print("🧪 Testing series discovery...")
    
    # Test with a sample token (this won't work but tests the function structure)
    server_url = "https://edge66.magictvbox.com"
    test_token = "TEST_TOKEN"
    
    try:
        series_list = discover_series_from_server(server_url, test_token)
        print(f"✅ Function executed successfully")
        print(f"📊 Found {len(series_list)} series (expected 0 with test token)")
        return True
    except Exception as e:
        print(f"❌ Error testing series discovery: {e}")
        return False

if __name__ == "__main__":
    print("🎬 Enhanced VOD Checker v2 - Test Suite")
    print("=" * 50)
    
    success = test_series_discovery()
    
    if success:
        print("\n✅ All tests passed!")
        print("\n🚀 Ready to use! Run one of these:")
        print("   • python enhanced_vod_checker_v2.py --interactive")
        print("   • Double-click quick_start.bat")
        print("   • Double-click run_enhanced_v2.bat")
    else:
        print("\n❌ Tests failed. Check the code for errors.")

