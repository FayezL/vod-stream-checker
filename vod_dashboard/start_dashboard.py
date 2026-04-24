"""
Simple dashboard starter with improved colors.
"""

import os
import sys
import subprocess

def main():
    """Start the VOD Dashboard with high-contrast colors."""
    print("🎨 VOD Dashboard - High Contrast Version")
    print("=" * 50)
    print("🚀 Starting your dashboard with improved visibility...")
    print("🌐 Dashboard will be available at: http://localhost:8501")
    print()
    print("✨ New Features:")
    print("   • High contrast colors for better visibility")
    print("   • Brighter text and borders")
    print("   • Enhanced button styling")
    print("   • Improved readability")
    print()
    
    try:
        # Make sure we're in the right directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(script_dir)
        
        # Start streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "main.py", "--server.port", "8501"]
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped by user.")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're in the vod_dashboard folder")
        print("2. Install dependencies: pip install streamlit plotly pandas")

if __name__ == "__main__":
    main()






