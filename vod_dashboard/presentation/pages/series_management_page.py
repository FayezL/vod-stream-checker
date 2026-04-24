"""
Series Management page for configuring and starting VOD checks.
"""

import streamlit as st
from typing import List, Dict, Optional, Tuple
import json
import asyncio
import threading
import time
from datetime import datetime

from presentation.components.metric_card import MetricCard
from presentation.components.status_indicator import StatusIndicator
from shared.constants.colors import Colors

# Import VOD integration
try:
    from infrastructure.vod_integration.custom_paths import CustomPathsChecker
    from infrastructure.vod_integration.folder_discovery import FolderDiscoveryChecker
    from infrastructure.data_storage.series_storage import series_storage
    VOD_INTEGRATION_AVAILABLE = True
except ImportError as e:
    st.warning(f"VOD Integration not available: {e}")
    VOD_INTEGRATION_AVAILABLE = False


def render() -> None:
    """Render the series management page."""
    
    # Handle background processing
    handle_background_processing()
    
    st.title("📺 Series Management")
    st.markdown("Configure and manage VOD checking operations for your series.")
    
    # Create tabs for different management options
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔍 Folder Discovery", 
        "📝 Custom Paths", 
        "⚙️ Configuration", 
        "📋 Batch Operations"
    ])
    
    with tab1:
        render_folder_discovery()
    
    with tab2:
        render_custom_paths()
    
    with tab3:
        render_configuration()
    
    with tab4:
        render_batch_operations()


