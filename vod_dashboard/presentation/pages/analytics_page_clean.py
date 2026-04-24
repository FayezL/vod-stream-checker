"""
Clean and simple Analytics page for VOD Dashboard.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
import random
from shared.constants.colors import Colors


def render() -> None:
    """Render the clean analytics page."""
    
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
    """Render clean performance analytics."""
    
    st.markdown("### 📈 Performance Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 10px; border: 2px solid #808080; text-align: center;">
            <h2 style="color: {Colors.PRIMARY_BLUE}; font-size: 2.5rem; margin: 0; font-weight: 900;">15,247</h2>
            <p style="color: #000000; font-weight: 700; margin: 0.5rem 0 0 0;">TOTAL CHECKS</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 10px; border: 2px solid #808080; text-align: center;">
            <h2 style="color: {Colors.SUCCESS_GREEN}; font-size: 2.5rem; margin: 0; font-weight: 900;">96.8%</h2>
            <p style="color: #000000; font-weight: 700; margin: 0.5rem 0 0 0;">SUCCESS RATE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 10px; border: 2px solid #808080; text-align: center;">
            <h2 style="color: {Colors.PRIMARY_BLUE}; font-size: 2.5rem; margin: 0; font-weight: 900;">2.1s</h2>
            <p style="color: #000000; font-weight: 700; margin: 0.5rem 0 0 0;">AVG RESPONSE</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 10px; border: 2px solid #808080; text-align: center;">
            <h2 style="color: {Colors.WARNING_YELLOW}; font-size: 2.5rem; margin: 0; font-weight: 900;">3.2%</h2>
            <p style="color: #000000; font-weight: 700; margin: 0.5rem 0 0 0;">ERROR RATE</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Performance charts
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        render_success_rate_chart()
    
    with col2:
        render_response_time_chart()


def render_success_rate_chart() -> None:
    """Render simple success rate chart."""
    
    st.markdown("### Success Rate Trend")
    
    # Generate sample data
    dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
    success_rates = [95 + random.uniform(-2, 3) for _ in range(len(dates))]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=success_rates,
        mode='lines+markers',
        name='Success Rate',
        line=dict(color=Colors.SUCCESS_GREEN, width=4),
        marker=dict(color=Colors.SUCCESS_GREEN, size=8)
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        font=dict(color="#000000", size=14),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=350,
        yaxis=dict(range=[90, 100])
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_response_time_chart() -> None:
    """Render simple response time chart."""
    
    st.markdown("### Response Time Trend")
    
    # Generate sample data
    dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
    response_times = [2.0 + random.uniform(-0.5, 1.0) for _ in range(len(dates))]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=response_times,
        mode='lines+markers',
        name='Response Time',
        line=dict(color=Colors.PRIMARY_BLUE, width=4),
        marker=dict(color=Colors.PRIMARY_BLUE, size=8)
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Response Time (seconds)",
        font=dict(color="#000000", size=14),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=350
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_series_analysis() -> None:
    """Render simple series analysis."""
    
    st.markdown("### 📺 Series Performance")
    
    # Series performance table
    series_data = {
        'Series Name': [
            'Ramadan 2024 - Al Atawla',
            'Ramadan 2024 - Al Hashasheen', 
            'Drama Series Collection',
            'Comedy Shows',
            'Action Movies'
        ],
        'Episodes': [30, 30, 45, 25, 38],
        'Success Rate': ['98.5%', '96.2%', '94.8%', '99.1%', '92.3%'],
        'Avg Response': ['1.8s', '2.1s', '2.5s', '1.6s', '3.2s'],
        'Status': ['Excellent', 'Good', 'Good', 'Excellent', 'Warning']
    }
    
    df = pd.DataFrame(series_data)
    st.dataframe(df, use_container_width=True)
    
    # Series health chart
    st.markdown("### Series Health Comparison")
    
    series_names = ['Ramadan 2024', 'Drama Series', 'Comedy Shows', 'Action Movies']
    health_scores = [98, 95, 99, 92]
    
    fig = go.Figure(data=[go.Bar(
        x=series_names,
        y=health_scores,
        marker_color=[
            Colors.SUCCESS_GREEN if score >= 95 else 
            Colors.PRIMARY_BLUE if score >= 90 else 
            Colors.WARNING_YELLOW 
            for score in health_scores
        ],
        text=[f'{score}%' for score in health_scores],
        textposition='outside'
    )])
    
    fig.update_layout(
        yaxis_title="Health Score (%)",
        yaxis=dict(range=[0, 105]),
        font=dict(color="#000000", size=14),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=350
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_reports_section() -> None:
    """Render simple reports section."""
    
    st.markdown("### 📄 Available Reports")
    
    # Report templates
    reports = [
        {
            "name": "📊 Performance Summary",
            "description": "High-level overview of system performance",
            "last_generated": "2 hours ago"
        },
        {
            "name": "📺 Series Analysis", 
            "description": "Detailed analysis of all series",
            "last_generated": "1 day ago"
        },
        {
            "name": "⚠️ Error Analysis",
            "description": "Breakdown of errors and issues",
            "last_generated": "6 hours ago"
        },
        {
            "name": "📈 Trend Report",
            "description": "Performance trends over time",
            "last_generated": "4 hours ago"
        }
    ]
    
    for i, report in enumerate(reports):
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"**{report['name']}**")
            st.caption(report['description'])
            st.caption(f"Last generated: {report['last_generated']}")
        
        with col2:
            if st.button("📄 Generate", key=f"gen_{i}", type="primary"):
                st.success(f"Generating {report['name']}...")
        
        with col3:
            if st.button("📥 Download", key=f"dl_{i}", type="secondary"):
                st.info("Download started...")
        
        st.markdown("---")
    
    # Quick export
    st.markdown("### 📤 Quick Export")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export CSV", type="primary"):
            st.success("CSV export started...")
    
    with col2:
        if st.button("📄 Export PDF", type="primary"):
            st.success("PDF export started...")
    
    with col3:
        if st.button("📈 Export Excel", type="primary"):
            st.success("Excel export started...")






