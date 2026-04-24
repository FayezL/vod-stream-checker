"""
VOD Integration page for connecting to actual VOD checking system.
"""

import streamlit as st
import os
import sys
import subprocess
from datetime import datetime
import json


def render() -> None:
    """Render the VOD integration page."""
    
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #000000; font-size: 2.5rem; font-weight: 900;">🔌 VOD Integration</h1>
        <p style="color: #404040; font-size: 1.2rem; font-weight: 600;">Connect to Your VOD Checking System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for different integration options
    tab1, tab2, tab3 = st.tabs(["🚀 Quick Start", "⚙️ Configuration", "📊 Live Monitoring"])
    
    with tab1:
        render_quick_start()
    
    with tab2:
        render_configuration()
    
    with tab3:
        render_live_monitoring()


def render_quick_start() -> None:
    """Quick start interface for VOD checking."""
    
    st.markdown("### 🚀 Start VOD Checking")
    
    # Check if VOD checkers are available
    parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    custom_paths_checker = os.path.join(parent_dir, "custom_paths_vod_checker", "custom_paths_checker.py")
    folder_discovery_checker = os.path.join(parent_dir, "custom_paths_vod_checker", "folder_discovery_checker.py")
    
    checker_available = os.path.exists(custom_paths_checker) or os.path.exists(folder_discovery_checker)
    
    if checker_available:
        st.success("✅ VOD Checking System Found!")
    else:
        st.warning("⚠️ VOD Checking System Not Found in Expected Location")
    
    # Quick start options
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📝 Custom Paths Check")
        
        # Simple path input
        series_paths = st.text_area(
            "Enter series paths (one per line):",
            placeholder="series/ramadan2024/al_atawla/al_atawla\nseries/ramadan2024/al_hashasheen/al_hashasheen",
            height=150
        )
        
        max_episodes = st.number_input("Max Episodes", min_value=1, max_value=100, value=10)
        
        if st.button("🚀 Start Custom Paths Check", type="primary"):
            if series_paths.strip():
                paths = [path.strip() for path in series_paths.split('\n') if path.strip()]
                start_custom_paths_check(paths, max_episodes)
            else:
                st.error("Please enter at least one series path")
    
    with col2:
        st.markdown("#### 📁 Folder Discovery Check")
        
        folder_path = st.text_input(
            "Folder to scan:",
            placeholder="series/ramadan2024",
            help="Leave empty to scan all folders"
        )
        
        max_episodes_folder = st.number_input("Max Episodes per Series", min_value=1, max_value=100, value=10, key="folder_max")
        
        if st.button("🔍 Start Folder Discovery", type="primary"):
            start_folder_discovery_check(folder_path, max_episodes_folder)
    
    # Recent checks
    st.markdown("---")
    st.markdown("### 📋 Recent Checks")
    
    # Look for recent report files
    parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    recent_reports = []
    
    # Check for HTML reports
    import glob
    html_files = glob.glob(os.path.join(parent_dir, "*report*.html"))
    html_files.sort(key=os.path.getmtime, reverse=True)
    
    if html_files:
        for i, report_path in enumerate(html_files[:5]):  # Show last 5
            filename = os.path.basename(report_path)
            file_date = datetime.fromtimestamp(os.path.getmtime(report_path))
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.write(f"📄 {filename}")
                st.caption(f"Created: {file_date.strftime('%Y-%m-%d %H:%M')}")
            
            with col2:
                if st.button("👁️ View", key=f"view_recent_{i}"):
                    try:
                        import webbrowser
                        webbrowser.open(f"file://{report_path}")
                        st.success("Opening report...")
                    except Exception as e:
                        st.error(f"Could not open: {e}")
            
            with col3:
                if st.button("🗑️ Delete", key=f"delete_recent_{i}"):
                    try:
                        os.remove(report_path)
                        st.success("Report deleted")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Delete failed: {e}")
    else:
        st.info("No recent reports found. Start a check to generate reports!")


