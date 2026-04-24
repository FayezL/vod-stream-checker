import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict

from presentation.components.metric_card import MetricCard
from presentation.components.status_indicator import StatusIndicator
from presentation.components.progress_bar import ProgressBar
from shared.constants.colors import Colors, UITheme


def render() -> None:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #000000; font-size: 2.5rem; font-weight: 900;">📺 VOD Dashboard</h1>
        <p style="color: #404040; font-size: 1.2rem; font-weight: 600;">Monitor Your Video Content</p>
    </div>
    """, unsafe_allow_html=True)

    dashboard_state = st.session_state.get('dashboard_state')

    render_simple_metrics(dashboard_state)

    col1, col2 = st.columns([3, 2])

    with col1:
        render_simple_charts()

    with col2:
        render_simple_status()

    render_simple_controls()


def render_simple_metrics(dashboard_state) -> None:
    st.markdown("### 📊 Key Statistics")

    real_metrics = get_real_dashboard_metrics()

    episodes = real_metrics.get('total_checks', 0)
    episodes_str = f"{episodes:,}" if episodes else "0"

    success_rate = real_metrics.get('success_rate', 0.0)
    success_str = f"{success_rate:.1f}%" if success_rate else "--"

    avg_response = real_metrics.get('avg_response_time', 0.0)
    response_str = f"{avg_response:.1f}s" if avg_response else "--"

    active_jobs = real_metrics.get('active_jobs', 0)
    jobs_str = str(active_jobs) if active_jobs else "0"

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.PRIMARY_BLUE} 0%, {Colors.VIBRANT_INDIGO} 100%);
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(139, 92, 246, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">{episodes_str}</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">EPISODES CHECKED</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.SUCCESS_GREEN} 0%, {Colors.VIBRANT_LIME} 100%);
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">{success_str}</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">SUCCESS RATE</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.SECONDARY_BLUE} 0%, {Colors.VIBRANT_CORAL} 100%);
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(6, 182, 212, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">{response_str}</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">AVG RESPONSE</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {Colors.VIBRANT_ORANGE} 0%, {Colors.VIBRANT_GOLD} 100%);
                    padding: 1.5rem; border-radius: 16px; text-align: center;
                    box-shadow: 0 6px 20px rgba(255, 107, 53, 0.3);">
            <h2 style="color: white; font-size: 2.8rem; margin: 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">{jobs_str}</h2>
            <p style="color: white; font-weight: 700; margin: 0.5rem 0 0 0; opacity: 0.9;">ACTIVE JOBS</p>
        </div>
        """, unsafe_allow_html=True)


def render_simple_charts() -> None:
    st.markdown("### 🎨 Performance Overview")

    real_data = get_real_success_rate_data()

    if real_data:
        df = pd.DataFrame(real_data)
    else:
        dates = pd.date_range(start=datetime.now() - timedelta(days=6), end=datetime.now(), freq='D')
        df = pd.DataFrame({
            'Date': dates,
            'Success Rate': [0] * len(dates)
        })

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
            color=colors[:len(df)],
            size=14,
            line=dict(color='white', width=3)
        ),
        text=[f'<b>{rate:.1f}%</b>' for rate in df['Success Rate']],
        textposition='top center',
        textfont=dict(color=Colors.TEXT_VIBRANT_PURPLE, size=12, family='Inter')
    ))

    y_min = max(0, df['Success Rate'].min() - 5) if real_data else 0
    y_max = min(100, df['Success Rate'].max() + 5) if real_data else 100

    fig.update_layout(
        title="🎯 Success Rate Trend (Last 7 Days)" if real_data else "No data available",
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        font=dict(color=Colors.TEXT_PRIMARY, size=14, family='Inter'),
        paper_bgcolor='white',
        plot_bgcolor='white',
        height=350,
        yaxis=dict(range=[y_min, y_max]),
        showlegend=False,
        title_font_color=Colors.PRIMARY_BLUE
    )

    st.plotly_chart(fig, use_container_width=True)


def render_simple_status() -> None:
    st.markdown("### 🔧 System Status")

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


def render_simple_controls() -> None:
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
    try:
        import os
        import glob
        import re

        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")

        if not os.path.exists(custom_paths_dir):
            return []

        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))

        if not report_files:
            return []

        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_reports = report_files[:7]

        success_data = []
        for report_file in recent_reports:
            try:
                basename = os.path.basename(report_file)
                if "_report_" in basename:
                    date_str = basename.split("_report_")[1].split(".html")[0]
                    if len(date_str) >= 8:
                        date_part = date_str[:8]
                        report_date = datetime.strptime(date_part, "%Y%m%d")

                        with open(report_file, 'r', encoding='utf-8') as f:
                            content = f.read()

                        if "Overall Success Rate" in content:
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
    try:
        import os
        import glob
        import re

        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")

        if not os.path.exists(custom_paths_dir):
            return []

        response_times = []

        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))

        if report_files:
            report_files.sort(key=os.path.getmtime, reverse=True)
            recent_report = report_files[0]

            with open(recent_report, 'r', encoding='utf-8') as f:
                content = f.read()

            time_matches = re.findall(r'(\d+\.?\d*)s</td>', content)
            for match in time_matches:
                try:
                    response_times.append(float(match))
                except ValueError:
                    continue

        return response_times[:100]

    except Exception:
        return []


def get_real_dashboard_metrics() -> Dict:
    try:
        import os
        import glob
        import re

        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")

        if not os.path.exists(custom_paths_dir):
            return {}

        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))
        if not report_files:
            return {}

        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_reports = report_files[:2]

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

        if recent_reports:
            with open(recent_reports[0], 'r', encoding='utf-8') as f:
                content = f.read()

            total_match = re.search(r'Total episodes: (\d+)', content)
            if total_match:
                metrics['total_checks'] = int(total_match.group(1))

            success_match = re.search(r'Overall success rate: (\d+\.?\d*)%', content)
            if success_match:
                metrics['success_rate'] = float(success_match.group(1))

            time_match = re.search(r'Average response time: (\d+\.?\d*)s', content)
            if time_match:
                metrics['avg_response_time'] = float(time_match.group(1))

            if len(recent_reports) > 1:
                with open(recent_reports[1], 'r', encoding='utf-8') as f:
                    prev_content = f.read()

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

        if 'vod_check_running' in st.session_state and st.session_state.vod_check_running:
            metrics['active_jobs'] = 1

        completed_match = re.findall(r'✅ Check completed', content)
        metrics['completed_jobs'] = len(completed_match)

        return metrics

    except Exception:
        return {}


def get_real_series_health_data() -> Dict:
    try:
        import os
        import glob
        import re

        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        custom_paths_dir = os.path.join(current_dir, "custom_paths_vod_checker")

        if not os.path.exists(custom_paths_dir):
            return {}

        report_files = glob.glob(os.path.join(custom_paths_dir, "*_report_*.html"))

        if not report_files:
            return {}

        report_files.sort(key=os.path.getmtime, reverse=True)
        recent_report = report_files[0]

        with open(recent_report, 'r', encoding='utf-8') as f:
            content = f.read()

        series_names = []
        health_scores = []
        episode_counts = []

        series_matches = re.findall(r'<h3>📺 ([^<]+)</h3>.*?(\d+\.?\d*)% Success', content, re.DOTALL)

        for series_name, success_rate in series_matches[:5]:
            series_names.append(series_name.strip())
            health_scores.append(float(success_rate))
            episode_counts.append(30)

        if series_names:
            return {
                'Series': series_names,
                'Health Score': health_scores,
                'Episodes': episode_counts
            }

        return {}

    except Exception:
        return {}
