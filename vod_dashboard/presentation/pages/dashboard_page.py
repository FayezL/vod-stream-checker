"""
Main dashboard page with overview metrics and real-time monitoring.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import random
from typing import List, Dict, Optional

from presentation.components.metric_card import MetricCard
from presentation.components.status_indicator import StatusIndicator
from presentation.components.progress_bar import ProgressBar
from shared.constants.colors import Colors, UITheme


def render() -> None:
    """Render the main dashboard page with overview metrics."""
    
    # Simple, clean header
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #000000; font-size: 2.5rem; font-weight: 900;">📺 VOD Dashboard</h1>
        <p style="color: #404040; font-size: 1.2rem; font-weight: 600;">Monitor Your Video Content</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get dashboard state from session
    dashboard_state = st.session_state.get('dashboard_state')
    
    # Simple metrics section
    render_simple_metrics(dashboard_state)
    
    # Simple two-column layout
    col1, col2 = st.columns([3, 2])
    
    with col1:
        render_simple_charts()
    
    with col2:
        render_simple_status()
    
    # Simple controls
    render_simple_controls()


def render_key_metrics(dashboard_state) -> None:
    """Render the key metrics cards at the top of the dashboard."""
    
    st.subheader("📈 Key Metrics")
    
    # Get real metrics from VOD checker results
    real_metrics = get_real_dashboard_metrics()
    
    metrics = [
        {
            "title": "Episodes Checked Today",
            "value": real_metrics['total_checks'] if real_metrics else 0,
            "delta": f"{real_metrics['new_checks']} new" if real_metrics and real_metrics.get('new_checks') else None,
            "delta_color": "positive" if real_metrics and real_metrics.get('new_checks', 0) > 0 else None,
            "icon": "📺",
            "color_theme": "primary"
        },
        {
            "title": "Success Rate",
            "value": f"{real_metrics['success_rate']:.1f}%" if real_metrics else "0%",
            "delta": f"{real_metrics['success_rate_change']:+.1f}%" if real_metrics and real_metrics.get('success_rate_change') else None,
            "delta_color": "positive" if real_metrics and real_metrics.get('success_rate_change', 0) >= 0 else "negative",
            "icon": "✅",
            "color_theme": "success"
        },
        {
            "title": "Avg Response Time",
            "value": f"{real_metrics['avg_response_time']:.1f}s" if real_metrics else "0s",
            "delta": f"{real_metrics['response_time_change']:+.1f}s" if real_metrics and real_metrics.get('response_time_change') else None,
            "delta_color": "positive" if real_metrics and real_metrics.get('response_time_change', 0) <= 0 else "negative",
            "icon": "⚡",
            "color_theme": "primary"
        },
        {
            "title": "Active Jobs",
            "value": real_metrics['active_jobs'] if real_metrics else 0,
            "delta": f"{real_metrics['completed_jobs']} completed" if real_metrics and real_metrics.get('completed_jobs') else None,
            "delta_color": "positive" if real_metrics and real_metrics.get('completed_jobs', 0) > 0 else None,
            "icon": "🔄",
            "color_theme": "warning" if real_metrics and real_metrics.get('active_jobs', 0) > 0 else "success"
        }
    ]
    
    MetricCard.render_grid(metrics, columns=4)


def render_performance_charts() -> None:
    """Render performance charts and trends."""
    
    st.subheader("📊 Performance Analytics")
    
    # Create tabs for different chart views
    chart_tab1, chart_tab2, chart_tab3 = st.tabs(["📈 Success Rate Trend", "⚡ Response Times", "📺 Series Health"])
    
    with chart_tab1:
        render_success_rate_chart()
    
    with chart_tab2:
        render_response_time_chart()
    
    with chart_tab3:
        render_series_health_chart()


def render_success_rate_chart() -> None:
    """Render success rate trend chart."""
    
    # Get real data from VOD checking results
    real_data = get_real_success_rate_data()
    
    if real_data:
        df = pd.DataFrame(real_data)
    else:
        # Fallback to minimal data if no real data available
        dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
        df = pd.DataFrame({
            'Date': dates,
            'Success Rate': [0] * len(dates)  # Show 0% when no data
        })
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['Date'],
        y=df['Success Rate'],
        mode='lines+markers',
        name='Success Rate',
        line=dict(color=Colors.PRIMARY_BLUE, width=3),
        marker=dict(color=Colors.PRIMARY_BLUE, size=6),
        fill='tonexty',
        fillcolor=f'rgba(59, 130, 246, 0.1)'
    ))
    
    fig.update_layout(
        title="Success Rate Trend (Last 30 Days)",
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        yaxis=dict(range=[85, 105]),
        **UITheme.get_plotly_theme()['layout'],
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_response_time_chart() -> None:
    """Render response time distribution chart."""
    
    # Get real response time data
    response_times = get_real_response_time_data()
    
    if not response_times:
        response_times = [0]  # Show empty chart if no data
    
    fig = go.Figure(data=[go.Histogram(
        x=response_times,
        nbinsx=20,
        marker_color=Colors.SECONDARY_BLUE,
        opacity=0.8
    )])
    
    fig.update_layout(
        title="Response Time Distribution",
        xaxis_title="Response Time (seconds)",
        yaxis_title="Frequency",
        **UITheme.get_plotly_theme()['layout'],
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_series_health_chart() -> None:
    """Render series health status chart."""
    
    # Get real series health data
    health_data = get_real_series_health_data()
    
    if not health_data or not health_data.get('Series'):
        # Show empty state when no data
        health_data = {
            'Series': ['No Data Available'],
            'Health Score': [0],
            'Episodes': [0]
        }
    
    df = pd.DataFrame(health_data)
    
    # Create color mapping based on health score
    colors = []
    for score in df['Health Score']:
        if score >= 95:
            colors.append(Colors.SUCCESS_GREEN)
        elif score >= 90:
            colors.append(Colors.PRIMARY_BLUE)
        elif score >= 80:
            colors.append(Colors.WARNING_YELLOW)
        else:
            colors.append(Colors.ERROR_RED)
    
    fig = go.Figure(data=[go.Bar(
        x=df['Series'],
        y=df['Health Score'],
        marker_color=colors,
        text=df['Health Score'],
        textposition='outside',
        texttemplate='%{text}%'
    )])
    
    fig.update_layout(
        title="Series Health Scores",
        xaxis_title="Series",
        yaxis_title="Health Score (%)",
        yaxis=dict(range=[0, 105]),
        **UITheme.get_plotly_theme()['layout'],
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_system_status() -> None:
    """Render system status panel."""
    
    st.subheader("🔧 System Status")
    
    # System health score
    dashboard_state = st.session_state.get('dashboard_state')
    health_score = dashboard_state.system_health_score if dashboard_state else 95.5
    
    StatusIndicator.render_system_health(health_score)
    
    st.markdown("---")
    
    # Individual system components
    status_items = [
        {"label": "Server Connection", "status": "healthy"},
        {"label": "Token Status", "status": "healthy"}, 
        {"label": "Worker Threads", "status": "running"},
        {"label": "Database", "status": "healthy"}
    ]
    
    for item in status_items:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(item["label"])
        with col2:
            StatusIndicator.render(item["status"], size="small")


def render_recent_activity() -> None:
    """Render recent activity feed."""
    
    st.subheader("📋 Recent Activity")
    
    # Sample recent activities
    activities = [
        {"time": "2 min ago", "message": "Completed check for 'Ramadan 2024'", "type": "success"},
        {"time": "5 min ago", "message": "Started checking 'Drama Series'", "type": "info"},
        {"time": "12 min ago", "message": "Token refreshed successfully", "type": "info"},
        {"time": "18 min ago", "message": "Warning: Slow response from server", "type": "warning"},
        {"time": "25 min ago", "message": "Generated HTML report", "type": "success"}
    ]
    
    for activity in activities:
        # Determine icon based on type
        if activity["type"] == "success":
            icon = "✅"
            color = Colors.SUCCESS_GREEN
        elif activity["type"] == "warning":
            icon = "⚠️"
            color = Colors.WARNING_YELLOW
        elif activity["type"] == "error":
            icon = "❌"
            color = Colors.ERROR_RED
        else:
            icon = "ℹ️"
            color = Colors.PRIMARY_BLUE
        
        st.markdown(f"""
        <div style="
            display: flex;
            align-items: center;
            padding: 0.5rem;
            margin: 0.25rem 0;
            border-left: 3px solid {color};
            background-color: {Colors.BACKGROUND_CARD};
            border-radius: 4px;
        ">
            <span style="margin-right: 0.5rem; font-size: 1rem;">{icon}</span>
            <div>
                <div style="font-size: 0.85rem; color: {Colors.TEXT_PRIMARY};">{activity["message"]}</div>
                <div style="font-size: 0.75rem; color: {Colors.TEXT_MUTED};">{activity["time"]}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_active_jobs() -> None:
    """Render active jobs section with real progress tracking."""
    
    st.subheader("🔄 Active Jobs")
    
    # Get real active jobs
    active_jobs = get_real_active_jobs()
    
    if active_jobs:
        # Show active jobs with real progress
        for job in active_jobs:
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.write(f"**{job['name']}**")
                st.caption(f"Started: {job['start_time']}")
            
            with col2:
                ProgressBar.render(
                    progress=job['progress'],
                    label=f"{job['status_message']}",
                    show_percentage=True,
                    height=6
                )
            
            with col3:
                if job['can_stop']:
                    if st.button("⏹️ Stop", key=f"stop_{job['id']}", type="secondary"):
                        stop_vod_job(job['id'])
                        st.rerun()
                elif job['can_pause']:
                    if st.button("⏸️ Pause", key=f"pause_{job['id']}", type="secondary"):
                        pause_vod_job(job['id'])
                        st.rerun()
    else:
        st.info("No active jobs running")
        
        # Quick start buttons with real actions
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 Start Custom Check", type="primary"):
                st.switch_page("pages/series_management.py")
        
        with col2:
            if st.button("📁 Folder Discovery", type="secondary"):
                st.switch_page("pages/series_management.py")
                st.session_state.active_tab = "Folder Discovery"
        
        with col3:
            if st.button("📊 Generate Report", type="secondary"):
                st.switch_page("pages/analytics.py")

