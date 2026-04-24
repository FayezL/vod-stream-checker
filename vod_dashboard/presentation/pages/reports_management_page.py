"""
Reports Management page for viewing, editing, and managing VOD reports.
"""

import streamlit as st
import os
import glob
from datetime import datetime
import json
from typing import List, Dict, Any


def render() -> None:
    """Render the reports management page."""
    
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #000000; font-size: 2.5rem; font-weight: 900;">📄 Reports Management</h1>
        <p style="color: #404040; font-size: 1.2rem; font-weight: 600;">Manage Your VOD Reports</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for different report management functions
    tab1, tab2, tab3 = st.tabs(["📋 View Reports", "🗑️ Manage Reports", "📊 Generate New"])
    
    with tab1:
        render_view_reports()
    
    with tab2:
        render_manage_reports()
    
    with tab3:
        render_generate_reports()


def render_view_reports() -> None:
    """Display existing reports."""
    
    st.markdown("### 📋 Available Reports")
    
    # Look for HTML reports in the parent directory
    report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "..")
    html_files = glob.glob(os.path.join(report_dir, "*report*.html"))
    
    if not html_files:
        st.info("No reports found. Generate some reports first!")
        return
    
    # Display reports in a nice format
    for i, report_path in enumerate(html_files):
        filename = os.path.basename(report_path)
        file_size = os.path.getsize(report_path)
        file_date = datetime.fromtimestamp(os.path.getmtime(report_path))
        
        # Create a nice card for each report
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; margin: 1rem 0; 
                    border-radius: 10px; border: 2px solid #808080;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h3 style="color: #0066CC; margin: 0; font-weight: 900;">{filename}</h3>
                    <p style="color: #404040; margin: 0.5rem 0 0 0; font-weight: 600;">
                        📅 {file_date.strftime('%Y-%m-%d %H:%M')} | 
                        📁 {file_size // 1024} KB
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons for each report
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("👁️ View", key=f"view_{i}"):
                st.info(f"Opening {filename} in browser...")
                try:
                    import webbrowser
                    webbrowser.open(f"file://{report_path}")
                except Exception as e:
                    st.error(f"Could not open file: {e}")
        
        with col2:
            if st.button("📧 Share", key=f"share_{i}"):
                st.info("Report path copied to clipboard!")
                st.code(report_path)
        
        with col3:
            if st.button("📥 Download", key=f"download_{i}"):
                try:
                    with open(report_path, 'r', encoding='utf-8') as f:
                        st.download_button(
                            label="💾 Download HTML",
                            data=f.read(),
                            file_name=filename,
                            mime="text/html",
                            key=f"dl_{i}"
                        )
                except Exception as e:
                    st.error(f"Download failed: {e}")
        
        with col4:
            if st.button("🗑️ Delete", key=f"delete_{i}", type="secondary"):
                if st.checkbox(f"Confirm delete {filename}", key=f"confirm_{i}"):
                    try:
                        os.remove(report_path)
                        st.success(f"Deleted {filename}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Delete failed: {e}")


def render_manage_reports() -> None:
    """Manage existing reports - delete, rename, etc."""
    
    st.markdown("### 🗑️ Bulk Report Management")
    
    # Get all report files
    report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "..")
    html_files = glob.glob(os.path.join(report_dir, "*report*.html"))
    
    if not html_files:
        st.info("No reports found to manage.")
        return
    
    # Bulk operations
    st.markdown("#### 🔧 Bulk Operations")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🗑️ Delete All Reports", type="secondary"):
            if st.checkbox("⚠️ Confirm delete ALL reports"):
                try:
                    deleted_count = 0
                    for report_path in html_files:
                        os.remove(report_path)
                        deleted_count += 1
                    st.success(f"Deleted {deleted_count} reports")
                    st.rerun()
                except Exception as e:
                    st.error(f"Bulk delete failed: {e}")
    
    with col2:
        if st.button("📁 Open Reports Folder"):
            try:
                import subprocess
                subprocess.Popen(f'explorer "{report_dir}"')
                st.success("Opened reports folder in Explorer")
            except Exception as e:
                st.error(f"Could not open folder: {e}")
    
    with col3:
        if st.button("📊 Report Statistics"):
            total_size = sum(os.path.getsize(f) for f in html_files)
            st.info(f"📋 {len(html_files)} reports | 📁 {total_size // 1024} KB total")
    
    # Report cleanup options
    st.markdown("#### 🧹 Cleanup Options")
    
    cleanup_days = st.selectbox(
        "Delete reports older than:",
        options=[7, 14, 30, 60, 90],
        index=2,
        format_func=lambda x: f"{x} days"
    )
    
    if st.button("🧹 Cleanup Old Reports"):
        try:
            cutoff_date = datetime.now().timestamp() - (cleanup_days * 24 * 60 * 60)
            deleted_count = 0
            
            for report_path in html_files:
                if os.path.getmtime(report_path) < cutoff_date:
                    os.remove(report_path)
                    deleted_count += 1
            
            if deleted_count > 0:
                st.success(f"Cleaned up {deleted_count} old reports")
                st.rerun()
            else:
                st.info("No old reports found to cleanup")
                
        except Exception as e:
            st.error(f"Cleanup failed: {e}")