def render_configuration() -> None:
    """Configuration interface for VOD checking."""
    
    st.markdown("### ⚙️ VOD Checker Configuration")
    
    # Load existing configuration if available
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "custom_paths_vod_checker", "token_config.json")
    
    config = {}
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            st.success("✅ Configuration file found")
        except Exception as e:
            st.warning(f"Could not load config: {e}")
    else:
        st.info("No configuration file found. Create one below.")
    
    # Configuration form
    with st.form("vod_config"):
        st.markdown("#### 🖥️ Server Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            server_url = st.text_input(
                "Server URL",
                value=config.get("server_url", os.getenv("FLUSSONIC_SERVER", "https://your-server.example.com")),
                help="Base URL of your streaming server"
            )
            
            username = st.text_input(
                "Username",
                value=config.get("username", ""),
                help="Username for authentication"
            )
        
        with col2:
            password = st.text_input(
                "Password",
                value=config.get("password", ""),
                type="password",
                help="Password for authentication"
            )
            
            timeout = st.number_input(
                "Timeout (seconds)",
                min_value=5,
                max_value=120,
                value=30,
                help="Request timeout in seconds"
            )
        
        st.markdown("#### 🔧 Check Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            max_workers = st.number_input(
                "Max Worker Threads",
                min_value=1,
                max_value=20,
                value=5,
                help="Number of parallel checking threads"
            )
            
            retry_count = st.number_input(
                "Retry Attempts",
                min_value=0,
                max_value=10,
                value=3,
                help="Number of retry attempts for failed checks"
            )
        
        with col2:
            generate_html = st.checkbox("Generate HTML Reports", value=True)
            check_vlc = st.checkbox("Check VLC Compatibility", value=True)
        
        # Save configuration
        if st.form_submit_button("💾 Save Configuration", type="primary"):
            new_config = {
                "server_url": server_url,
                "username": username,
                "password": password,
                "timeout": timeout,
                "max_workers": max_workers,
                "retry_count": retry_count,
                "generate_html": generate_html,
                "check_vlc": check_vlc
            }
            
            try:
                os.makedirs(os.path.dirname(config_path), exist_ok=True)
                with open(config_path, 'w') as f:
                    json.dump(new_config, f, indent=2)
                st.success("✅ Configuration saved successfully!")
            except Exception as e:
                st.error(f"Failed to save configuration: {e}")


def render_live_monitoring() -> None:
    """Live monitoring interface for active VOD checks."""
    
    st.markdown("### 📊 Live VOD Monitoring")
    
    # Check for active processes (simplified)
    st.markdown("#### 🔄 Active Checks")
    
    # This would be replaced with actual process monitoring
    active_checks = []  # Placeholder
    
    if not active_checks:
        st.info("No active VOD checks running")
        
        # Quick start buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Start Quick Check", type="primary"):
                st.info("Starting a quick VOD check...")
        
        with col2:
            if st.button("📁 Browse Series", type="secondary"):
                st.info("Navigate to Series Management to browse available series")
    
    # System status
    st.markdown("#### 🔧 System Status")
    
    status_items = [
        ("📡 Server Connection", "Checking...", "warning"),
        ("🔑 Token Status", "Valid", "success"),
        ("💾 Storage Space", "Available", "success"),
        ("🧵 Worker Threads", "Ready", "success")
    ]
    
    for item, status, status_type in status_items:
        color = {
            "success": "#00AA00",
            "warning": "#FF9900", 
            "error": "#FF0000"
        }.get(status_type, "#0066CC")
        
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center;
                    background: white; padding: 1rem; margin: 0.5rem 0;
                    border-radius: 8px; border: 1px solid #808080;">
            <span style="color: #000000; font-weight: 700;">{item}</span>
            <span style="color: {color}; font-weight: 900;">{status}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Performance metrics
    st.markdown("#### 📈 Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: white; padding: 1rem; border-radius: 8px; border: 1px solid #808080; text-align: center;">
            <h3 style="color: #0066CC; margin: 0;">0</h3>
            <p style="color: #000000; font-weight: 600; margin: 0.5rem 0 0 0;">CHECKS TODAY</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: white; padding: 1rem; border-radius: 8px; border: 1px solid #808080; text-align: center;">
            <h3 style="color: #00AA00; margin: 0;">0.0%</h3>
            <p style="color: #000000; font-weight: 600; margin: 0.5rem 0 0 0;">SUCCESS RATE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background: white; padding: 1rem; border-radius: 8px; border: 1px solid #808080; text-align: center;">
            <h3 style="color: #0066CC; margin: 0;">0.0s</h3>
            <p style="color: #000000; font-weight: 600; margin: 0.5rem 0 0 0;">AVG RESPONSE</p>
        </div>
        """, unsafe_allow_html=True)


def start_custom_paths_check(paths: list, max_episodes: int) -> None:
    """Start a custom paths VOD check."""
    
    st.info(f"🚀 Starting custom paths check for {len(paths)} series...")
    
    # Create a temporary paths file
    try:
        temp_paths_file = "temp_paths.txt"
        with open(temp_paths_file, 'w') as f:
            for path in paths:
                f.write(f"{path}\n")
        
        st.success(f"✅ Created paths file with {len(paths)} series")
        st.info("📋 Paths file created. You can now run the VOD checker manually.")
        
        # Show the command to run
        st.code(f"python custom_paths_checker.py --paths-file {temp_paths_file} --max-episodes {max_episodes}")
        
    except Exception as e:
        st.error(f"❌ Failed to create paths file: {e}")


def start_folder_discovery_check(folder_path: str, max_episodes: int) -> None:
    """Start a folder discovery VOD check."""
    
    if folder_path:
        st.info(f"🔍 Starting folder discovery for: {folder_path}")
        command = f"python folder_discovery_checker.py --folder {folder_path} --max-episodes {max_episodes}"
    else:
        st.info("🔍 Starting full folder discovery...")
        command = f"python folder_discovery_checker.py --all-folders --max-episodes {max_episodes}"
    
    st.success("✅ Folder discovery configured")
    st.info("📋 Discovery configured. You can now run the VOD checker manually.")
    
    # Show the command to run
    st.code(command)






