"""
Simple launcher for VOD Dashboard.
"""

import subprocess
import sys
import os

def launch_dashboard():
    """Launch the VOD Dashboard."""
    print("📺 VOD Dashboard Launcher")
    print("=" * 40)
    print("🚀 Starting your beautiful VOD monitoring dashboard...")
    print("🌐 Dashboard will be available at: http://localhost:8501")
    print("⏳ Please wait while we launch the application...")
    print()
    
    try:
        # Change to the dashboard directory
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        # Launch streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "main.py", "--server.port", "8501"]
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped by user.")
    except Exception as e:
        print(f"❌ Error launching dashboard: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure all dependencies are installed: pip install -r requirements.txt")
        print("2. Try running manually: python -m streamlit run main.py")

if __name__ == "__main__":
    launch_dashboard()