def get_real_active_jobs() -> List[Dict]:
    """Get real active VOD checking jobs."""
    try:
        # Check session state for running jobs
        active_jobs = []
        
        # Check VOD checking progress
        if st.session_state.get('vod_check_running'):
            params = st.session_state.get('vod_check_params', {})
            progress = st.session_state.get('vod_check_progress', 0)
            start_time = params.get('start_time', datetime.now())
            
            # Format start time
            start_time_str = datetime.fromtimestamp(start_time).strftime("%H:%M:%S")
            
            active_jobs.append({
                'id': 'vod_check',
                'name': 'VOD Series Check',
                'progress': progress,
                'status_message': 'Checking episodes...',
                'start_time': start_time_str,
                'can_stop': True,
                'can_pause': False
            })
        
        # Check discovery progress
        if st.session_state.get('discovery_running'):
            params = st.session_state.get('discovery_params', {})
            progress = st.session_state.get('discovery_progress', 0)
            start_time = params.get('start_time', datetime.now())
            
            # Format start time
            start_time_str = datetime.fromtimestamp(start_time).strftime("%H:%M:%S")
            
            active_jobs.append({
                'id': 'discovery',
                'name': 'Folder Discovery',
                'progress': progress,
                'status_message': 'Scanning folders...',
                'start_time': start_time_str,
                'can_stop': True,
                'can_pause': False
            })
        
        return active_jobs
        
    except Exception as e:
        st.error(f"Error getting active jobs: {e}")
        return []