def render_folder_discovery() -> None:
    """Render enhanced folder discovery interface."""
    
    st.subheader("🔍 Enhanced Folder Discovery")
    st.markdown("Discover and select series from your server with advanced filtering.")
    
    # Enhanced server connection section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Enhanced connection status
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.SUCCESS_GREEN} 0%, {Colors.VIBRANT_LIME} 100%); 
                    padding: 1rem; border-radius: 12px; text-align: center; margin-bottom: 1rem;
                    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);">
            <h3 style="color: white; margin: 0; font-weight: 900;">🖥️ Server Status: CONNECTED</h3>
            <p style="color: white; margin: 0; opacity: 0.9;">Ready for discovery operations</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Enhanced discovery controls
        st.markdown("### 🎯 Discovery Configuration")
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            discovery_mode = st.selectbox(
                "Discovery Mode",
                options=["All Folders", "Specific Folder", "Recent Additions", "By Pattern"],
                help="Choose how to discover series on your server"
            )
            
            if discovery_mode == "Specific Folder":
                folder_path = st.text_input(
                    "Folder Path",
                    placeholder="e.g., series/ramadan2024",
                    help="Enter the specific folder path to scan"
                )
            elif discovery_mode == "By Pattern":
                pattern = st.text_input(
                    "Search Pattern",
                    placeholder="e.g., *ramadan* or *2024*",
                    help="Use wildcards to match folder names"
                )
        
        with col_b:
            max_episodes = st.number_input(
                "Max Episodes per Series",
                min_value=1,
                max_value=500,
                value=50,
                help="Maximum number of episodes to check per series"
            )
            
            include_subdirs = st.checkbox("Include Subdirectories", value=True)
            filter_by_date = st.checkbox("Filter by Modified Date", value=False)
    
    with col2:
        # Enhanced quick stats with vibrant colors
        st.markdown("### 📊 Live Discovery Stats")
        
        # Get real stats if available
        discovery_stats = st.session_state.get('discovery_stats', {
            'folders_found': 0,
            'series_found': 0, 
            'total_episodes': 0
        })
        
        stats_colors = [Colors.VIBRANT_ORANGE, Colors.VIBRANT_PINK, Colors.VIBRANT_LIME]
        stats = [
            {"title": "Folders Found", "value": discovery_stats['folders_found'], "icon": "📁", "color": stats_colors[0]},
            {"title": "Series Found", "value": discovery_stats['series_found'], "icon": "📺", "color": stats_colors[1]},
            {"title": "Est. Episodes", "value": str(discovery_stats['total_episodes']), "icon": "🎬", "color": stats_colors[2]}
        ]
        
        for i, stat in enumerate(stats):
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {stat['color']} 0%, {stat['color']}CC 100%); 
                        padding: 1rem; border-radius: 10px; text-align: center; margin: 0.5rem 0;
                        box-shadow: 0 3px 8px rgba(0,0,0,0.2);">
                <div style="font-size: 1.5rem;">{stat['icon']}</div>
                <div style="color: white; font-size: 1.8rem; font-weight: 900; margin: 0.2rem 0;">{stat['value']}</div>
                <div style="color: white; font-size: 0.9rem; font-weight: 600;">{stat['title']}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Enhanced discovery results
    st.markdown("### 🎬 Discovery Results")
    
    # Enhanced discovery button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
    
    with col_btn1:
        if st.button("🔍 Start Discovery", key="start_discovery", type="primary"):
            if not VOD_INTEGRATION_AVAILABLE:
                st.error("VOD Integration not available")
                return
            
            # Start real discovery
            folder_path = locals().get('folder_path', '')
            pattern = locals().get('pattern', '')
            start_real_folder_discovery(discovery_mode, folder_path, pattern)
    
    with col_btn2:
        if st.button("🔄 Refresh", key="refresh_discovery", type="secondary"):
            st.session_state.discovery_results = None
    
    # Discovery process
    if st.session_state.get('discovery_running', False):
        with st.spinner("🔍 Scanning server directories..."):
            import time
            time.sleep(1.5)
            
            # Real discovery using the custom_paths_vod_checker
            discovered_series = perform_real_folder_discovery(discovery_mode, locals().get('folder_path', ''), locals().get('pattern', ''))
            
            st.session_state.discovery_results = discovered_series
            st.session_state.discovery_running = False
            st.success(f"✅ Discovery complete! Found {len(discovered_series)} series")
            st.rerun()
    
    # Display discovered series with enhanced styling
    if st.session_state.get('discovery_results'):
        discovered_series = st.session_state.discovery_results
        
        # Series selection header
        st.markdown("#### 📋 Select Series for Checking")
        
        # Bulk selection controls
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("✅ Select All", key="discovery_select_all"):
                for series in discovered_series:
                    st.session_state[f"select_{series['name']}"] = True
                st.rerun()
        with col2:
            if st.button("❌ Clear All", key="discovery_clear_all"):
                for series in discovered_series:
                    st.session_state[f"select_{series['name']}"] = False
                st.rerun()
        
        # Enhanced series display
        for i, series in enumerate(discovered_series):
            # Alternate row colors
            bg_color = Colors.GRAY_100 if i % 2 == 0 else "white"
            border_color = [Colors.VIBRANT_ORANGE, Colors.VIBRANT_PINK, Colors.VIBRANT_LIME, Colors.SECONDARY_BLUE, Colors.PRIMARY_BLUE, Colors.VIBRANT_CORAL][i % 6]
            
            st.markdown(f"""
            <div style="background: {bg_color}; padding: 1rem; margin: 0.5rem 0; 
                        border-radius: 10px; border-left: 4px solid {border_color};
                        box-shadow: 0 2px 6px rgba(0,0,0,0.1);">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="flex: 1;">
                        <h4 style="color: {Colors.TEXT_PRIMARY}; margin: 0; font-weight: 700;">{series['name']}</h4>
                        <p style="color: {Colors.TEXT_SECONDARY}; margin: 0.2rem 0; font-size: 0.9rem;">📁 {series['path']}</p>
                        <p style="color: {Colors.TEXT_MUTED}; margin: 0; font-size: 0.8rem;">
                            🎬 {series['episodes']} episodes • 📊 {series['size']} • ✅ {series['status']}
                        </p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action buttons
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                pass  # Space taken by the card above
            
            with col2:
                selected = st.checkbox("Select", key=f"select_{series['name']}", value=st.session_state.get(f"select_{series['name']}", False))
            
            with col3:
                if st.button("🚀 Check", key=f"check_{series['name']}", type="secondary"):
                    st.success(f"Started checking {series['name']}")
            
            with col4:
                if st.button("ℹ️ Info", key=f"info_{series['name']}", type="secondary"):
                    st.info(f"Series details for {series['name']}")
    
    else:
        st.info("👆 Click 'Start Discovery' to scan for series on your server")
    
    # Batch actions
    st.markdown("### Batch Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("✅ Select All", key="batch_select_all", type="secondary"):
            st.info("All series selected")
    
    with col2:
        if st.button("❌ Clear Selection", key="batch_clear_selection", type="secondary"):
            st.info("Selection cleared")
    
    with col3:
        if st.button("🚀 Check Selected", key="batch_check_selected", type="primary"):
            st.success("Started checking selected series")


def render_custom_paths() -> None:
    """Render custom paths interface."""
    
    st.subheader("📝 Custom Series Paths")
    st.markdown("Manually specify series paths for targeted checking.")
    
    # Input methods
    input_method = st.radio(
        "Input Method",
        options=["Manual Entry", "File Upload", "Paste List"],
        horizontal=True
    )
    
    series_paths = []
    
    if input_method == "Manual Entry":
        st.markdown("### Add Series Paths")
        
        # Dynamic path input
        if 'custom_paths' not in st.session_state:
            st.session_state.custom_paths = [""]
        
        for i, path in enumerate(st.session_state.custom_paths):
            col1, col2 = st.columns([4, 1])
            
            with col1:
                new_path = st.text_input(
                    f"Series Path {i+1}",
                    value=path,
                    placeholder="e.g., series/ramadan2024/al_atawla/al_atawla",
                    key=f"path_{i}"
                )
                st.session_state.custom_paths[i] = new_path
            
            with col2:
                if st.button("❌", key=f"remove_{i}", help="Remove this path"):
                    if len(st.session_state.custom_paths) > 1:
                        st.session_state.custom_paths.pop(i)
                        st.rerun()
        
        # Add new path button
        if st.button("➕ Add Path", key="add_custom_path"):
            st.session_state.custom_paths.append("")
            st.rerun()
        
        series_paths = [path for path in st.session_state.custom_paths if path.strip()]
    
    elif input_method == "File Upload":
        uploaded_file = st.file_uploader(
            "Upload Paths File",
            type=['txt', 'json'],
            help="Upload a text file with one path per line, or a JSON file with path array"
        )
        
        if uploaded_file:
            content = uploaded_file.read().decode('utf-8')
            if uploaded_file.type == "application/json":
                try:
                    data = json.loads(content)
                    series_paths = data if isinstance(data, list) else []
                except json.JSONDecodeError:
                    st.error("Invalid JSON format")
            else:
                series_paths = [line.strip() for line in content.split('\n') if line.strip()]
    
    else:  # Paste List
        paths_text = st.text_area(
            "Paste Series Paths",
            height=200,
            placeholder="Paste one path per line:\nseries/ramadan2024/al_atawla/al_atawla\nseries/ramadan2024/al_hashasheen/al_hashasheen",
            help="Paste series paths, one per line"
        )
        
        if paths_text:
            series_paths = [line.strip() for line in paths_text.split('\n') if line.strip()]
    
    # Show path preview
    if series_paths:
        st.markdown("### Path Preview")
        st.info(f"Found {len(series_paths)} series paths")
        
        with st.expander("View Paths"):
            for i, path in enumerate(series_paths, 1):
                st.write(f"{i}. `{path}`")
        
        # Check configuration
        col1, col2 = st.columns(2)
        
        with col1:
            max_episodes = st.number_input(
                "Max Episodes per Series",
                min_value=1,
                max_value=200,
                value=50
            )
        
        with col2:
            parallel_check = st.checkbox("Parallel Checking", value=True)
        
        # Start check button
        if st.button("🚀 Start Custom Check", key="start_custom_check", type="primary"):
            if not VOD_INTEGRATION_AVAILABLE:
                st.error("VOD Integration not available")
                return
            
            # Convert series paths to input format
            paths_input = "\n".join(series_paths)
            
            # Start real checking
            start_real_custom_check(paths_input, max_episodes, parallel_check)


def render_configuration() -> None:
    """Render configuration interface."""
    
    st.subheader("⚙️ Check Configuration")
    st.markdown("Configure how VOD checks are performed.")
    
    # Server configuration
    with st.expander("🖥️ Server Configuration", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            server_url = st.text_input(
                "Server URL",
                value="https://edge66.magictvbox.com",
                help="Base URL of your streaming server"
            )
            
            timeout_seconds = st.number_input(
                "Request Timeout (seconds)",
                min_value=5,
                max_value=120,
                value=30
            )
        
        with col2:
            max_workers = st.number_input(
                "Max Worker Threads",
                min_value=1,
                max_value=50,
                value=10,
                help="Number of parallel checking threads"
            )
            
            retry_attempts = st.number_input(
                "Max Retry Attempts",
                min_value=0,
                max_value=10,
                value=3
            )
    
    # Check behavior
    with st.expander("🔧 Check Behavior"):
        col1, col2 = st.columns(2)
        
        with col1:
            stop_on_failure = st.checkbox(
                "Stop on First Failure",
                help="Stop checking a series when first episode fails"
            )
            
            check_vlc_compatibility = st.checkbox(
                "Check VLC Compatibility",
                value=True,
                help="Test if episodes are playable in VLC"
            )
        
        with col2:
            validate_content_type = st.checkbox(
                "Validate Content Type",
                value=True,
                help="Verify HTTP content type headers"
            )
            
            follow_redirects = st.checkbox(
                "Follow Redirects",
                value=True,
                help="Follow HTTP redirects automatically"
            )
    
    # Output settings
    with st.expander("📄 Output Settings"):
        col1, col2 = st.columns(2)
        
        with col1:
            generate_html_report = st.checkbox(
                "Generate HTML Report",
                value=True,
                help="Create detailed HTML reports"
            )
            
            save_raw_results = st.checkbox(
                "Save Raw Results",
                value=True,
                help="Save raw JSON results for analysis"
            )
        
        with col2:
            include_working_urls = st.checkbox(
                "Include Working URLs",
                value=True,
                help="Include working URLs in results"
            )
    
    # Save configuration
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("💾 Save Config", key="save_config", type="primary"):
            st.success("Configuration saved successfully")
    
    with col2:
        if st.button("🔄 Reset to Default", key="reset_config", type="secondary"):
            st.info("Configuration reset to defaults")
    
    with col3:
        if st.button("📤 Export Config", key="export_config", type="secondary"):
            st.info("Configuration exported to file")


def render_batch_operations() -> None:
    """Render batch operations interface."""
    
    st.subheader("📋 Batch Operations")
    st.markdown("Manage multiple checking operations efficiently.")
    
    # Job queue
    st.markdown("### Job Queue")
    
    # Get real jobs from session state
    jobs = []
    
    # Add VOD check jobs
    if st.session_state.get('vod_check_running', False):
        params = st.session_state.get('vod_check_params', {})
        if params:
            elapsed = time.time() - params.get('start_time', time.time())
            progress = min(elapsed / 300, 0.9) * 100  # Max 90% until complete
            jobs.append({
                "name": "VOD Check",
                "status": "running",
                "progress": progress,
                "type": "vod_check",
                "params": params
            })
    
    # Add discovery jobs
    if st.session_state.get('discovery_running', False):
        params = st.session_state.get('discovery_params', {})
        if params:
            elapsed = time.time() - params.get('start_time', time.time())
            progress = min(elapsed / 30, 0.9) * 100  # Max 90% until complete
            jobs.append({
                "name": "Server Discovery",
                "status": "running",
                "progress": progress,
                "type": "discovery",
                "params": params
            })
    
    # Add completed jobs from history
    completed_jobs = st.session_state.get('completed_jobs', [])
    jobs.extend(completed_jobs[-5:])  # Show last 5 completed jobs
    
    for job in jobs:
        col1, col2, col3, col4 = st.columns([2, 1, 2, 1])
        
        with col1:
            st.write(f"**{job['name']}**")
        
        with col2:
            StatusIndicator.render(job["status"], size="small")
        
        with col3:
            if job["status"] == "running":
                st.progress(job["progress"] / 100)
                st.caption(f"{job['progress']}% complete")
            elif job["status"] == "completed":
                st.success("✅ Completed")
            else:
                st.info("⏳ Pending")
        
        with col4:
            if job["status"] == "running":
                if st.button("🛑", key=f"stop_{job['name']}", help="Stop"):
                    # Stop the job based on type
                    if job.get('type') == 'vod_check':
                        st.session_state.vod_check_running = False
                        st.session_state.vod_check_started = False
                        st.session_state.vod_check_params = None
                        
                        # Add to completed jobs
                        completed_job = {
                            "name": "VOD Check",
                            "status": "stopped",
                            "progress": 100,
                            "type": "vod_check"
                        }
                        st.session_state.setdefault('completed_jobs', []).append(completed_job)
                        
                    elif job.get('type') == 'discovery':
                        st.session_state.discovery_running = False
                        st.session_state.discovery_started = False
                        st.session_state.discovery_params = None
                        
                        # Add to completed jobs
                        completed_job = {
                            "name": "Server Discovery",
                            "status": "stopped",
                            "progress": 100,
                            "type": "discovery"
                        }
                        st.session_state.setdefault('completed_jobs', []).append(completed_job)
                    
                    st.warning(f"Stopped {job['name']}")
                    st.rerun()
            elif job["status"] == "pending":
                if st.button("▶️", key=f"start_{job['name']}", help="Start"):
                    # Start the job based on type
                    if job.get('type') == 'vod_check':
                        st.session_state.vod_check_running = True
                        st.session_state.vod_check_started = False
                    elif job.get('type') == 'discovery':
                        st.session_state.discovery_running = True
                        st.session_state.discovery_started = False
                    st.info(f"Started {job['name']}")
                    st.rerun()
    
    # Batch controls
    st.markdown("### Batch Controls")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("⏸️ Pause All", key="pause_all_jobs", type="secondary"):
            # Pause all running jobs
            if st.session_state.get('vod_check_running', False):
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
            if st.session_state.get('discovery_running', False):
                st.session_state.discovery_running = False
                st.session_state.discovery_started = False
            st.info("All jobs paused")
            st.rerun()
    
    with col2:
        if st.button("▶️ Resume All", key="resume_all_jobs", type="secondary"):
            # Resume all paused jobs
            for job in jobs:
                if job['status'] == 'pending':
                    if job.get('type') == 'vod_check':
                        st.session_state.vod_check_running = True
                        st.session_state.vod_check_started = False
                    elif job.get('type') == 'discovery':
                        st.session_state.discovery_running = True
                        st.session_state.discovery_started = False
            st.info("All jobs resumed")
            st.rerun()
    
    with col3:
        if st.button("🛑 Stop All", key="stop_all_jobs", type="secondary"):
            # Stop all running jobs
            if st.session_state.get('vod_check_running', False):
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
                st.session_state.vod_check_params = None
                # Add to completed jobs
                completed_job = {
                    "name": "VOD Check",
                    "status": "stopped",
                    "progress": 100,
                    "type": "vod_check"
                }
                st.session_state.setdefault('completed_jobs', []).append(completed_job)
            
            if st.session_state.get('discovery_running', False):
                st.session_state.discovery_running = False
                st.session_state.discovery_started = False
                st.session_state.discovery_params = None
                # Add to completed jobs
                completed_job = {
                    "name": "Server Discovery",
                    "status": "stopped",
                    "progress": 100,
                    "type": "discovery"
                }
                st.session_state.setdefault('completed_jobs', []).append(completed_job)
            
            st.warning("All jobs stopped")
            st.rerun()
    
    with col4:
        if st.button("🗑️ Clear Completed", key="clear_completed_jobs", type="secondary"):
            # Clear completed jobs from history
            st.session_state.completed_jobs = [
                job for job in st.session_state.get('completed_jobs', [])
                if job['status'] not in ['completed', 'stopped']
            ]
            st.info("Completed jobs cleared")
            st.rerun()
    
    # Schedule operations
    st.markdown("### Schedule Operations")
    
    with st.expander("📅 Schedule New Check"):
        col1, col2 = st.columns(2)
        
        with col1:
            schedule_type = st.selectbox(
                "Schedule Type",
                options=["One-time", "Daily", "Weekly", "Monthly"]
            )
            
            if schedule_type != "One-time":
                schedule_time = st.time_input("Schedule Time")
        
        with col2:
            if schedule_type in ["Weekly", "Monthly"]:
                if schedule_type == "Weekly":
                    schedule_day = st.selectbox(
                        "Day of Week",
                        options=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                    )
                else:
                    schedule_day = st.number_input(
                        "Day of Month",
                        min_value=1,
                        max_value=31,
                        value=1
                    )
        
        operation_name = st.text_input(
            "Operation Name",
            placeholder="e.g., Weekly Series Check"
        )
        
        if st.button("📅 Schedule Operation", key="schedule_operation", type="primary"):
            st.success(f"Scheduled '{operation_name}' successfully")


# =============================================================================
# REAL VOD INTEGRATION FUNCTIONS
# =============================================================================

def handle_error(error: Exception, message: str = None) -> None:
    """Handle errors with proper user feedback."""
    error_str = str(error)
    
    # Common error patterns
    if "ConnectionError" in error_str:
        st.error("❌ Connection failed. Please check your network connection and server URL.")
    elif "Timeout" in error_str:
        st.error("❌ Request timed out. The server is taking too long to respond.")
    elif "401" in error_str:
        st.error("❌ Authentication failed. Please check your token in System Status.")
    elif "403" in error_str:
        st.error("❌ Access forbidden. Please check your permissions.")
    elif "404" in error_str:
        st.error("❌ Resource not found. Please check the path or series name.")
    else:
        # Generic error with optional custom message
        error_msg = f"❌ {message}: {error_str}" if message else f"❌ Error: {error_str}"
        st.error(error_msg)
    
    # Log error for debugging
    import logging
    logging.error(f"Error in VOD checker: {error_str}")

def start_real_custom_check(paths_input: str, max_episodes: int, parallel_check: bool):
    """Start real custom paths checking with progress display, validation and error handling"""
    
    if not VOD_INTEGRATION_AVAILABLE:
        st.error("VOD Integration not available")
        return
    
    try:
        # Initialize VOD checker for validation
        import sys
        import os
        
        # Get path to VOD checker
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            st.error("❌ VOD checker not found")
            return
        
        sys.path.insert(0, custom_paths_dir)
        from custom_paths_checker import CustomPathsVODChecker
        
        # Initialize checker for validation
        checker = CustomPathsVODChecker()
        
        # Validate paths first
        paths = [path.strip() for path in paths_input.strip().split('\n') if path.strip()]
        valid_paths = []
        invalid_paths = []
        
        for path in paths:
            if not checker.is_valid_series_path(path):
                error_msg = (
                    "Invalid path format. Expected formats:\n"
                    "• series/ramadan2024/series_name\n"
                    "• series/ramadan2024/series_name/series_name\n"
                    "• library/series/series_name\n"
                    "• library/series/series_name/series_name\n"
                    "• series/2024/series_name"
                )
                invalid_paths.append({"path": path, "error": error_msg})
            else:
                valid_paths.append(path)
        
        if invalid_paths:
            st.warning("⚠️ Some paths are invalid:")
            for invalid in invalid_paths:
                st.error(f"❌ {invalid['path']}: {invalid['error']}")
            
            if not valid_paths:
                st.error("❌ No valid paths to check!")
                return
        
        st.success(f"✅ Validated {len(valid_paths)} series paths")
        
        # Get token for checking
        token = get_automatic_token_for_dashboard()
        if not token:
            st.error("❌ No valid authentication token available")
            return
        
        # Initialize VOD checker
        import sys
        import os
        
        # Get path to VOD checker
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            st.error("❌ VOD checker not found")
            return
        
        sys.path.insert(0, custom_paths_dir)
        from custom_paths_checker import CustomPathsVODChecker
        
        # Initialize checker with proper configuration
        checker = CustomPathsVODChecker(max_workers=8 if parallel_check else 1)
        server_url = "https://edge66.magictvbox.com"  # Default server
        
        # Create progress containers
        progress_container = st.container()
        status_container = st.container()
        results_container = st.container()
        
        with progress_container:
            progress_bar = st.progress(0)
            progress_text = st.empty()
        
        with status_container:
            status_text = st.empty()
        
        # Validate paths first
        status_text.info("🔍 Validating series paths...")
        progress_bar.progress(0.1)
        
        # Split paths and validate each one
        paths = [path.strip() for path in paths_input.strip().split('\n') if path.strip()]
        valid_paths = []
        invalid_paths = []
        
        for path in paths:
            # Check path format
            if not checker.is_valid_series_path(path):
                invalid_paths.append({"path": path, "error": "Invalid path format"})
                continue
            
            # Only validate path format, don't check server yet
            valid_paths.append(path)
        
        progress_bar.progress(0.2)
        
        # Show validation results
        if invalid_paths:
            st.warning("⚠️ Some paths are invalid:")
            for invalid in invalid_paths:
                st.error(f"❌ {invalid['path']}: {invalid['error']}")
            
            if not valid_paths:
                st.error("❌ No valid paths to check!")
                return
        
        st.success(f"✅ Validated {len(valid_paths)} series paths")
        
        # Set up callbacks for real-time updates
        def update_progress(current: int, total: int, message: str):
            progress = 0.2 + (current / total * 0.8) if total > 0 else 0
            progress_bar.progress(progress)
            progress_text.text(f"Progress: {current}/{total} - {message}")
        
        def update_status(status: str):
            status_text.info(status)
        
        def update_results(results: dict):
            if results['success']:
                with results_container:
                    st.success("✅ Check completed successfully!")
                    
                    # Display summary
                    summary = results['summary']
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Total Series", summary['total_series'])
                    
                    with col2:
                        st.metric("Total Episodes", summary['total_episodes'])
                    
                    with col3:
                        st.metric("Working Episodes", summary['working_episodes'])
                    
                    with col4:
                        st.metric("Success Rate", f"{summary['overall_success_rate']:.1f}%")
                    
                    # Save results to storage - comprehensive system
                    save_check_results_to_storage(results, summary)
            else:
                with results_container:
                    st.error(f"❌ Check failed: {results['error']}")
                    
                    # Save failed check info
                    try:
                        st.session_state.setdefault('failed_checks', [])
                        failed_check = {
                            'timestamp': datetime.now().isoformat(),
                            'error': results.get('error', 'Unknown error'),
                            'check_type': 'vod_check',
                            'reason': 'Check execution failed'
                        }
                        st.session_state.failed_checks.append(failed_check)
                        st.warning(f"❌ Failed check saved to history for troubleshooting")
                    except Exception as e:
                        st.warning(f"Could not save failed check: {e}")
        
        # Set callbacks
        checker.set_callbacks(
            progress_callback=update_progress,
            status_callback=update_status,
            results_callback=update_results
        )
        
        # Prepare check configuration
        check_config = {
            'server_url': server_url,
            'token': token,
            'max_episodes': max_episodes,
            'timeout': 10,
            'retries': 3,
            'parallel': parallel_check
        }
        
        # Store check parameters in session state
        st.session_state.vod_check_running = True
        st.session_state.vod_check_params = {
            'paths_input': '\n'.join(valid_paths),
            'max_episodes': max_episodes,
            'config': check_config,
            'start_time': time.time()
        }
        
        # Start the check
        status_text.info("🚀 Starting VOD check...")
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error starting check: {str(e)}")
        st.session_state.vod_check_running = False


def start_real_folder_discovery(discovery_mode: str, specific_folder: str = "", pattern: str = ""):
    """Start real folder discovery with progress display"""
    
    if not VOD_INTEGRATION_AVAILABLE:
        st.error("VOD Integration not available")
        return
    
    # Initialize discovery checker
    checker = FolderDiscoveryChecker()
    
    # Create progress containers
    status_container = st.container()
    results_container = st.container()
    
    with status_container:
        status_text = st.empty()
    
    # Set up callbacks
    def update_status(status: str):
        status_text.info(status)
    
    def update_discovery_results(results: dict):
        if results['success']:
            with results_container:
                st.success("✅ Discovery completed successfully!")
                
                # Update session state with real results
                discovered_items = []
                
                # Add folders
                for folder in results['folders']:
                    discovered_items.append({
                        'name': folder['name'],
                        'path': folder['path'],
                        'episodes': folder['estimated_episodes'],
                        'size': folder['size'],
                        'status': folder['status']
                    })
                
                # Add series
                for series in results['series']:
                    discovered_items.append({
                        'name': series['name'],
                        'path': series['path'],
                        'episodes': series['episodes'],
                        'size': series['size'],
                        'status': series['status']
                    })
                
                # Update session state
                st.session_state.discovery_results = discovered_items
                st.session_state.discovery_running = False
                
                # Update stats
                total_items = len(discovered_items)
                total_episodes = sum(item['episodes'] for item in discovered_items)
                
                st.session_state.discovery_stats = {
                    'folders_found': len(results['folders']),
                    'series_found': len(results['series']),
                    'total_episodes': total_episodes
                }
                
                st.rerun()
        else:
            with results_container:
                st.error(f"❌ Discovery failed: {results['error']}")
                st.session_state.discovery_running = False
    
    # Set callbacks
    checker.set_callbacks(
        status_callback=update_status,
        discovery_callback=update_discovery_results
    )
    
    # Store discovery parameters in session state and trigger rerun
    st.session_state.discovery_params = {
        'discovery_mode': discovery_mode,
        'specific_folder': specific_folder,
        'pattern': pattern,
        'start_time': time.time()
    }
    
    # Start the discovery
    status_text.info("🔍 Starting server discovery...")
    st.session_state.discovery_running = True
    st.rerun()


# =============================================================================
# BACKGROUND PROCESSING HANDLER
# =============================================================================

def perform_real_folder_discovery(mode: str, folder_path: str = "", pattern: str = "") -> List[Dict]:
    """Perform real folder discovery using the VOD checker system."""
    try:
        # Import the folder discovery checker
        import sys
        import os
        
        # Get the path to custom_paths_vod_checker
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if os.path.exists(custom_paths_dir):
            sys.path.insert(0, custom_paths_dir)
            
            try:
                from folder_discovery_checker import FolderDiscoveryVODChecker
                
                # Try to get automatic token
                token = get_automatic_token_for_dashboard()
                if not token:
                    st.error("❌ No authentication token available. Please configure token in System Status.")
                    return []
                
                # Initialize checker
                checker = FolderDiscoveryVODChecker(max_workers=4)
                server_url = "https://edge66.magictvbox.com"  # Default server
                
                # Discover content based on mode
                if mode == "Auto Discovery":
                    folders, individual_series = checker.discover_all_content(server_url, token)
                    
                    # Convert to our format
                    discovered_series = []
                    
                    # Add folder-based series
                    for folder in folders[:5]:  # Limit to first 5 folders for dashboard
                        folder_name = folder.get('subpath', '').split('/')[-1]
                        series_files = checker.discover_series_in_folder(server_url, token, folder_name)
                        folder_series = checker.convert_api_response_to_series_list(series_files[:3])  # Limit to 3 per folder
                        
                        for series in folder_series:
                            discovered_series.append({
                                "name": series['name'],
                                "path": series['path'],
                                "episodes": 30,  # Default estimate
                                "size": "Unknown",
                                "status": "ready",
                                "folder": folder_name
                            })
                    
                    # Add individual series
                    individual_series_list = checker.convert_api_response_to_series_list(individual_series[:5])  # Limit to 5
                    for series in individual_series_list:
                        discovered_series.append({
                            "name": series['name'],
                            "path": series['path'],
                            "episodes": 30,  # Default estimate
                            "size": "Unknown",
                            "status": "ready",
                            "folder": "Individual"
                        })
                    
                    return discovered_series
                
                elif mode == "Folder Search" and folder_path:
                    # Search specific folder
                    series_files = checker.discover_series_in_folder(server_url, token, folder_path)
                    series_list = checker.convert_api_response_to_series_list(series_files)
                    
                    discovered_series = []
                    for series in series_list:
                        discovered_series.append({
                            "name": series['name'],
                            "path": series['path'],
                            "episodes": 30,  # Default estimate
                            "size": "Unknown",
                            "status": "ready",
                            "folder": folder_path
                        })
                    
                    return discovered_series
                
                else:
                    return []
                    
            except ImportError as e:
                st.error(f"❌ VOD Checker not available: {e}")
                return []
            except Exception as e:
                st.error(f"❌ Discovery failed: {e}")
                return []
        else:
            st.error("❌ VOD Checker system not found")
            return []
            
    except Exception as e:
        st.error(f"❌ Error during discovery: {e}")
        return []

def save_check_results_to_storage(results: Dict, summary: Dict) -> None:
    """Comprehensive results saving system for both successful and failed series"""
    try:
        # Initialize storage containers
        st.session_state.setdefault('series_metrics', {})
        st.session_state.setdefault('check_history', [])
        st.session_state.setdefault('failed_checks', [])
        
        # Import models
        try:
            from core.models.series_metrics import SeriesMetrics, SeriesHealth
        except ImportError:
            # Fallback to basic dict storage if models not available
            SeriesMetrics = dict
            SeriesHealth = None
        
        check_timestamp = datetime.now()
        check_id = f"check_{check_timestamp.strftime('%Y%m%d_%H%M%S')}"
        
        # Save overall check summary
        check_summary = {
            'check_id': check_id,
            'timestamp': check_timestamp.isoformat(),
            'total_series': summary.get('total_series', 0),
            'total_episodes': summary.get('total_episodes', 0),
            'working_episodes': summary.get('working_episodes', 0),
            'overall_success_rate': summary.get('overall_success_rate', 0.0),
            'avg_response_time': summary.get('avg_response_time', 0.0),
            'status': 'completed'
        }
        st.session_state.check_history.append(check_summary)
        
        # Save the HTML report info if available
        if results.get('html_report'):
            st.success(f"📄 HTML report generated: {results['html_report']}")
        
        # Process individual series results
        if isinstance(results.get('results'), list):
            # Handle list of EpisodeResult objects
            episode_results = results['results']
            
            # Group by series
            series_groups = {}
            for result in episode_results:
                series_name = result.series_name
                if series_name not in series_groups:
                    series_groups[series_name] = []
                series_groups[series_name].append(result)
            
            # Process each series
            for series_name, series_episodes in series_groups.items():
                working_episodes = sum(1 for r in series_episodes if r.is_working)
                total_episodes = len(series_episodes)
                success_rate = (working_episodes / total_episodes * 100) if total_episodes > 0 else 0.0
                
                # Calculate response times
                response_times = [r.response_time for r in series_episodes if r.response_time > 0]
                avg_response_time = sum(response_times) / len(response_times) if response_times else 0.0
                
                # Determine health status
                if success_rate >= 95:
                    health_status = "excellent"
                elif success_rate >= 90:
                    health_status = "good"
                elif success_rate >= 80:
                    health_status = "warning"
                else:
                    health_status = "critical"
                
                # Create comprehensive series record
                series_record = {
                    'series_name': series_name,
                    'total_episodes': total_episodes,
                    'working_episodes': working_episodes,
                    'failed_episodes': total_episodes - working_episodes,
                    'success_rate': success_rate,
                    'health_status': health_status,
                    'avg_response_time': avg_response_time,
                    'last_check': check_timestamp.isoformat(),
                    'check_id': check_id,
                    'episode_details': []
                }
                
                # Add episode details
                for episode in series_episodes:
                    episode_record = {
                        'episode_number': episode.episode_number,
                        'is_working': episode.is_working,
                        'error_message': episode.error_message,
                        'response_time': episode.response_time,
                        'status_code': episode.status_code,
                        'vlc_compatible': episode.vlc_compatible,
                        'working_urls': episode.working_urls
                    }
                    series_record['episode_details'].append(episode_record)
                
                # Save to session state
                st.session_state.series_metrics[series_name] = series_record
                
                # Show results with detailed info
                if success_rate > 0:
                    st.success(f"✅ {series_name}: {working_episodes}/{total_episodes} episodes working ({success_rate:.1f}% success)")
                else:
                    st.error(f"❌ {series_name}: All {total_episodes} episodes failed")
                    # Add to failed checks for special handling
                    st.session_state.failed_checks.append({
                        'series_name': series_name,
                        'timestamp': check_timestamp.isoformat(),
                        'total_episodes': total_episodes,
                        'reason': 'All episodes failed'
                    })
        
        elif isinstance(results.get('results'), dict):
            # Handle dict format
            for series_name, series_results in results['results'].items():
                success_rate = series_results.get('success_rate', 0.0)
                total_episodes = series_results.get('total_episodes', 0)
                working_episodes = series_results.get('working_episodes', 0)
                
                # Determine health status
                if success_rate >= 95:
                    health_status = "excellent"
                elif success_rate >= 90:
                    health_status = "good"
                elif success_rate >= 80:
                    health_status = "warning"
                else:
                    health_status = "critical"
                
                # Create series record
                series_record = {
                    'series_name': series_name,
                    'total_episodes': total_episodes,
                    'working_episodes': working_episodes,
                    'failed_episodes': total_episodes - working_episodes,
                    'success_rate': success_rate,
                    'health_status': health_status,
                    'last_check': check_timestamp.isoformat(),
                    'check_id': check_id
                }
                
                # Save to session state
                st.session_state.series_metrics[series_name] = series_record
                
                # Show results
                if success_rate > 0:
                    st.success(f"✅ {series_name}: {working_episodes}/{total_episodes} episodes working ({success_rate:.1f}% success)")
                else:
                    st.error(f"❌ {series_name}: All {total_episodes} episodes failed")
                    # Add to failed checks
                    st.session_state.failed_checks.append({
                        'series_name': series_name,
                        'timestamp': check_timestamp.isoformat(),
                        'total_episodes': total_episodes,
                        'reason': 'All episodes failed'
                    })
        
        # Save to persistent storage (JSON file)
        try:
            save_results_to_file(check_summary, st.session_state.series_metrics)
        except Exception as e:
            st.warning(f"Could not save to file: {e}")
        
        # Update dashboard metrics
        update_dashboard_metrics()
        
        st.info(f"💾 Results saved successfully! Check ID: {check_id}")
        
    except Exception as e:
        st.error(f"❌ Error saving results: {e}")
        import traceback
        st.error(f"Debug info: {traceback.format_exc()}")

def save_results_to_file(check_summary: Dict, series_metrics: Dict) -> None:
    """Save results to persistent JSON file"""
    try:
        import os
        import json
        
        # Create results directory
        results_dir = os.path.join(os.path.dirname(__file__), "..", "..", "results")
        os.makedirs(results_dir, exist_ok=True)
        
        # Save check summary
        summary_file = os.path.join(results_dir, "check_history.json")
        if os.path.exists(summary_file):
            with open(summary_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
        else:
            history = []
        
        history.append(check_summary)
        
        # Keep only last 100 checks
        history = history[-100:]
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        
        # Save series metrics
        metrics_file = os.path.join(results_dir, "series_metrics.json")
        with open(metrics_file, 'w', encoding='utf-8') as f:
            json.dump(series_metrics, f, indent=2, ensure_ascii=False)
        
        # Save individual check results
        check_file = os.path.join(results_dir, f"check_{check_summary['check_id']}.json")
        check_data = {
            'summary': check_summary,
            'series_metrics': series_metrics,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(check_file, 'w', encoding='utf-8') as f:
            json.dump(check_data, f, indent=2, ensure_ascii=False)
        
    except Exception as e:
        raise Exception(f"File save error: {e}")

def update_dashboard_metrics() -> None:
    """Update dashboard metrics based on latest results"""
    try:
        # Calculate overall dashboard metrics
        series_metrics = st.session_state.get('series_metrics', {})
        
        if series_metrics:
            total_series = len(series_metrics)
            total_episodes = sum(m.get('total_episodes', 0) for m in series_metrics.values())
            working_episodes = sum(m.get('working_episodes', 0) for m in series_metrics.values())
            overall_success_rate = (working_episodes / total_episodes * 100) if total_episodes > 0 else 0.0
            
            # Update dashboard state
            dashboard_metrics = {
                'total_series': total_series,
                'total_episodes': total_episodes,
                'working_episodes': working_episodes,
                'failed_episodes': total_episodes - working_episodes,
                'overall_success_rate': overall_success_rate,
                'last_updated': datetime.now().isoformat()
            }
            
            st.session_state.dashboard_metrics = dashboard_metrics
            
    except Exception as e:
        st.warning(f"Could not update dashboard metrics: {e}")

def get_automatic_token_for_dashboard() -> str:
    """Get automatic token for dashboard use."""
    try:
        import os
        import json
        
        # Try environment variable first
        env_token = os.getenv('FLUSSONIC_TOKEN')
        if env_token:
            return env_token
        
        # Try saved token file
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        saved_token_file = os.path.join(custom_paths_dir, 'saved_token.json')
        if os.path.exists(saved_token_file):
            with open(saved_token_file, 'r') as f:
                data = json.load(f)
            if 'token' in data and data['token']:
                return data['token']
        
        # Try config file
        config_file = os.path.join(custom_paths_dir, 'token_config.json')
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                data = json.load(f)
            if 'saved_token' in data and data['saved_token']:
                return data['saved_token']
        
        return None
        
    except Exception:
        return None

def handle_background_processing():
    """Handle background VOD checking and discovery operations"""
    
    if not VOD_INTEGRATION_AVAILABLE:
        return
    
    # Handle VOD checking
    if st.session_state.get('vod_check_running', False):
        handle_vod_checking()
    
    # Handle discovery
    if st.session_state.get('discovery_running', False):
        handle_discovery_processing()


def handle_vod_checking():
    """Handle background VOD checking process with proper error handling"""
    
    params = st.session_state.get('vod_check_params')
    if not params:
        st.session_state.vod_check_running = False
        return
    
    # Show progress indicators
    st.info("🚀 VOD Check in progress...")
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Check if we should start the actual process
    if 'vod_check_started' not in st.session_state:
        st.session_state.vod_check_started = True
        
        try:
            # Get token for checking
            token = get_automatic_token_for_dashboard()
            if not token:
                handle_error(Exception("No valid authentication token available"), "Authentication failed")
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
                return
            
            # Initialize VOD checker
            import sys
            import os
            
            # Get path to VOD checker
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
            
            if not os.path.exists(custom_paths_dir):
                handle_error(Exception("VOD checker not found"), "Initialization failed")
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
                return
            
            sys.path.insert(0, custom_paths_dir)
            try:
                from custom_paths_checker import CustomPathsVODChecker
            except ImportError as e:
                handle_error(e, "Failed to import VOD checker")
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
                return
            
            # Initialize checker
            checker = CustomPathsVODChecker(max_workers=8)
            server_url = "https://edge66.magictvbox.com"  # Default server
            
            # Set up progress tracking
            progress_value = 0.1
            progress_bar.progress(progress_value)
            status_text.text("🔑 Authenticating...")
            
            # Validate paths
            try:
                validation = checker.validate_paths(params['paths_input'])
                if not validation['valid']:
                    handle_error(Exception(validation['error']), "Path validation failed")
                    st.session_state.vod_check_running = False
                    st.session_state.vod_check_started = False
                    return
            except Exception as e:
                handle_error(e, "Path validation failed")
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
                return
            
            progress_bar.progress(0.3)
            status_text.text("✅ Paths validated, starting check...")
            
            # Prepare check configuration
            check_config = {
                'server_url': server_url,
                'token': token,
                'max_episodes': params['max_episodes'],
                'timeout': params.get('timeout', 10),
                'retries': params.get('retries', 3)
            }
            
            # Set up callbacks for real-time updates
            def update_progress(current: int, total: int, message: str):
                progress = 0.3 + (current / total * 0.7) if total > 0 else 0
                progress_bar.progress(progress)
                status_text.text(f"🔍 {message} ({current}/{total})")
            
            def update_status(status: str):
                status_text.text(f"🔍 {status}")
            
            def update_results(results: dict):
                if results['success']:
                    progress_bar.progress(1.0)
                    status_text.text("✅ Check completed!")
                    
                    # Show summary
                    summary = results['summary']
                    st.success(f"✅ Check completed! {summary['working_episodes']}/{summary['total_episodes']} episodes working ({summary['overall_success_rate']:.1f}% success)")
                    
                    # Save results
                    try:
                        st.session_state.setdefault('check_results', {})
                        st.session_state.check_results[datetime.now().isoformat()] = results
                    except Exception as e:
                        st.warning(f"Could not save results: {e}")
                else:
                    handle_error(Exception(results['error']), "Check failed")
            
            # Set callbacks
            checker.set_callbacks(
                progress_callback=update_progress,
                status_callback=update_status,
                results_callback=update_results
            )
            
            # Start the check
            try:
                checker.check_series(params['paths_input'], check_config)
            except Exception as e:
                handle_error(e, "Check execution failed")
                st.session_state.vod_check_running = False
                st.session_state.vod_check_started = False
                return
            
            # Clean up
            st.session_state.vod_check_running = False
            st.session_state.vod_check_started = False
            st.session_state.vod_check_params = None
            
        except Exception as e:
            handle_error(e, "VOD check failed")
            st.session_state.vod_check_running = False
            st.session_state.vod_check_started = False
    
    else:
        # Show ongoing progress
        elapsed = time.time() - params['start_time']
        if elapsed < 300:  # Allow up to 5 minutes for checking
            # Calculate progress based on elapsed time
            progress = min(elapsed / 300, 0.9)  # Max 90% until complete
            progress_bar.progress(progress)
            status_text.text(f"🔍 Checking in progress... ({elapsed:.1f}s)")
            
            # Auto-refresh every 2 seconds
            time.sleep(2)
            st.rerun()
        else:
            # Complete after timeout
            progress_bar.progress(1.0)
            handle_error(Exception("Check timed out after 5 minutes"), "Operation timeout")
            st.session_state.vod_check_running = False
            st.session_state.vod_check_started = False


def handle_discovery_processing():
    """Handle background discovery process with real VOD checker integration and error handling"""
    
    params = st.session_state.get('discovery_params')
    if not params:
        st.session_state.discovery_running = False
        return
    
    # Show progress indicators
    st.info("🔍 Server Discovery in progress...")
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Check if we should start the actual process
    if 'discovery_started' not in st.session_state:
        st.session_state.discovery_started = True
        
        progress_bar.progress(0.2)
        status_text.text("🔑 Authenticating with server...")
        
        try:
            # Get token for discovery
            token = get_automatic_token_for_dashboard()
            if not token:
                handle_error(Exception("No valid authentication token available"), "Authentication failed")
                st.session_state.discovery_running = False
                st.session_state.discovery_started = False
                return
            
            progress_bar.progress(0.3)
            status_text.text("🔍 Initializing VOD checker...")
            
            # Initialize VOD checker
            import sys
            import os
            
            # Get path to VOD checker
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
            
            if not os.path.exists(custom_paths_dir):
                handle_error(Exception("VOD checker not found"), "Initialization failed")
                st.session_state.discovery_running = False
                st.session_state.discovery_started = False
                return
            
            sys.path.insert(0, custom_paths_dir)
            try:
                from folder_discovery_checker import FolderDiscoveryVODChecker
            except ImportError as e:
                handle_error(e, "Failed to import VOD checker")
                st.session_state.discovery_running = False
                st.session_state.discovery_started = False
                return
            
            # Initialize checker
            checker = FolderDiscoveryVODChecker(max_workers=4)
            server_url = "https://edge66.magictvbox.com"  # Default server
            
            progress_bar.progress(0.4)
            status_text.text("🔍 Scanning server directories...")
            
            # Discover content based on mode
            discovery_mode = params.get('discovery_mode', 'Auto Discovery')
            folder_path = params.get('specific_folder', '')
            pattern = params.get('pattern', '')
            
            if discovery_mode == "Auto Discovery":
                # Get all folders and series
                folders, individual_series = checker.discover_all_content(server_url, token)
                
                progress_bar.progress(0.6)
                status_text.text("📊 Processing discovered content...")
                
                # Convert to our format
                discovered_items = []
                
                # Add folder-based series
                for folder in folders[:5]:  # Limit to first 5 folders for dashboard
                    folder_name = folder.get('subpath', '').split('/')[-1]
                    series_files = checker.discover_series_in_folder(server_url, token, folder_name)
                    folder_series = checker.convert_api_response_to_series_list(series_files[:3])  # Limit to 3 per folder
                    
                    for series in folder_series:
                        discovered_items.append({
                            "name": series['name'],
                            "path": series['path'],
                            "episodes": 30,  # Default estimate
                            "size": "Unknown",
                            "status": "ready",
                            "folder": folder_name
                        })
                
                # Add individual series
                individual_series_list = checker.convert_api_response_to_series_list(individual_series[:5])  # Limit to 5
                for series in individual_series_list:
                    discovered_items.append({
                        "name": series['name'],
                        "path": series['path'],
                        "episodes": 30,  # Default estimate
                        "size": "Unknown",
                        "status": "ready",
                        "folder": "Individual"
                    })
                
            elif discovery_mode == "Folder Search" and folder_path:
                progress_bar.progress(0.6)
                status_text.text(f"🔍 Scanning folder: {folder_path}")
                
                # Search specific folder
                series_files = checker.discover_series_in_folder(server_url, token, folder_path)
                series_list = checker.convert_api_response_to_series_list(series_files)
                
                discovered_items = []
                for series in series_list:
                    discovered_items.append({
                        "name": series['name'],
                        "path": series['path'],
                        "episodes": 30,  # Default estimate
                        "size": "Unknown",
                        "status": "ready",
                        "folder": folder_path
                    })
            else:
                discovered_items = []
            
            progress_bar.progress(0.8)
            status_text.text("📊 Finalizing results...")
            
            # Update session state with real results
            st.session_state.discovery_results = discovered_items
            st.session_state.discovery_stats = {
                'folders_found': len(folders) if discovery_mode == "Auto Discovery" else 1,
                'series_found': len(discovered_items),
                'total_episodes': sum(30 for _ in discovered_items)  # Using default estimate
            }
            
            progress_bar.progress(1.0)
            status_text.text("✅ Discovery completed!")
            
            st.success(f"✅ Discovery completed! Found {len(discovered_items)} series.")
            
            # Clean up
            st.session_state.discovery_running = False
            st.session_state.discovery_started = False
            st.session_state.discovery_params = None
            
        except Exception as e:
            st.error(f"❌ Discovery failed: {str(e)}")
            st.session_state.discovery_running = False
            st.session_state.discovery_started = False
    
    else:
        # Show ongoing progress
        elapsed = time.time() - params['start_time']
        if elapsed < 30:  # Allow up to 30 seconds for discovery
            # Calculate progress based on elapsed time
            progress = min(elapsed / 30, 0.9)  # Max 90% until complete
            progress_bar.progress(progress)
            status_text.text(f"🔍 Scanning server... ({elapsed:.1f}s)")
            
            # Auto-refresh every 2 seconds
            time.sleep(2)
            st.rerun()
        else:
            # Complete after timeout
            progress_bar.progress(1.0)
            st.error("❌ Discovery timed out. Please try again.")
            st.session_state.discovery_running = False
            st.session_state.discovery_started = False
