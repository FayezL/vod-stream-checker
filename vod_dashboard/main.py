"""
VOD Dashboard - Main Streamlit Application

Beautiful, professional dashboard for VOD checking system with clean architecture.
"""

import streamlit as st
from streamlit_option_menu import option_menu
import sys
import os

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shared.constants.colors import UITheme
from presentation.pages import (
    dashboard_page,
    series_management_page,
    reports_management_page,
    analytics_page,
    system_status_page
)


def configure_page() -> None:
    """Configure Streamlit page settings and styling."""
    
    st.set_page_config(
        page_title="VOD Dashboard",
        page_icon="📺",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'Get Help': 'https://github.com/your-repo/vod-dashboard',
            'Report a bug': 'https://github.com/your-repo/vod-dashboard/issues',
            'About': """
            # VOD Dashboard
            
            Professional Video-on-Demand checking dashboard with real-time monitoring,
            analytics, and beautiful reporting.
            
            Built with Streamlit and clean architecture principles.
            """
        }
    )
    
    # Apply custom CSS styling
    st.markdown(UITheme.get_custom_css(), unsafe_allow_html=True)


def render_header() -> None:
    """Render simple, clean header."""
    
    # Simple header - no fancy styling, just clean text
    pass  # Header is now handled in each page


def render_navigation() -> str:
    """Render simple, clean navigation menu."""
    
    with st.sidebar:
        # Simple sidebar header
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h2 style="color: #000000; font-weight: 900;">📺 VOD Dashboard</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Simple navigation buttons
        pages = [
            ("📊 Dashboard", "Dashboard"),
            ("📺 Series Management", "Series Management"), 
            ("📄 Reports", "Reports"),
            ("📈 Analytics", "Analytics"),
            ("🔧 System Status", "System Status")
        ]
        
        # Use session state to track selected page
        if 'selected_page' not in st.session_state:
            st.session_state.selected_page = "Dashboard"
        
        for label, page in pages:
            if st.button(label, key=page, use_container_width=True):
                st.session_state.selected_page = page
        
        selected = st.session_state.selected_page
        
        # Simple status
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; background: white; padding: 1rem; border-radius: 8px; border: 1px solid #808080;">
            <p style="color: #00AA00; font-weight: 900; margin: 0;">🟢 ONLINE</p>
            <p style="color: #000000; font-weight: 600; margin: 0;">v2.0</p>
        </div>
        """, unsafe_allow_html=True)
        
        return selected


def main() -> None:
    """Main application entry point."""
    
    # Configure page settings
    configure_page()
    
    # Render header
    render_header()
    
    # Get selected page from navigation
    selected_page = render_navigation()
    
    # Initialize session state if needed
    if 'dashboard_state' not in st.session_state:
        from core.models.dashboard_state import DashboardState
        st.session_state.dashboard_state = DashboardState()
    
    # Route to selected page
    try:
        if selected_page == "Dashboard":
            dashboard_page.render()
        elif selected_page == "Series Management":
            series_management_page.render()
        elif selected_page == "Reports":
            reports_management_page.render()
        elif selected_page == "Analytics":
            analytics_page.render()
        elif selected_page == "System Status":
            system_status_page.render()
        else:
            st.error(f"Unknown page: {selected_page}")
            
    except Exception as e:
        st.error(f"Error loading page: {str(e)}")
        st.info("Please refresh the page or check the system logs.")
        
        # Show error details in expander for debugging
        with st.expander("Error Details"):
            st.exception(e)


if __name__ == "__main__":
    main()