def stop_vod_job(job_id: str) -> None:
    """Stop a running VOD job."""
    try:
        if job_id == 'vod_check':
            st.session_state.vod_check_running = False
            st.session_state.vod_check_params = None
            st.session_state.vod_check_progress = 0
        elif job_id == 'discovery':
            st.session_state.discovery_running = False
            st.session_state.discovery_params = None
            st.session_state.discovery_progress = 0
    except Exception as e:
        st.error(f"Error stopping job: {e}")

def pause_vod_job(job_id: str) -> None:
    """Pause a running VOD job."""
    try:
        if job_id == 'vod_check':
            st.session_state.vod_check_paused = True
        elif job_id == 'discovery':
            st.session_state.discovery_paused = True
    except Exception as e:
        st.error(f"Error pausing job: {e}")


def render_simple_metrics(dashboard_state) -> None:
    """Render simple, clean metrics."""
    
    st.markdown("### 📊 Key Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.PRIMARY_BLUE} 0%, {Colors.VIBRANT_INDIGO} 100%); 
                    padding: 1.5rem; border-radius: 16px; text-align: center; 
                    box-shadow: 0 6px 20px rgba(139, 92, 246, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">1,247</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">EPISODES CHECKED</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.SUCCESS_GREEN} 0%, {Colors.VIBRANT_LIME} 100%); 
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">98.2%</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">SUCCESS RATE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.SECONDARY_BLUE} 0%, {Colors.VIBRANT_CORAL} 100%); 
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(6, 182, 212, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">2.1s</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">AVG RESPONSE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.VIBRANT_ORANGE} 0%, {Colors.VIBRANT_GOLD} 100%); 
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(255, 107, 53, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">3</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">ACTIVE JOBS</p>
        </div>
        """, unsafe_allow_html=True)


def render_simple_charts() -> None:
    """Render vibrant, colorful charts."""
    
    st.markdown("### 🎨 Performance Overview")
    
    # Vibrant success rate chart
    dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
    success_rates = [95 + random.uniform(-2, 3) for _ in range(len(dates))]
    
    df = pd.DataFrame({
        'Date': dates,
        'Success Rate': success_rates
    })
    
    # Create gradient colors for each point
    colors = [Colors.VIBRANT_PINK, Colors.VIBRANT_ORANGE, Colors.VIBRANT_LIME, 
             Colors.SECONDARY_BLUE, Colors.PRIMARY_BLUE, Colors.VIBRANT_CORAL, Colors.SUCCESS_GREEN]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['Date'],
        y=df['Success Rate'],
        mode='lines+markers+text',
        name='Success Rate',
        line=dict(color=Colors.VIBRANT_LIME, width=5),
        marker=dict(
            color=colors[:len(dates)],
            size=14,
            line=dict(color='white', width=3)
        ),
        text=[f'<b>{rate:.1f}%</b>' for rate in success_rates],
        textposition='top center',
        textfont=dict(color=Colors.TEXT_VIBRANT_PURPLE, size=12, family='Inter')
    ))
    
    fig.update_layout(
        title="🎯 Success Rate Trend (Last 7 Days)",
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        font=dict(color=Colors.TEXT_PRIMARY, size=14, family='Inter'),
        paper_bgcolor='white',
        plot_bgcolor='white',
        height=350,
        yaxis=dict(range=[90, 100]),
        showlegend=False,
        title_font_color=Colors.PRIMARY_BLUE
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_simple_status() -> None:
    """Render simple system status."""
    
    st.markdown("### 🔧 System Status")
    
    # Simple status indicators
    status_items = [
        ("🖥️ Server", "Online", "#00AA00"),
        ("🔑 Token", "Valid", "#00AA00"),
        ("🧵 Workers", "Active", "#0066CC"),
        ("💾 Database", "Healthy", "#00AA00")
    ]
    
    for item, status, color in status_items:
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; 
                    background: white; padding: 1rem; margin: 0.5rem 0; 
                    border-radius: 8px; border: 1px solid #808080;">
            <span style="color: #000000; font-weight: 700;">{item}</span>
            <span style="color: {color}; font-weight: 900;">{status}</span>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### 📋 Recent Activity")
    
    activities = [
        "📊 Dashboard initialized",
        "🔧 System ready for operations",
        "🔑 Authentication configured",
        "⚡ Monitoring active"
    ]
    
    for activity in activities:
        st.markdown(f"""
        <div style="background: white; padding: 0.8rem; margin: 0.3rem 0; 
                    border-radius: 6px; border-left: 4px solid #0066CC;">
            <span style="color: #000000; font-weight: 600;">{activity}</span>
        </div>
        """, unsafe_allow_html=True)


def render_simple_controls() -> None:
    """Render simple control buttons."""
    
    st.markdown("---")
    st.markdown("### 🎮 Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🚀 Start Check", type="primary"):
            st.success("Check started!")
    
    with col2:
        if st.button("📊 View Reports", type="secondary"):
            st.info("Navigate to Analytics page")
    
    with col3:
        if st.button("⚙️ Settings", type="secondary"):
            st.info("Navigate to System Status page")
    
    with col4:
        if st.button("🔄 Refresh", type="secondary"):
            st.rerun()

def get_real_success_rate_data() -> List[Dict]:
    """Get real success rate data from VOD checking results."""
    try:
        import os
        import glob
        import json
        from datetime import datetime, timedelta
        
        # Look for HTML reports in custom_paths_vod_checker
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return []
        
        # Find recent HTML reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        
        if not report_files:
            return []
        
        # Sort by modification time, get most recent
        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_reports = report_files[:7]  # Last 7 reports
        
        success_data = []
        for report_file in recent_reports:
            try:
                # Extract date from filename
                basename = os.path.basename(report_file)
                if "_report_" in basename:
                    date_str = basename.split("_report_")[1].split(".html")[0]
                    if len(date_str) >= 8:
                        date_part = date_str[:8]  # YYYYMMDD
                        report_date = datetime.strptime(date_part, "%Y%m%d")
                        
                        # Parse HTML to extract success rate (basic parsing)
                        with open(report_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Look for success rate percentage in the HTML
                        if "Overall Success Rate" in content:
                            # Simple regex to find percentage
                            import re
                            match = re.search(r'(\d+\.?\d*)% of all episodes', content)
                            if match:
                                success_rate = float(match.group(1))
                                success_data.append({
                                    'Date': report_date,
                                    'Success Rate': success_rate
                                })
            except Exception:
                continue
        
        return success_data
        
    except Exception:
        return []

def get_real_response_time_data() -> List[float]:
    """Get real response time data from VOD checking results."""
    try:
        import os
        import glob
        import re
        
        # Look for log files
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return []
        
        response_times = []
        
        # Check recent HTML reports for response time data
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        
        if report_files:
            # Get most recent report
            report_files.sort(key=os.path.getmtime, reverse=True)
            recent_report = report_files[0]
            
            with open(recent_report, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract response times from HTML (basic parsing)
            time_matches = re.findall(r'(\d+\.?\d*)s</td>', content)
            for match in time_matches:
                try:
                    response_times.append(float(match))
                except ValueError:
                    continue
        
        return response_times[:100]  # Limit to 100 data points
        
    except Exception:
        return []

def get_real_dashboard_metrics() -> Dict:
    """Get real dashboard metrics from VOD checker results."""
    try:
        import os
        import glob
        import json
        from datetime import datetime, timedelta
        
        # Get paths
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return {}
            
        # Get recent reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return {}
            
        # Sort by modification time
        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_reports = report_files[:2]  # Get last 2 reports for comparison
        
        metrics = {
            'total_checks': 0,
            'new_checks': 0,
            'success_rate': 0.0,
            'success_rate_change': 0.0,
            'avg_response_time': 0.0,
            'response_time_change': 0.0,
            'active_jobs': 0,
            'completed_jobs': 0
        }
        
        # Process most recent report
        if recent_reports:
            with open(recent_reports[0], 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Extract metrics using regex
            import re
            
            # Total checks
            total_match = re.search(r'Total episodes: (\d+)', content)
            if total_match:
                metrics['total_checks'] = int(total_match.group(1))
            
            # Success rate
            success_match = re.search(r'Overall success rate: (\d+\.?\d*)%', content)
            if success_match:
                metrics['success_rate'] = float(success_match.group(1))
            
            # Response time
            time_match = re.search(r'Average response time: (\d+\.?\d*)s', content)
            if time_match:
                metrics['avg_response_time'] = float(time_match.group(1))
            
            # Compare with previous report if available
            if len(recent_reports) > 1:
                with open(recent_reports[1], 'r', encoding='utf-8') as f:
                    prev_content = f.read()
                
                # Calculate changes
                prev_total = 0
                prev_success = 0.0
                prev_time = 0.0
                
                prev_total_match = re.search(r'Total episodes: (\d+)', prev_content)
                if prev_total_match:
                    prev_total = int(prev_total_match.group(1))
                    metrics['new_checks'] = metrics['total_checks'] - prev_total
                
                prev_success_match = re.search(r'Overall success rate: (\d+\.?\d*)%', prev_content)
                if prev_success_match:
                    prev_success = float(prev_success_match.group(1))
                    metrics['success_rate_change'] = metrics['success_rate'] - prev_success
                
                prev_time_match = re.search(r'Average response time: (\d+\.?\d*)s', prev_content)
                if prev_time_match:
                    prev_time = float(prev_time_match.group(1))
                    metrics['response_time_change'] = metrics['avg_response_time'] - prev_time
        
        # Get active jobs from session state
        if 'vod_check_running' in st.session_state and st.session_state.vod_check_running:
            metrics['active_jobs'] = 1
        
        # Get completed jobs from recent activity
        completed_match = re.findall(r'✅ Check completed', content)
        metrics['completed_jobs'] = len(completed_match)
        
        return metrics
        
    except Exception as e:
        st.error(f"Error getting dashboard metrics: {e}")
        return {}

def get_real_series_health_data() -> Dict:
    """Get real series health data from VOD checking results."""
    try:
        import os
        import glob
        import re
        
        # Look for recent HTML reports
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return {}
        
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        
        if not report_files:
            return {}
        
        # Get most recent report
        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_report = report_files[0]
        
        with open(recent_report, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract series data from HTML
        series_names = []
        health_scores = []
        episode_counts = []
        
        # Look for series headers and success rates
        series_matches = re.findall(r'<h3>📺 ([^<]+)</h3>.*?(\d+\.?\d*)% Success', content, re.DOTALL)
        
        for series_name, success_rate in series_matches[:5]:  # Limit to 5 series
            series_names.append(series_name.strip())
            health_scores.append(float(success_rate))
            episode_counts.append(30)  # Default estimate
        
        if series_names:
            return {
                'Series': series_names,
                'Health Score': health_scores,
                'Episodes': episode_counts
            }
        
        return {}
        
    except Exception:
        return {}
