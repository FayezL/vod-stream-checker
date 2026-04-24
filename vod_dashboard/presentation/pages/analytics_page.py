"""
Clean and simple Analytics page for VOD Dashboard.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
import random
from typing import List, Dict, Optional
from shared.constants.colors import Colors


def render() -> None:
    """Render the clean analytics page."""
    
    # Initialize session state
    if 'reports' not in st.session_state:
        st.session_state.reports = []
    
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #000000; font-size: 2.5rem; font-weight: 900;">📊 Analytics & Reports</h1>
        <p style="color: #404040; font-size: 1.2rem; font-weight: 600;">Detailed analytics and reporting</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Simple time period selector
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        time_period = st.selectbox(
            "Time Period",
            options=["Last 7 days", "Last 30 days", "Last 3 months"],
            index=1
        )
    
    with col2:
        if st.button("🔄 Refresh Data", type="secondary"):
            st.success("Data refreshed!")
    
    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["📈 Performance", "📺 Series Analysis", "📄 Reports"])
    
    with tab1:
        render_performance_analytics()
    
    with tab2:
        render_series_analysis()
    
    with tab3:
        render_reports_section()


def render_performance_analytics() -> None:
    """Render clean performance analytics with real data."""
    
    st.markdown("### 📈 Performance Overview")
    
    # Get real metrics
    metrics = get_real_analytics_metrics()
    
    # Key metrics with beautiful styling
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); 
                    padding: 2rem; border-radius: 16px; border: 2px solid {Colors.PRIMARY_BLUE}; 
                    text-align: center; box-shadow: 0 4px 12px rgba(0,102,204,0.15);
                    transition: transform 0.2s ease;">
            <h2 style="color: {Colors.PRIMARY_BLUE}; font-size: 3rem; margin: 0; font-weight: 900; 
                       text-shadow: 2px 2px 4px rgba(0,0,0,0.1);">{metrics['total_checks']}</h2>
            <p style="color: #000000; font-weight: 800; margin: 1rem 0 0 0; font-size: 1.1rem; 
                      letter-spacing: 1px;">TOTAL CHECKS</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); 
                    padding: 2rem; border-radius: 16px; border: 2px solid {Colors.SUCCESS_GREEN}; 
                    text-align: center; box-shadow: 0 4px 12px rgba(0,170,0,0.15);
                    transition: transform 0.2s ease;">
            <h2 style="color: {Colors.SUCCESS_GREEN}; font-size: 3rem; margin: 0; font-weight: 900;
                       text-shadow: 2px 2px 4px rgba(0,0,0,0.1);">{metrics['success_rate']:.1f}%</h2>
            <p style="color: #000000; font-weight: 800; margin: 1rem 0 0 0; font-size: 1.1rem;
                      letter-spacing: 1px;">SUCCESS RATE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #fefce8 0%, #fef3c7 100%); 
                    padding: 2rem; border-radius: 16px; border: 2px solid {Colors.PRIMARY_BLUE}; 
                    text-align: center; box-shadow: 0 4px 12px rgba(0,102,204,0.15);
                    transition: transform 0.2s ease;">
            <h2 style="color: {Colors.PRIMARY_BLUE}; font-size: 3rem; margin: 0; font-weight: 900;
                       text-shadow: 2px 2px 4px rgba(0,0,0,0.1);">{metrics['avg_response_time']:.1f}s</h2>
            <p style="color: #000000; font-weight: 800; margin: 1rem 0 0 0; font-size: 1.1rem;
                      letter-spacing: 1px;">AVG RESPONSE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #fef2f2 0%, #fecaca 100%); 
                    padding: 2rem; border-radius: 16px; border: 2px solid {Colors.WARNING_YELLOW}; 
                    text-align: center; box-shadow: 0 4px 12px rgba(255,153,0,0.15);
                    transition: transform 0.2s ease;">
            <h2 style="color: {Colors.WARNING_YELLOW}; font-size: 3rem; margin: 0; font-weight: 900;
                       text-shadow: 2px 2px 4px rgba(0,0,0,0.1);">{metrics['error_rate']:.1f}%</h2>
            <p style="color: #000000; font-weight: 800; margin: 1rem 0 0 0; font-size: 1.1rem;
                      letter-spacing: 1px;">ERROR RATE</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Performance charts
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        render_success_rate_chart()
    
    with col2:
        render_response_time_chart()


def get_real_analytics_metrics() -> Dict:
    """Get real analytics metrics from VOD checker results."""
    try:
        import os
        import glob
        import json
        from datetime import datetime, timedelta
        
        # Get paths
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return {
                'total_checks': 0,
                'success_rate': 0.0,
                'avg_response_time': 0.0,
                'error_rate': 0.0
            }
            
        # Get recent reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return {
                'total_checks': 0,
                'success_rate': 0.0,
                'avg_response_time': 0.0,
                'error_rate': 0.0
            }
            
        # Sort by modification time
        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_report = report_files[0]
        
        # Read report content
        with open(recent_report, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Extract metrics using regex
        import re
        
        # Total checks
        total_match = re.search(r'Total episodes: (\d+)', content)
        total_checks = int(total_match.group(1)) if total_match else 0
        
        # Success rate
        success_match = re.search(r'Overall success rate: (\d+\.?\d*)%', content)
        success_rate = float(success_match.group(1)) if success_match else 0.0
        
        # Response time
        time_match = re.search(r'Average response time: (\d+\.?\d*)s', content)
        avg_response_time = float(time_match.group(1)) if time_match else 0.0
        
        # Error rate
        error_rate = 100.0 - success_rate if success_rate > 0 else 0.0
        
        return {
            'total_checks': total_checks,
            'success_rate': success_rate,
            'avg_response_time': avg_response_time,
            'error_rate': error_rate
        }
        
    except Exception as e:
        st.error(f"Error getting analytics metrics: {e}")
        return {
            'total_checks': 0,
            'success_rate': 0.0,
            'avg_response_time': 0.0,
            'error_rate': 0.0
        }

def render_success_rate_chart() -> None:
    """Render vibrant success rate chart with real data."""
    
    st.markdown("### 🎯 Success Rate Trend")
    
    # Get real success rate data
    success_data = get_real_success_rate_data()
    
    if success_data:
        dates = [entry['date'] for entry in success_data]
        success_rates = [entry['success_rate'] for entry in success_data]
    else:
        # Fallback to empty data
        dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
        success_rates = [0.0] * len(dates)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=success_rates,
        mode='lines+markers',
        name='Success Rate',
        line=dict(color=Colors.VIBRANT_LIME, width=4),
        marker=dict(color=Colors.VIBRANT_ORANGE, size=10),
        fill='tonexty',
        fillcolor=f'rgba(50, 205, 50, 0.2)',  # Light lime fill
        text=[f'<b>{rate:.1f}%</b>' for rate in success_rates],
        textposition='top center',
        textfont=dict(color=Colors.TEXT_VIBRANT_EMERALD, size=12)
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        font=dict(color=Colors.TEXT_PRIMARY, size=14, family='Inter'),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=350,
        yaxis=dict(range=[90, 100]),
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def get_real_success_rate_data() -> List[Dict]:
    """Get real success rate trend data from VOD checker reports."""
    try:
        import os
        import glob
        import re
        from datetime import datetime, timedelta
        
        # Get paths
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return []
            
        # Get recent reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return []
            
        # Sort by modification time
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
                        
                        # Read report content
                        with open(report_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Extract success rate
                        success_match = re.search(r'Overall success rate: (\d+\.?\d*)%', content)
                        if success_match:
                            success_rate = float(success_match.group(1))
                            success_data.append({
                                'date': report_date,
                                'success_rate': success_rate
                            })
            except Exception:
                continue
        
        # Sort by date
        success_data.sort(key=lambda x: x['date'])
        return success_data
        
    except Exception as e:
        st.error(f"Error getting success rate data: {e}")
        return []

def render_response_time_chart() -> None:
    """Render vibrant response time chart with real data."""
    
    st.markdown("### ⚡ Response Time Trend")
    
    # Get real response time data
    response_data = get_real_response_time_data()
    
    if response_data:
        dates = [entry['date'] for entry in response_data]
        response_times = [entry['response_time'] for entry in response_data]
    else:
        # Fallback to empty data
        dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
        response_times = [0.0] * len(dates)
    
    # Create gradient colors for each point
    colors = [Colors.VIBRANT_PINK, Colors.VIBRANT_CORAL, Colors.PRIMARY_BLUE, 
             Colors.SECONDARY_BLUE, Colors.VIBRANT_ORANGE, Colors.VIBRANT_GOLD, Colors.SUCCESS_GREEN]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=response_times,
        mode='lines+markers+text',
        name='Response Time',
        line=dict(color=Colors.SECONDARY_BLUE, width=4),
        marker=dict(
            color=colors[:len(dates)],
            size=12,
            line=dict(color='white', width=2)
        ),
        text=[f'<b>{time:.1f}s</b>' for time in response_times],
        textposition='top center',
        textfont=dict(color=Colors.TEXT_VIBRANT_PURPLE, size=11)
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Response Time (seconds)",
        font=dict(color=Colors.TEXT_PRIMARY, size=14, family='Inter'),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=350,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def get_real_response_time_data() -> List[Dict]:
    """Get real response time trend data from VOD checker reports."""
    try:
        import os
        import glob
        import re
        from datetime import datetime, timedelta
        
        # Get paths
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return []
            
        # Get recent reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return []
            
        # Sort by modification time
        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_reports = report_files[:7]  # Last 7 reports
        
        response_data = []
        for report_file in recent_reports:
            try:
                # Extract date from filename
                basename = os.path.basename(report_file)
                if "_report_" in basename:
                    date_str = basename.split("_report_")[1].split(".html")[0]
                    if len(date_str) >= 8:
                        date_part = date_str[:8]  # YYYYMMDD
                        report_date = datetime.strptime(date_part, "%Y%m%d")
                        
                        # Read report content
                        with open(report_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Extract response time
                        time_match = re.search(r'Average response time: (\d+\.?\d*)s', content)
                        if time_match:
                            response_time = float(time_match.group(1))
                            response_data.append({
                                'date': report_date,
                                'response_time': response_time
                            })
            except Exception:
                continue
        
        # Sort by date
        response_data.sort(key=lambda x: x['date'])
        return response_data
        
    except Exception as e:
        st.error(f"Error getting response time data: {e}")
        return []

def render_series_analysis() -> None:
    """Render series analysis with real data."""
    
    st.markdown("### 📺 Series Performance Management")
    
    # Get real series metrics
    series_list = get_real_series_metrics()
    
    if series_list:
        # Display series with delete buttons
        for series in series_list:
            col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
            
            with col1:
                health_color = (Colors.SUCCESS_GREEN if series['success_rate'] >= 95 else 
                               Colors.PRIMARY_BLUE if series['success_rate'] >= 90 else 
                               Colors.WARNING_YELLOW)
                st.markdown(f"""
                <div style="padding: 0.5rem; background: white; border-left: 4px solid {health_color}; border-radius: 4px;">
                    <strong style="color: {Colors.TEXT_PRIMARY};">{series['name']}</strong>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.write(f"**{series['episodes']}** eps")
            
            with col3:
                st.write(f"**{series['success_rate']:.1f}%**")
            
            with col4:
                status_color = (Colors.SUCCESS_GREEN if series['success_rate'] >= 95 else 
                               Colors.WARNING_YELLOW if series['success_rate'] >= 85 else 
                               Colors.ERROR_RED)
                st.markdown(f"<span style='color: {status_color}; font-weight: bold;'>{series.get('health_status', 'Unknown').title()}</span>", unsafe_allow_html=True)
            
            with col5:
                if st.button("🗑️ Delete", key=f"delete_series_{series['name']}", type="secondary"):
                    try:
                        from infrastructure.data_storage.series_storage import series_storage
                        if series_storage.delete_series_metrics(series['name']):
                            st.success(f"Deleted {series['name']}")
                            st.rerun()
                        else:
                            st.error("Failed to delete series")
                    except ImportError:
                        st.warning("Storage system not available - deletion not possible")
        
        # Bulk operations
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🗑️ Clear All Series Data", type="secondary"):
                try:
                    from infrastructure.data_storage.series_storage import series_storage
                    if st.checkbox("⚠️ Confirm delete ALL series data"):
                        if series_storage.delete_all_series_data():
                            st.success("All series data cleared!")
                            st.rerun()
                        else:
                            st.error("Failed to clear data")
                except ImportError:
                    st.warning("Storage system not available")
        
        with col2:
            if st.button("📊 Refresh Analytics", type="primary"):
                st.success("Analytics data refreshed!")
                st.rerun()
        
        with col3:
            if st.button("📈 Generate Report", type="secondary"):
                st.info("Report generation started...")
    
    else:
        st.info("📺 No series data available. Start some VOD checks to see analytics here!")
    
    # Series health chart with vibrant colors
    st.markdown("### 🎨 Series Health Visualization")
    
    if series_list:
        series_names = [s['name'][:20] + '...' if len(s['name']) > 20 else s['name'] for s in series_list[:6]]
        health_scores = [s['success_rate'] for s in series_list[:6]]
        
        # Use vibrant rotating colors
        bar_colors = [Colors.VIBRANT_ORANGE, Colors.VIBRANT_PINK, Colors.VIBRANT_LIME, 
                     Colors.VIBRANT_CORAL, Colors.PRIMARY_BLUE, Colors.SECONDARY_BLUE]
        
        # Use vibrant text colors for better visibility
        text_colors = [Colors.TEXT_VIBRANT_PURPLE, Colors.TEXT_VIBRANT_CYAN, Colors.TEXT_VIBRANT_EMERALD,
                      Colors.TEXT_VIBRANT_AMBER, Colors.TEXT_WHITE, Colors.TEXT_WHITE]
        
        fig = go.Figure(data=[go.Bar(
            x=series_names,
            y=health_scores,
            marker_color=bar_colors[:len(series_names)],
            text=[f'<b>{score:.1f}%</b>' for score in health_scores],
            textposition='inside',
            textfont=dict(
                size=16,
                color=text_colors[:len(series_names)]
            )
        )])
        
        fig.update_layout(
            yaxis_title="Health Score (%)",
            yaxis=dict(range=[0, 105]),
            font=dict(color=Colors.TEXT_PRIMARY, size=14, family='Inter'),
            paper_bgcolor="white",
            plot_bgcolor="white",
            height=400,
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available for visualization")


def get_real_series_metrics() -> List[Dict]:
    """Get real series metrics from VOD checker reports and session state."""
    try:
        # First try to get from session state (most recent)
        if 'series_metrics' in st.session_state and st.session_state.series_metrics:
            series_list = []
            for series_name, metrics in st.session_state.series_metrics.items():
                if isinstance(metrics, dict):
                    series_list.append({
                        'name': series_name,
                        'episodes': metrics.get('total_episodes', 0),
                        'working_episodes': metrics.get('working_episodes', 0),
                        'success_rate': metrics.get('success_rate', 0.0),
                        'health_status': metrics.get('health_status', 'unknown')
                    })
            
            if series_list:
                return series_list
        
        # Fallback to HTML reports
        import os
        import glob
        import re
        from datetime import datetime, timedelta
        
        # Get paths
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return []
            
        # Get recent reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return []
            
        # Get most recent report
        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_report = report_files[0]
        
        # Read report content
        with open(recent_report, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract series data
        series_list = []
        
        # Look for series sections with improved regex
        series_matches = re.finditer(r'<h3>📺 ([^<]+)</h3>.*?(\d+)/(\d+) working \((\d+\.?\d*)%\)', content, re.DOTALL)
        
        for match in series_matches:
            series_name = match.group(1).strip()
            working_episodes = int(match.group(2))
            total_episodes = int(match.group(3))
            success_rate = float(match.group(4))
            
            # Determine health status
            if success_rate >= 95:
                health_status = "excellent"
            elif success_rate >= 90:
                health_status = "good"
            elif success_rate >= 80:
                health_status = "warning"
            else:
                health_status = "critical"
            
            series_list.append({
                'name': series_name,
                'episodes': total_episodes,
                'working_episodes': working_episodes,
                'success_rate': success_rate,
                'health_status': health_status
            })
        
        return series_list
        
    except Exception as e:
        st.error(f"Error getting series metrics: {e}")
        return []

def get_real_reports() -> List[Dict]:
    """Get real reports from VOD checker."""
    try:
        import os
        import glob
        from datetime import datetime
        
        # Get paths
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
        
        if not os.path.exists(custom_paths_dir):
            return []
            
        # Get HTML reports
        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return []
            
        reports = []
        for report_file in report_files:
            try:
                # Get file info
                basename = os.path.basename(report_file)
                file_size = os.path.getsize(report_file)
                mod_time = os.path.getmtime(report_file)
                
                # Extract date from filename
                date_str = ""
                if "_report_" in basename:
                    date_part = basename.split("_report_")[1].split(".html")[0]
                    if len(date_part) >= 8:
                        date_str = datetime.strptime(date_part[:8], "%Y%m%d").strftime("%Y-%m-%d")
                
                # Format size
                if file_size < 1024:
                    size_str = f"{file_size} B"
                elif file_size < 1024 * 1024:
                    size_str = f"{file_size/1024:.1f} KB"
                else:
                    size_str = f"{file_size/(1024*1024):.1f} MB"
                
                # Determine report type
                report_type = "Custom Paths Report"
                if "folder_discovery" in basename:
                    report_type = "Folder Discovery Report"
                
                reports.append({
                    'id': basename,
                    'name': report_type,
                    'description': f"Generated on {date_str}",
                    'last_generated': date_str,
                    'size': size_str,
                    'path': report_file
                })
                
            except Exception:
                continue
        
        # Sort by modification time (newest first)
        reports.sort(key=lambda x: os.path.getmtime(x['path']), reverse=True)
        return reports
        
    except Exception as e:
        st.error(f"Error getting reports: {e}")
        return []

def render_reports_section() -> None:
    """Render reports section with real data."""
    
    st.markdown("### 📄 Available Reports")
    
    # Get real reports
    reports = get_real_reports()
    
    # Update session state with real reports
    st.session_state.reports = reports
    
    # Display reports with better styling
    for report in reports:
        # Create a nice card for each report
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; margin: 1rem 0; 
                    border-radius: 12px; border: 2px solid #C0C0C0;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h3 style="color: {Colors.PRIMARY_BLUE}; margin: 0; font-weight: 900;">{report['name']}</h3>
                    <p style="color: #404040; margin: 0.5rem 0; font-weight: 600;">{report['description']}</p>
                    <p style="color: #606060; margin: 0; font-size: 0.9rem;">
                        📅 {report['last_generated']} | 📁 {report['size']}
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        
        with col1:
            pass  # Space for the card above
        
        with col2:
            if st.button("📄 View", key=f"view_{report['id']}", type="primary"):
                try:
                    import webbrowser
                    webbrowser.open(report['path'])
                    st.success(f"Opening {report['name']}...")
                except Exception as e:
                    st.error(f"Failed to open report: {e}")
        
        with col3:
            if st.button("📥 Download", key=f"dl_{report['id']}", type="secondary"):
                try:
                    import shutil
                    import os
                    
                    # Create downloads directory if it doesn't exist
                    downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
                    os.makedirs(downloads_dir, exist_ok=True)
                    
                    # Copy report to downloads
                    dest_path = os.path.join(downloads_dir, os.path.basename(report['path']))
                    shutil.copy2(report['path'], dest_path)
                    st.success(f"Report downloaded to: {dest_path}")
                except Exception as e:
                    st.error(f"Failed to download report: {e}")
        
        with col4:
            if st.button("🗑️ Delete", key=f"del_{report['id']}", type="secondary"):
                try:
                    import os
                    # Delete the actual file
                    if os.path.exists(report['path']):
                        os.remove(report['path'])
                        st.success(f"Deleted {report['name']}")
                        # Remove from session state
                        st.session_state.reports = [r for r in st.session_state.reports if r['id'] != report['id']]
                        st.rerun()
                    else:
                        st.error("Report file not found")
                except Exception as e:
                    st.error(f"Failed to delete report: {e}")
    
    if not reports:
        st.info("📄 No reports available. Run some VOD checks to generate reports!")
    
    st.markdown("---")
    
    # Add new report section
    st.markdown("### ➕ Generate New Report")
    
    col1, col2 = st.columns(2)
    
    with col1:
        new_report_type = st.selectbox(
            "Report Type",
            options=["Performance Summary", "Series Analysis", "Error Analysis", "Trend Report", "Custom Report"]
        )
        
        new_report_name = st.text_input("Report Name", placeholder="Enter custom report name...")
    
    with col2:
        time_range = st.selectbox(
            "Time Range",
            options=["Last 24 hours", "Last 7 days", "Last 30 days", "Custom range"]
        )
        
        include_charts = st.checkbox("Include Charts", value=True)
    
    if st.button("🚀 Generate New Report", type="primary"):
        try:
            # Import VOD checker
            import sys
            import os
            
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")
            
            if not os.path.exists(custom_paths_dir):
                st.error("VOD checker not found")
                return
            
            sys.path.insert(0, custom_paths_dir)
            from custom_paths_checker import CustomPathsVODChecker, CustomPathsHTMLReportGenerator
            
            # Initialize checker
            checker = CustomPathsVODChecker()
            
            # Generate report based on type
            if new_report_type == "Performance Summary":
                # Get recent results from session state
                if 'check_results' in st.session_state:
                    results = st.session_state.check_results
                    html_file = CustomPathsHTMLReportGenerator.generate_custom_report(
                        results['all_results'],
                        results['series_list'],
                        results['server_url'],
                        results['total_duration']
                    )
                    st.success(f"Generated new report: {html_file}")
                    st.rerun()
                else:
                    st.warning("No recent check results available. Run some checks first!")
            else:
                st.info("This report type is not yet implemented")
            
        except Exception as e:
            st.error(f"Failed to generate report: {e}")
    
    # Quick export
    st.markdown("### 📤 Quick Export")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export CSV", type="primary"):
            try:
                import pandas as pd
                import os
                
                # Create exports directory if it doesn't exist
                exports_dir = os.path.join(os.path.expanduser("~"), "Downloads", "vod_exports")
                os.makedirs(exports_dir, exist_ok=True)
                
                # Get metrics data
                metrics = get_real_analytics_metrics()
                series_metrics = get_real_series_metrics()
                
                # Create DataFrame
                df = pd.DataFrame(series_metrics)
                
                # Add summary metrics
                summary_df = pd.DataFrame([metrics])
                
                # Save to CSV
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                metrics_file = os.path.join(exports_dir, f"vod_metrics_{timestamp}.csv")
                series_file = os.path.join(exports_dir, f"series_metrics_{timestamp}.csv")
                
                summary_df.to_csv(metrics_file, index=False)
                df.to_csv(series_file, index=False)
                
                st.success(f"Exported to:\n- {metrics_file}\n- {series_file}")
            except Exception as e:
                st.error(f"Failed to export CSV: {e}")
    
    with col2:
        if st.button("📄 Export PDF", type="primary"):
            try:
                import pdfkit
                import os
                
                # Create exports directory
                exports_dir = os.path.join(os.path.expanduser("~"), "Downloads", "vod_exports")
                os.makedirs(exports_dir, exist_ok=True)
                
                # Get latest report
                reports = get_real_reports()
                if reports:
                    latest_report = reports[0]
                    
                    # Convert HTML to PDF
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    pdf_file = os.path.join(exports_dir, f"vod_report_{timestamp}.pdf")
                    
                    pdfkit.from_file(latest_report['path'], pdf_file)
                    st.success(f"Exported to: {pdf_file}")
                else:
                    st.warning("No reports available to export")
            except Exception as e:
                st.error(f"Failed to export PDF: {e}")
    
    with col3:
        if st.button("📈 Export Excel", type="primary"):
            try:
                import pandas as pd
                import os
                
                # Create exports directory
                exports_dir = os.path.join(os.path.expanduser("~"), "Downloads", "vod_exports")
                os.makedirs(exports_dir, exist_ok=True)
                
                # Get data
                metrics = get_real_analytics_metrics()
                series_metrics = get_real_series_metrics()
                success_data = get_real_success_rate_data()
                response_data = get_real_response_time_data()
                
                # Create Excel writer
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                excel_file = os.path.join(exports_dir, f"vod_analytics_{timestamp}.xlsx")
                
                with pd.ExcelWriter(excel_file) as writer:
                    # Summary metrics
                    pd.DataFrame([metrics]).to_excel(writer, sheet_name='Summary', index=False)
                    
                    # Series metrics
                    pd.DataFrame(series_metrics).to_excel(writer, sheet_name='Series', index=False)
                    
                    # Success rate trend
                    pd.DataFrame(success_data).to_excel(writer, sheet_name='Success Trend', index=False)
                    
                    # Response time trend
                    pd.DataFrame(response_data).to_excel(writer, sheet_name='Response Trend', index=False)
                
                st.success(f"Exported to: {excel_file}")
            except Exception as e:
                st.error(f"Failed to export Excel: {e}")
