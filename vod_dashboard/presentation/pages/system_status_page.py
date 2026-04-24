"""
System Status page for monitoring system health and configuration.
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

from presentation.components.metric_card import MetricCard
from presentation.components.status_indicator import StatusIndicator
from presentation.components.progress_bar import ProgressBar
from shared.constants.colors import Colors, UITheme


def render() -> None:
    """Render the system status page."""
    
    st.title("🔧 System Status")
    st.markdown("Monitor system health, configuration, and operational status.")
    
    # Create tabs for different system views
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔧 System Health",
        "🔑 Token Management", 
        "📝 Logs",
        "⚙️ Settings"
    ])
    
    with tab1:
        render_system_health()
    
    with tab2:
        render_token_management()
    
    with tab3:
        render_logs()
    
    with tab4:
        render_settings()


def render_system_health() -> None:
    """Render system health monitoring."""
    
    st.subheader("🔧 System Health Overview")
    
    # Overall health score
    dashboard_state = st.session_state.get('dashboard_state')
    health_score = dashboard_state.system_health_score if dashboard_state else 95.5
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        ProgressBar.render_circular_progress(
            progress=health_score,
            size=150,
            label=f"System Health\n{health_score:.1f}%",
            color=Colors.SUCCESS_GREEN if health_score >= 90 else Colors.WARNING_YELLOW if health_score >= 70 else Colors.ERROR_RED
        )
    
    # System components status
    st.markdown("### Component Status")
    
    components = [
        {
            "name": "🖥️ Server Connection",
            "status": "healthy",
            "details": "edge66.magictvbox.com - Response: 45ms",
            "uptime": "99.9%"
        },
        {
            "name": "🔑 Authentication",
            "status": "healthy", 
            "details": "Token valid - Expires in 2h 15m",
            "uptime": "100%"
        },
        {
            "name": "🧵 Worker Threads",
            "status": "running",
            "details": "8/10 threads active",
            "uptime": "99.8%"
        },
        {
            "name": "💾 Database",
            "status": "healthy",
            "details": "SQLite - 2.3MB used",
            "uptime": "100%"
        },
        {
            "name": "📊 Monitoring",
            "status": "healthy",
            "details": "All metrics collecting",
            "uptime": "99.7%"
        }
    ]
    
    for component in components:
        with st.expander(f"{component['name']} - {component['status'].title()}", expanded=False):
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                StatusIndicator.render(component['status'], size="large")
            
            with col2:
                st.write(f"**Details:** {component['details']}")
                st.write(f"**Uptime:** {component['uptime']}")
            
            with col3:
                if st.button("🔄 Restart", key=f"restart_{component['name']}", type="secondary"):
                    st.info(f"Restarting {component['name']}...")
    
    # System metrics
    st.markdown("### System Metrics")
    
    metrics = [
        {
            "title": "CPU Usage",
            "value": "23%",
            "icon": "💻",
            "color_theme": "success"
        },
        {
            "title": "Memory Usage", 
            "value": "456 MB",
            "icon": "🧠",
            "color_theme": "primary"
        },
        {
            "title": "Disk Usage",
            "value": "2.3 GB",
            "icon": "💾",
            "color_theme": "primary"
        },
        {
            "title": "Network I/O",
            "value": "1.2 MB/s",
            "icon": "🌐",
            "color_theme": "success"
        }
    ]
    
    MetricCard.render_grid(metrics, columns=4)
    
    # Performance graph
    st.markdown("### System Performance (Last 24 Hours)")
    
    render_system_performance_chart()


def render_system_performance_chart() -> None:
    """Render system performance chart."""
    
    # Generate sample performance data
    hours = list(range(24))
    cpu_usage = [15 + random.uniform(-5, 15) for _ in range(24)]
    memory_usage = [400 + random.uniform(-50, 100) for _ in range(24)]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=hours,
        y=cpu_usage,
        mode='lines+markers',
        name='CPU Usage (%)',
        line=dict(color=Colors.PRIMARY_BLUE, width=2),
        yaxis='y'
    ))
    
    fig.add_trace(go.Scatter(
        x=hours,
        y=memory_usage,
        mode='lines+markers',
        name='Memory Usage (MB)',
        line=dict(color=Colors.SECONDARY_BLUE, width=2),
        yaxis='y2'
    ))
    
    fig.update_layout(
        xaxis_title="Hour of Day",
        yaxis=dict(
            title="CPU Usage (%)",
            side="left",
            range=[0, 100]
        ),
        yaxis2=dict(
            title="Memory Usage (MB)",
            side="right",
            overlaying="y",
            range=[0, 1000]
        ),
        font=dict(color="#000000", size=14),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_token_management() -> None:
    """Render token management interface."""
    
    st.subheader("🔑 Token Management")
    
    # Current token status
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Current Token Status")
        
        # Token info card
        token_info = """
        <div class="metric-card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div class="metric-label">Token Status</div>
                    <div style="color: #10B981; font-weight: 600; font-size: 1.1rem;">✅ Valid</div>
                </div>
                <div style="text-align: right;">
                    <div class="metric-label">Expires In</div>
                    <div style="color: #F59E0B; font-weight: 600; font-size: 1.1rem;">2h 15m</div>
                </div>
            </div>
            <div style="margin-top: 1rem;">
                <div class="metric-label">Last Refreshed</div>
                <div style="color: #6B7280;">45 minutes ago</div>
            </div>
        </div>
        """
        
        st.markdown(token_info, unsafe_allow_html=True)
        
        # Token actions
        col1_1, col1_2 = st.columns(2)
        
        with col1_1:
            if st.button("🔄 Refresh Token", type="primary"):
                with st.spinner("Refreshing token..."):
                    import time
                    time.sleep(1)
                    st.success("Token refreshed successfully!")
        
        with col1_2:
            if st.button("🔍 View Details", type="secondary"):
                st.info("Token details displayed below")
    
    with col2:
        st.markdown("#### Token Configuration")
        
        # Configuration form
        with st.form("token_config"):
            server_url = st.text_input(
                "Server URL",
                value="https://edge66.magictvbox.com",
                help="Base URL for token authentication"
            )
            
            username = st.text_input(
                "Username",
                value="peter",
                help="Username for authentication"
            )
            
            password = st.text_input(
                "Password",
                type="password",
                help="Password for authentication"
            )
            
            auto_refresh = st.checkbox(
                "Auto Refresh",
                value=True,
                help="Automatically refresh token before expiry"
            )
            
            refresh_margin = st.number_input(
                "Refresh Margin (minutes)",
                min_value=5,
                max_value=60,
                value=15,
                help="Refresh token this many minutes before expiry"
            )
            
            if st.form_submit_button("💾 Save Configuration", type="primary"):
                st.success("Token configuration saved!")
    
    # Token history
    st.markdown("#### Token History")
    
    token_history = [
        {"timestamp": "2024-09-19 14:30:15", "action": "Token Refreshed", "status": "Success", "duration": "234ms"},
        {"timestamp": "2024-09-19 12:15:42", "action": "Token Refreshed", "status": "Success", "duration": "187ms"},
        {"timestamp": "2024-09-19 10:00:28", "action": "Token Refreshed", "status": "Success", "duration": "203ms"},
        {"timestamp": "2024-09-19 07:45:11", "action": "Token Refreshed", "status": "Success", "duration": "156ms"},
        {"timestamp": "2024-09-19 05:30:05", "action": "Token Refresh Failed", "status": "Error", "duration": "5000ms"}
    ]
    
    for entry in token_history:
        col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
        
        with col1:
            st.write(entry["timestamp"])
        
        with col2:
            st.write(entry["action"])
        
        with col3:
            if entry["status"] == "Success":
                StatusIndicator.render("healthy", "Success", size="small")
            else:
                StatusIndicator.render("error", "Error", size="small")
        
        with col4:
            st.caption(entry["duration"])


def render_logs() -> None:
    """Render system logs interface."""
    
    st.subheader("📝 System Logs")
    
    # Log controls
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        log_level = st.selectbox(
            "Log Level",
            options=["ALL", "ERROR", "WARNING", "INFO", "DEBUG"],
            index=0
        )
    
    with col2:
        log_source = st.selectbox(
            "Source",
            options=["ALL", "VOD Checker", "Token Manager", "Database", "System"],
            index=0
        )
    
    with col3:
        auto_refresh = st.checkbox("Auto Refresh", value=True)
    
    with col4:
        if st.button("🔄 Refresh Logs", type="secondary"):
            st.rerun()
    
    # Log viewer
    st.markdown("#### Live Log Stream")
    
    # Sample log entries
    log_entries = [
        {
            "timestamp": "2024-09-19 14:35:22",
            "level": "INFO",
            "source": "VOD Checker",
            "message": "Started checking series: Ramadan 2024 - Al Atawla"
        },
        {
            "timestamp": "2024-09-19 14:35:18",
            "level": "INFO",
            "source": "Token Manager", 
            "message": "Token refreshed successfully"
        },
        {
            "timestamp": "2024-09-19 14:34:55",
            "level": "WARNING",
            "source": "VOD Checker",
            "message": "Slow response from server: 5.2s response time"
        },
        {
            "timestamp": "2024-09-19 14:34:42",
            "level": "ERROR",
            "source": "VOD Checker",
            "message": "Episode check failed: series/drama/episode_15.m3u8 - Connection timeout"
        },
        {
            "timestamp": "2024-09-19 14:34:38",
            "level": "INFO",
            "source": "System",
            "message": "Dashboard page loaded by user"
        }
    ]
    
    # Log container with scrolling
    log_container = st.container()
    
    with log_container:
        for entry in log_entries:
            # Determine color based on log level
            if entry["level"] == "ERROR":
                level_color = Colors.ERROR_RED
                bg_color = "rgba(239, 68, 68, 0.1)"
            elif entry["level"] == "WARNING":
                level_color = Colors.WARNING_YELLOW
                bg_color = "rgba(245, 158, 11, 0.1)"
            elif entry["level"] == "INFO":
                level_color = Colors.PRIMARY_BLUE
                bg_color = "rgba(59, 130, 246, 0.05)"
            else:  # DEBUG
                level_color = Colors.GRAY_500
                bg_color = "rgba(107, 114, 128, 0.05)"
            
            log_html = f"""
            <div style="
                padding: 0.75rem;
                margin: 0.25rem 0;
                background-color: {bg_color};
                border-left: 3px solid {level_color};
                border-radius: 4px;
                font-family: 'Monaco', 'Menlo', monospace;
                font-size: 0.85rem;
            ">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: {Colors.TEXT_MUTED};">{entry["timestamp"]}</span>
                    <span style="
                        background-color: {level_color};
                        color: white;
                        padding: 0.2rem 0.5rem;
                        border-radius: 12px;
                        font-size: 0.7rem;
                        font-weight: 600;
                    ">{entry["level"]}</span>
                </div>
                <div style="margin: 0.5rem 0;">
                    <strong style="color: {level_color};">[{entry["source"]}]</strong>
                    <span style="color: {Colors.TEXT_PRIMARY};">{entry["message"]}</span>
                </div>
            </div>
            """
            
            st.markdown(log_html, unsafe_allow_html=True)
    
    # Log export
    st.markdown("#### Log Export")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📤 Export Logs", type="primary"):
            st.info("Exporting logs to file...")
    
    with col2:
        if st.button("🗑️ Clear Logs", type="secondary"):
            st.warning("This will clear all log entries!")
    
    with col3:
        if st.button("📧 Email Logs", type="secondary"):
            st.info("Logs will be emailed to admin")


def render_settings() -> None:
    """Render system settings interface."""
    
    st.subheader("⚙️ System Settings")
    
    # Settings categories
    settings_tab1, settings_tab2, settings_tab3 = st.tabs([
        "🔧 General Settings",
        "🎨 UI Preferences", 
        "📊 Monitoring Settings"
    ])
    
    with settings_tab1:
        render_general_settings()
    
    with settings_tab2:
        render_ui_preferences()
    
    with settings_tab3:
        render_monitoring_settings()


def render_general_settings() -> None:
    """Render general system settings."""
    
    st.markdown("#### General Configuration")
    
    with st.form("general_settings"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**System Settings**")
            
            max_workers = st.number_input(
                "Max Worker Threads",
                min_value=1,
                max_value=50,
                value=10,
                help="Maximum number of parallel checking threads"
            )
            
            request_timeout = st.number_input(
                "Request Timeout (seconds)",
                min_value=5,
                max_value=300,
                value=30,
                help="Timeout for HTTP requests"
            )
            
            retry_attempts = st.number_input(
                "Max Retry Attempts",
                min_value=0,
                max_value=10,
                value=3,
                help="Maximum number of retry attempts for failed requests"
            )
        
        with col2:
            st.markdown("**Data Retention**")
            
            log_retention_days = st.number_input(
                "Log Retention (days)",
                min_value=1,
                max_value=365,
                value=30,
                help="Number of days to keep log entries"
            )
            
            result_retention_days = st.number_input(
                "Result Retention (days)",
                min_value=1,
                max_value=365,
                value=90,
                help="Number of days to keep check results"
            )
            
            cleanup_frequency = st.selectbox(
                "Cleanup Frequency",
                options=["Daily", "Weekly", "Monthly"],
                index=1,
                help="How often to run data cleanup"
            )
        
        if st.form_submit_button("💾 Save General Settings", type="primary"):
            st.success("General settings saved successfully!")


def render_ui_preferences() -> None:
    """Render UI preference settings."""
    
    st.markdown("#### User Interface Preferences")
    
    with st.form("ui_preferences"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Display Settings**")
            
            theme = st.selectbox(
                "Color Theme",
                options=["Professional Blue", "Dark Mode", "Light Mode", "High Contrast"],
                index=0,
                help="Choose the dashboard color theme"
            )
            
            default_refresh_interval = st.selectbox(
                "Default Refresh Interval",
                options=[5, 10, 30, 60],
                index=1,
                format_func=lambda x: f"{x} seconds",
                help="Default auto-refresh interval for dashboard"
            )
            
            items_per_page = st.number_input(
                "Items per Page",
                min_value=10,
                max_value=100,
                value=25,
                help="Number of items to show per page in tables"
            )
        
        with col2:
            st.markdown("**Notification Settings**")
            
            show_notifications = st.checkbox(
                "Show Notifications",
                value=True,
                help="Display system notifications"
            )
            
            notification_duration = st.number_input(
                "Notification Duration (seconds)",
                min_value=1,
                max_value=30,
                value=5,
                help="How long to show notifications"
            )
            
            sound_notifications = st.checkbox(
                "Sound Notifications",
                value=False,
                help="Play sound for important notifications"
            )
        
        if st.form_submit_button("💾 Save UI Preferences", type="primary"):
            st.success("UI preferences saved successfully!")


def render_monitoring_settings() -> None:
    """Render monitoring configuration settings."""
    
    st.markdown("#### Monitoring Configuration")
    
    with st.form("monitoring_settings"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Performance Monitoring**")
            
            enable_performance_monitoring = st.checkbox(
                "Enable Performance Monitoring",
                value=True,
                help="Monitor system performance metrics"
            )
            
            performance_sample_interval = st.number_input(
                "Sample Interval (seconds)",
                min_value=1,
                max_value=300,
                value=10,
                help="How often to collect performance metrics"
            )
            
            alert_cpu_threshold = st.number_input(
                "CPU Alert Threshold (%)",
                min_value=50,
                max_value=100,
                value=80,
                help="CPU usage threshold for alerts"
            )
        
        with col2:
            st.markdown("**Health Monitoring**")
            
            health_check_interval = st.number_input(
                "Health Check Interval (minutes)",
                min_value=1,
                max_value=60,
                value=5,
                help="How often to perform system health checks"
            )
            
            alert_response_time = st.number_input(
                "Response Time Alert (seconds)",
                min_value=1,
                max_value=30,
                value=10,
                help="Response time threshold for alerts"
            )
            
            alert_error_rate = st.number_input(
                "Error Rate Alert (%)",
                min_value=1,
                max_value=50,
                value=10,
                help="Error rate threshold for alerts"
            )
        
        if st.form_submit_button("💾 Save Monitoring Settings", type="primary"):
            st.success("Monitoring settings saved successfully!")
    
    # System actions
    st.markdown("#### System Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🔄 Restart System", type="secondary"):
            st.warning("System restart initiated...")
    
    with col2:
        if st.button("🧹 Clean Database", type="secondary"):
            st.info("Database cleanup started...")
    
    with col3:
        if st.button("📊 Reset Metrics", type="secondary"):
            st.info("Metrics reset completed")
    
    with col4:
        if st.button("🔧 Run Diagnostics", type="primary"):
            st.success("System diagnostics completed successfully!")
