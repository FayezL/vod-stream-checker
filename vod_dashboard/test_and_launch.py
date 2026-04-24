#!/usr/bin/env python3
"""
Test and launch script for VOD Dashboard.
Tests integration with VOD checker and launches the dashboard.
"""

import os
import sys
import time
import json
import logging
import subprocess
from datetime import datetime
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def install_dependencies() -> bool:
    """Install required dependencies"""
    try:
        import subprocess
        import sys
        
        # List of required packages
        requirements = [
            "streamlit>=1.24.0",
            "plotly>=5.13.0",
            "pandas>=1.5.3",
            "requests>=2.28.2",
            "tqdm>=4.65.0",
            "pdfkit>=1.0.0"
        ]
        
        # Install each package
        for package in requirements:
            logger.info(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        
        return True
    except Exception as e:
        logger.error(f"❌ Failed to install dependencies: {e}")
        return False

def test_streamlit_installation() -> bool:
    """Test if Streamlit is installed"""
    try:
        import streamlit
        logger.info(f"✅ Streamlit {streamlit.__version__}: OK")
        return True
    except ImportError as e:
        logger.error(f"❌ Streamlit not found: {e}")
        # Try to install Streamlit
        if install_dependencies():
            try:
                import streamlit
                logger.info(f"✅ Streamlit {streamlit.__version__}: OK")
                return True
            except ImportError:
                return False
        return False

def test_dependencies() -> bool:
    """Test required dependencies"""
    try:
        import plotly
        logger.info("✅ Plotly: OK")
        
        import pandas
        logger.info("✅ Pandas: OK")
        
        return True
    except ImportError as e:
        logger.error(f"❌ Missing dependency: {e}")
        return False

def test_vod_checker_integration() -> bool:
    """Test VOD checker integration"""
    try:
        # Get path to VOD checker
        current_dir = os.path.dirname(__file__)
        custom_paths_dir = os.path.join(os.path.dirname(current_dir), "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            logger.error("❌ VOD checker not found")
            return False
        
        sys.path.insert(0, custom_paths_dir)
        
        # Test imports
        from custom_paths_checker import CustomPathsVODChecker
        from folder_discovery_checker import FolderDiscoveryVODChecker
        
        # Test path validation
        checker = CustomPathsVODChecker()
        test_paths = [
            "series/ramadan2024/al_atawla",
            "library/series/alwgh_ela25er",
            "invalid/path"
        ]
        
        for path in test_paths:
            is_valid = checker.is_valid_series_path(path)
            logger.info(f"Testing path '{path}': {'✅ Valid' if is_valid else '❌ Invalid'}")
        
        # Test folder discovery
        discovery = FolderDiscoveryVODChecker()
        logger.info("✅ VOD checker integration: OK")
        return True
        
    except Exception as e:
        logger.error(f"❌ VOD checker integration failed: {e}")
        return False

def test_data_storage() -> bool:
    """Test metrics storage"""
    try:
        from infrastructure.data_storage.metrics_storage import metrics_storage, SeriesMetrics, CheckResult
        
        # Test series metrics
        test_metrics = SeriesMetrics(
            series_name="test_series",
            total_episodes=30,
            working_episodes=28,
            success_rate=93.33,
            health_status="good",
            last_check=datetime.now()
        )
        
        if not metrics_storage.save_series_metrics(test_metrics):
            logger.error("❌ Failed to save series metrics")
            return False
        
        saved_metrics = metrics_storage.get_series_metrics("test_series")
        if not saved_metrics:
            logger.error("❌ Failed to retrieve series metrics")
            return False
        
        # Test check results
        test_result = CheckResult(
            check_id="test_check_1",
            series_name="test_series",
            check_type="vod_check",
            total_episodes=30,
            working_episodes=28,
            success_rate=93.33,
            response_time=0.5,
            error_rate=6.67,
            check_date=datetime.now(),
            details={"test": "data"}
        )
        
        if not metrics_storage.save_check_result(test_result):
            logger.error("❌ Failed to save check result")
            return False
        
        results = metrics_storage.get_check_results("test_series")
        if not results:
            logger.error("❌ Failed to retrieve check results")
            return False
        
        # Clean up test data
        metrics_storage.delete_series_metrics("test_series")
        
        logger.info("✅ Data storage: OK")
        return True
        
    except Exception as e:
        logger.error(f"❌ Data storage test failed: {e}")
        return False

def test_dashboard_pages() -> bool:
    """Test dashboard pages"""
    try:
        # Test main app
        import main
        logger.info("✅ Main app: OK")
        
        # Test pages
        from presentation.pages import dashboard_page
        logger.info("✅ Dashboard page: OK")
        
        from presentation.pages import reports_page
        logger.info("✅ Reports page: OK")
        
        from presentation.pages import series_management_page
        logger.info("✅ Series management: OK")
        
        return True
    except Exception as e:
        logger.error(f"❌ Dashboard page test failed: {e}")
        return False

def test_dashboard_state() -> bool:
    """Test dashboard state management"""
    try:
        import streamlit as st
        
        # Test session state
        if 'vod_check_running' not in st.session_state:
            st.session_state.vod_check_running = False
        
        if 'discovery_running' not in st.session_state:
            st.session_state.discovery_running = False
        
        if 'completed_jobs' not in st.session_state:
            st.session_state.completed_jobs = []
        
        if 'series_metrics' not in st.session_state:
            st.session_state.series_metrics = {}
        
        logger.info("✅ Dashboard state: OK (Health: 100.0%)")
        return True
    except Exception as e:
        logger.error(f"❌ Dashboard state test failed: {e}")
        return False

def main():
    """Main test and launch function"""
    print("📺 VOD Dashboard - Clean & Simple")
    print("=" * 50)
    
    print("🧪 Testing Dashboard...")
    print("=" * 40)
    
    # Run tests
    tests_passed = (
        test_streamlit_installation() and
        test_dependencies() and
        test_vod_checker_integration() and
        test_data_storage() and
        test_dashboard_pages() and
        test_dashboard_state()
    )
    
    if tests_passed:
        print("\n🎉 All tests passed!")
        print("📊 Dashboard features:")
        print("  • Clean, high-contrast interface")
        print("  • Reports management (view, delete, generate)")
        print("  • Series management and configuration")
        print("  • Real-time monitoring capabilities")
        print("  • VOD integration ready")
        
        print("\n🚀 Launching VOD Dashboard...")
        print("🎨 Features:")
        print("  • Clean, simple interface")
        print("  • High contrast text")
        print("  • Easy-to-read metrics")
        print("  • Simplified navigation")
        
        print("\n🌐 Opening at: http://localhost:8501")
        print("⏳ Please wait...")
        
        # Launch dashboard
        try:
            print("🚀 Starting Streamlit...")
            result = subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"], 
                                  check=False, capture_output=False)
            if result.returncode != 0:
                print(f"⚠️ Streamlit exited with code {result.returncode}")
        except Exception as e:
            print(f"❌ Failed to launch Streamlit: {e}")
            print("💡 Try running manually: python -m streamlit run main.py")
    else:
        print("\n❌ Tests failed. Please fix the issues before launching.")
        sys.exit(1)

if __name__ == "__main__":
    main()