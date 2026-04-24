"""
Analytics page for detailed reporting and data visualization.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import random

from presentation.components.metric_card import MetricCard
from shared.constants.colors import Colors, UITheme


def render() -> None:
    """Render the analytics page."""
    
    st.title("📊 Analytics & Reports")
    st.markdown("Detailed analytics, trends, and reporting for your VOD checking operations.")
    
    # Time period selector
    render_time_period_selector()
    
    # Create tabs for different analytics views
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Performance Analytics",
        "📺 Series Analysis", 
        "📄 Reports",
        "📤 Export Data"
    ])
    
    with tab1:
        render_performance_analytics()
    
    with tab2:
        render_series_analysis()
    
    with tab3:
        render_reports()
    
    with tab4:
        render_export_data()


def render_time_period_selector() -> None:
    """Render time period selection controls."""
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        time_period = st.selectbox(
            "Time Period",
            options=["Last 7 days", "Last 30 days", "Last 3 months", "Last year", "Custom"],
            index=1
        )
    
    if time_period == "Custom":
        with col2:
            start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=30))
        
        with col3:
            end_date = st.date_input("End Date", value=datetime.now())
    
    with col4:
        if st.button("🔄 Refresh Data", type="secondary"):
            st.rerun()


def render_performance_analytics() -> None:
    """Render performance analytics section."""
    
    st.subheader("📈 Performance Analytics")
    
    # Key performance metrics
    render_performance_metrics()
    
    # Performance charts
    col1, col2 = st.columns(2)
    
    with col1:
        render_success_rate_trend()
    
    with col2:
        render_response_time_trend()
    
    # Additional analytics
    render_error_analysis()
    render_performance_heatmap()


def render_performance_metrics() -> None:
    """Render key performance metrics."""
    
    # Sample performance data (replace with real data)
    metrics = [
        {
            "title": "Total Checks",
            "value": 15247,
            "delta": "+1,234 vs last period",
            "delta_color": "positive",
            "icon": "📊",
            "color_theme": "primary"
        },
        {
            "title": "Average Success Rate",
            "value": "96.8%",
            "delta": "+2.1% improvement",
            "delta_color": "positive",
            "icon": "✅",
            "color_theme": "success"
        },
        {
            "title": "Avg Response Time",
            "value": "2.1s",
            "delta": "-0.3s faster",
            "delta_color": "positive",
            "icon": "⚡",
            "color_theme": "primary"
        },
        {
            "title": "Error Rate",
            "value": "3.2%",
            "delta": "-1.1% reduction",
            "delta_color": "positive",
            "icon": "⚠️",
            "color_theme": "warning"
        }
    ]
    
    MetricCard.render_grid(metrics, columns=4)


def render_success_rate_trend() -> None:
    """Render success rate trend chart."""
    
    st.markdown("#### Success Rate Trend")
    
    # Generate sample data
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    success_rates = [94 + random.uniform(-2, 4) for _ in range(len(dates))]
    
    df = pd.DataFrame({
        'Date': dates,
        'Success Rate': success_rates
    })
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['Date'],
        y=df['Success Rate'],
        mode='lines+markers',
        name='Success Rate',
        line=dict(color=Colors.SUCCESS_GREEN, width=2),
        marker=dict(color=Colors.SUCCESS_GREEN, size=4),
        fill='tonexty',
        fillcolor=f'rgba(16, 185, 129, 0.1)'
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        yaxis=dict(range=[85, 100]),
        **UITheme.get_plotly_theme()['layout'],
        height=300,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_response_time_trend() -> None:
    """Render response time trend chart."""
    
    st.markdown("#### Response Time Trend")
    
    # Generate sample data
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    response_times = [2.0 + random.uniform(-0.5, 1.0) for _ in range(len(dates))]
    
    df = pd.DataFrame({
        'Date': dates,
        'Response Time': response_times
    })
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['Date'],
        y=df['Response Time'],
        mode='lines+markers',
        name='Response Time',
        line=dict(color=Colors.PRIMARY_BLUE, width=2),
        marker=dict(color=Colors.PRIMARY_BLUE, size=4)
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Response Time (seconds)",
        **UITheme.get_plotly_theme()['layout'],
        height=300,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_error_analysis() -> None:
    """Render error analysis section."""
    
    st.markdown("#### Error Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Error types pie chart
        error_types = ['Timeout', 'Connection Error', '404 Not Found', 'Server Error', 'Other']
        error_counts = [45, 32, 28, 15, 10]
        
        fig = go.Figure(data=[go.Pie(
            labels=error_types,
            values=error_counts,
            hole=0.4,
            marker_colors=[Colors.ERROR_RED, Colors.WARNING_YELLOW, Colors.SECONDARY_BLUE, Colors.GRAY_400, Colors.GRAY_300]
        )])
        
        fig.update_layout(
            title="Error Types Distribution",
            **UITheme.get_plotly_theme()['layout'],
            height=300,
            margin=dict(l=0, r=0, t=40, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Error frequency over time
        dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
        error_counts_daily = [random.randint(5, 25) for _ in range(len(dates))]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=dates,
            y=error_counts_daily,
            name='Daily Errors',
            marker_color=Colors.ERROR_RED,
            opacity=0.8
        ))
        
        fig.update_layout(
            title="Daily Error Frequency",
            xaxis_title="Date",
            yaxis_title="Error Count",
            **UITheme.get_plotly_theme()['layout'],
            height=300,
            margin=dict(l=0, r=0, t=40, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)


def render_performance_heatmap() -> None:
    """Render performance heatmap."""
    
    st.markdown("#### Performance Heatmap by Hour")
    
    # Generate sample heatmap data
    hours = list(range(24))
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    
    # Create random performance data
    performance_data = []
    for day in days:
        day_data = []
        for hour in hours:
            # Simulate lower performance during peak hours
            if 18 <= hour <= 22:
                performance = random.uniform(85, 95)
            else:
                performance = random.uniform(95, 99)
            day_data.append(performance)
        performance_data.append(day_data)
    
    fig = go.Figure(data=go.Heatmap(
        z=performance_data,
        x=hours,
        y=days,
        colorscale='RdYlGn',
        colorbar=dict(title="Success Rate %")
    ))
    
    fig.update_layout(
        title="Success Rate by Day and Hour",
        xaxis_title="Hour of Day",
        yaxis_title="Day of Week",
        **UITheme.get_plotly_theme()['layout'],
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_series_analysis() -> None:
    """Render series analysis section."""
    
    st.subheader("📺 Series Analysis")
    
    # Series performance table
    render_series_performance_table()
    
    # Series comparison charts
    col1, col2 = st.columns(2)
    
    with col1:
        render_series_health_comparison()
    
    with col2:
        render_episode_count_distribution()


def render_series_performance_table() -> None:
    """Render series performance table."""
    
    st.markdown("#### Series Performance Summary")
    
    # Sample series data
    series_data = {
        'Series Name': ['Ramadan 2024 - Al Atawla', 'Ramadan 2024 - Al Hashasheen', 'Drama Series', 'Comedy Shows', 'Action Movies'],
        'Episodes Checked': [30, 30, 45, 25, 38],
        'Success Rate (%)': [98.5, 96.2, 94.8, 99.1, 92.3],
        'Avg Response Time (s)': [1.8, 2.1, 2.5, 1.6, 3.2],
        'Last Checked': ['2 hours ago', '4 hours ago', '1 day ago', '6 hours ago', '3 hours ago'],
        'Health Status': ['Excellent', 'Good', 'Good', 'Excellent', 'Warning']
    }
    
    df = pd.DataFrame(series_data)
    
    # Style the dataframe
    def style_health_status(val):
        if val == 'Excellent':
            return f'color: {Colors.SUCCESS_GREEN}; font-weight: bold'
        elif val == 'Good':
            return f'color: {Colors.PRIMARY_BLUE}; font-weight: bold'
        elif val == 'Warning':
            return f'color: {Colors.WARNING_YELLOW}; font-weight: bold'
        else:
            return f'color: {Colors.ERROR_RED}; font-weight: bold'
    
    styled_df = df.style.applymap(style_health_status, subset=['Health Status'])
    
    st.dataframe(styled_df, use_container_width=True)


def render_series_health_comparison() -> None:
    """Render series health comparison chart."""
    
    st.markdown("#### Series Health Comparison")
    
    series_names = ['Ramadan 2024', 'Drama Series', 'Comedy Shows', 'Action Movies', 'Documentaries']
    health_scores = [98, 95, 99, 92, 97]
    
    fig = go.Figure(data=[go.Bar(
        x=series_names,
        y=health_scores,
        marker_color=[
            Colors.SUCCESS_GREEN if score >= 95 else 
            Colors.PRIMARY_BLUE if score >= 90 else 
            Colors.WARNING_YELLOW if score >= 85 else 
            Colors.ERROR_RED 
            for score in health_scores
        ],
        text=health_scores,
        textposition='outside',
        texttemplate='%{text}%'
    )])
    
    fig.update_layout(
        yaxis_title="Health Score (%)",
        yaxis=dict(range=[0, 105]),
        **UITheme.get_plotly_theme()['layout'],
        height=350,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_episode_count_distribution() -> None:
    """Render episode count distribution."""
    
    st.markdown("#### Episode Count Distribution")
    
    episode_ranges = ['1-10', '11-25', '26-50', '51-100', '100+']
    series_counts = [12, 28, 45, 23, 8]
    
    fig = go.Figure(data=[go.Pie(
        labels=episode_ranges,
        values=series_counts,
        hole=0.4,
        marker_colors=[Colors.PRIMARY_BLUE, Colors.SECONDARY_BLUE, Colors.SUCCESS_GREEN, Colors.WARNING_YELLOW, Colors.ERROR_RED]
    )])
    
    fig.update_layout(
        **UITheme.get_plotly_theme()['layout'],
        height=350,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_reports() -> None:
    """Render reports section."""
    
    st.subheader("📄 Reports")
    
    # Report templates
    st.markdown("#### Available Report Templates")
    
    reports = [
        {
            "name": "Executive Summary",
            "description": "High-level overview of system performance",
            "type": "PDF",
            "last_generated": "2 hours ago"
        },
        {
            "name": "Detailed Performance Report", 
            "description": "Comprehensive analysis of all metrics",
            "type": "HTML",
            "last_generated": "1 day ago"
        },
        {
            "name": "Error Analysis Report",
            "description": "Detailed breakdown of errors and issues",
            "type": "PDF",
            "last_generated": "6 hours ago"
        },
        {
            "name": "Series Health Report",
            "description": "Individual series performance analysis",
            "type": "Excel",
            "last_generated": "4 hours ago"
        }
    ]
    
    for report in reports:
        with st.expander(f"📋 {report['name']}"):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(report['description'])
                st.caption(f"Format: {report['type']} | Last generated: {report['last_generated']}")
            
            with col2:
                if st.button("📄 Generate", key=f"gen_{report['name']}", type="primary"):
                    st.success(f"Generating {report['name']}...")
            
            with col3:
                if st.button("📥 Download", key=f"dl_{report['name']}", type="secondary"):
                    st.info("Download started...")
    
    # Custom report builder
    st.markdown("#### Custom Report Builder")
    
    with st.expander("🔧 Build Custom Report"):
        col1, col2 = st.columns(2)
        
        with col1:
            report_name = st.text_input("Report Name")
            report_format = st.selectbox("Format", options=["PDF", "HTML", "Excel", "JSON"])
            
            time_period = st.selectbox(
                "Time Period",
                options=["Last 24 hours", "Last 7 days", "Last 30 days", "Custom"]
            )
        
        with col2:
            include_sections = st.multiselect(
                "Include Sections",
                options=[
                    "Executive Summary",
                    "Performance Metrics", 
                    "Series Analysis",
                    "Error Analysis",
                    "Charts & Graphs",
                    "Raw Data"
                ],
                default=["Executive Summary", "Performance Metrics"]
            )
            
            include_charts = st.checkbox("Include Charts", value=True)
            include_raw_data = st.checkbox("Include Raw Data", value=False)
        
        if st.button("🔧 Build Report", type="primary"):
            st.success(f"Building custom report: {report_name}")


def render_export_data() -> None:
    """Render data export section."""
    
    st.subheader("📤 Export Data")
    
    # Export options
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Export Format")
        export_format = st.radio(
            "Choose format:",
            options=["CSV", "JSON", "Excel", "XML"],
            horizontal=True
        )
        
        st.markdown("#### Data Range")
        date_range = st.date_input(
            "Select date range:",
            value=(datetime.now() - timedelta(days=7), datetime.now()),
            help="Choose the date range for data export"
        )
    
    with col2:
        st.markdown("#### Data Types")
        data_types = st.multiselect(
            "Select data to export:",
            options=[
                "Episode Results",
                "Series Metrics", 
                "Performance Data",
                "Error Logs",
                "System Status",
                "Configuration"
            ],
            default=["Episode Results", "Series Metrics"]
        )
        
        st.markdown("#### Options")
        include_metadata = st.checkbox("Include Metadata", value=True)
        compress_export = st.checkbox("Compress Export", value=False)
    
    # Export buttons
    st.markdown("#### Export Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📤 Export Data", type="primary"):
            st.success("Data export started...")
            st.info("You will receive a download link when ready")
    
    with col2:
        if st.button("📧 Email Export", type="secondary"):
            st.info("Export will be emailed to your registered address")
    
    with col3:
        if st.button("☁️ Save to Cloud", type="secondary"):
            st.info("Export saved to cloud storage")
    
    # Recent exports
    st.markdown("#### Recent Exports")
    
    recent_exports = [
        {"name": "episode_results_2024-09-19.csv", "size": "2.3 MB", "date": "2 hours ago"},
        {"name": "performance_data_weekly.json", "size": "856 KB", "date": "1 day ago"},
        {"name": "series_metrics_export.xlsx", "size": "1.1 MB", "date": "3 days ago"}
    ]
    
    for export in recent_exports:
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        
        with col1:
            st.write(export["name"])
        
        with col2:
            st.caption(export["size"])
        
        with col3:
            st.caption(export["date"])
        
        with col4:
            if st.button("📥", key=f"download_{export['name']}", help="Download"):
                st.info("Download started")
