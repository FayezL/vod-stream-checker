"""
Simple test script to verify dashboard components work correctly.
"""

def test_imports():
    """Test all required imports."""
    print("🧪 Testing VOD Dashboard Components...")
    print("=" * 50)
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        from streamlit_option_menu import option_menu
        print("✅ streamlit-option-menu imported successfully")
    except ImportError as e:
        print(f"❌ streamlit-option-menu import failed: {e}")
        return False
    
    try:
        import plotly.graph_objects as go
        import plotly.express as px
        print("✅ Plotly imported successfully")
    except ImportError as e:
        print(f"❌ Plotly import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        from pydantic import BaseModel
        print("✅ Pydantic imported successfully")
    except ImportError as e:
        print(f"❌ Pydantic import failed: {e}")
        return False
    
    print("\n🎉 All core dependencies are working!")
    return True


def test_dashboard_modules():
    """Test dashboard module imports."""
    print("\n🏗️ Testing Dashboard Modules...")
    print("=" * 50)
    
    try:
        from shared.constants.colors import Colors, UITheme
        print("✅ Colors and UITheme imported successfully")
    except ImportError as e:
        print(f"❌ Colors module import failed: {e}")
        return False
    
    try:
        from core.models.dashboard_state import DashboardState
        print("✅ DashboardState model imported successfully")
    except ImportError as e:
        print(f"❌ DashboardState import failed: {e}")
        return False
    
    try:
        from presentation.components.metric_card import MetricCard
        print("✅ MetricCard component imported successfully")
    except ImportError as e:
        print(f"❌ MetricCard import failed: {e}")
        return False
    
    print("\n🎉 All dashboard modules are working!")
    return True


def test_dashboard_functionality():
    """Test basic dashboard functionality."""
    print("\n⚙️ Testing Dashboard Functionality...")
    print("=" * 50)
    
    try:
        from core.models.dashboard_state import DashboardState
        
        # Test DashboardState creation
        state = DashboardState()
        print(f"✅ DashboardState created with health score: {state.system_health_score}")
        
        # Test state updates
        state.update_daily_stats(successful=100, failed=5)
        print(f"✅ Daily stats updated - Success rate: {state.success_rate_today:.1f}%")
        
    except Exception as e:
        print(f"❌ Dashboard functionality test failed: {e}")
        return False
    
    try:
        from shared.constants.colors import Colors
        print(f"✅ Color scheme loaded - Primary Blue: {Colors.PRIMARY_BLUE}")
        
    except Exception as e:
        print(f"❌ Color scheme test failed: {e}")
        return False
    
    print("\n🎉 Dashboard functionality is working!")
    return True


if __name__ == "__main__":
    print("📺 VOD Dashboard - Component Test")
    print("=" * 60)
    
    success = True
    
    # Run tests
    success &= test_imports()
    success &= test_dashboard_modules()
    success &= test_dashboard_functionality()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 ALL TESTS PASSED! Your VOD Dashboard is ready to launch!")
        print("\nTo start the dashboard, run:")
        print("  python -m streamlit run main.py")
        print("\nOr use the launcher:")
        print("  run_dashboard.bat")
        print("\nDashboard will be available at: http://localhost:8501")
    else:
        print("❌ Some tests failed. Please check the error messages above.")
    
    print("=" * 60)