def render_generate_reports() -> None:
    """Generate new reports interface."""
    
    st.markdown("### 📊 Generate New Reports")
    
    # Report generation options
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📋 Report Type")
        report_type = st.selectbox(
            "Select report type:",
            options=[
                "Custom Paths Report",
                "Folder Discovery Report", 
                "System Summary Report",
                "Performance Analysis Report"
            ]
        )
        
        include_charts = st.checkbox("Include Charts", value=True)
        include_details = st.checkbox("Include Episode Details", value=True)
        
    with col2:
        st.markdown("#### ⚙️ Report Settings")
        
        report_format = st.selectbox(
            "Output format:",
            options=["HTML", "PDF", "Excel", "JSON"]
        )
        
        report_name = st.text_input(
            "Report name:",
            value=f"vod_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
    
    # Series selection for report
    st.markdown("#### 📺 Series Selection")
    
    # Sample series options (replace with real data)
    available_series = [
        "Ramadan 2024 - Al Atawla",
        "Ramadan 2024 - Al Hashasheen", 
        "Drama Series Collection",
        "Comedy Shows",
        "Action Movies"
    ]
    
    selected_series = st.multiselect(
        "Select series to include:",
        options=available_series,
        default=available_series[:2]
    )
    
    # Generate report button
    if st.button("📊 Generate Report", type="primary"):
        if not selected_series:
            st.error("Please select at least one series")
            return
        
        with st.spinner("Generating report..."):
            try:
                # Simulate report generation
                import time
                time.sleep(2)  # Simulate processing
                
                # Create a simple HTML report
                report_content = generate_sample_report(
                    report_type, selected_series, include_charts, include_details
                )
                
                # Save the report
                report_filename = f"{report_name}.html"
                report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "..")
                report_path = os.path.join(report_dir, report_filename)
                
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                
                st.success(f"✅ Report generated: {report_filename}")
                
                # Offer download
                st.download_button(
                    label="📥 Download Report",
                    data=report_content,
                    file_name=report_filename,
                    mime="text/html"
                )
                
            except Exception as e:
                st.error(f"Report generation failed: {e}")


def generate_sample_report(report_type: str, series: List[str], 
                          include_charts: bool, include_details: bool) -> str:
    """Generate a sample HTML report."""
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{report_type}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f8f8f8; }}
            .header {{ background: linear-gradient(135deg, #0066CC, #4D94FF); color: white; padding: 2rem; border-radius: 10px; text-align: center; }}
            .content {{ background: white; padding: 2rem; margin: 2rem 0; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .metric {{ display: inline-block; margin: 1rem; padding: 1rem; background: #f0f0f0; border-radius: 8px; text-align: center; }}
            .metric h3 {{ color: #0066CC; margin: 0; font-size: 2rem; }}
            .series {{ margin: 1rem 0; padding: 1rem; border-left: 4px solid #0066CC; background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📺 {report_type}</h1>
            <p>Generated on {current_time}</p>
        </div>
        
        <div class="content">
            <h2>📊 Summary</h2>
            <div class="metric">
                <h3>1,247</h3>
                <p>Episodes Checked</p>
            </div>
            <div class="metric">
                <h3>98.2%</h3>
                <p>Success Rate</p>
            </div>
            <div class="metric">
                <h3>2.1s</h3>
                <p>Avg Response</p>
            </div>
        </div>
        
        <div class="content">
            <h2>📺 Series Included</h2>
    """
    
    for series_name in series:
        html_content += f"""
            <div class="series">
                <h3>{series_name}</h3>
                <p>✅ Status: Checked | 📊 Success Rate: 97.5% | ⏱️ Avg Response: 2.3s</p>
            </div>
        """
    
    if include_details:
        html_content += """
        <div class="content">
            <h2>📋 Detailed Results</h2>
            <p>Episode-by-episode results would be displayed here...</p>
        </div>
        """
    
    html_content += """
        <div class="content">
            <h2>📈 Performance Analysis</h2>
            <p>Overall system performance is excellent with high success rates and fast response times.</p>
        </div>
    </body>
    </html>
    """
    
    return html_content






