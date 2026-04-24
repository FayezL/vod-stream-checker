"""
Reports page for VOD Dashboard.
Displays and manages VOD check reports.
"""

import streamlit as st
import os
import glob
from datetime import datetime
from typing import List, Dict, Optional
from shared.constants.colors import Colors

def render() -> None:
    """Render the reports page."""
    
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="color: #000000; font-size: 2.5rem; font-weight: 900;">📄 VOD Reports</h1>
        <p style="color: #404040; font-size: 1.2rem; font-weight: 600;">View and manage VOD check reports</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get reports
    reports = get_available_reports()
    
    # Display reports
    if reports:
        st.markdown("### 📊 Available Reports")
        
        # Group reports by date
        reports_by_date = {}
        for report in reports:
            date = report['date'].strftime("%Y-%m-%d")
            if date not in reports_by_date:
                reports_by_date[date] = []
            reports_by_date[date].append(report)
        
        # Display reports by date
        for date, date_reports in reports_by_date.items():
            st.markdown(f"#### 📅 {date}")
            
            for report in date_reports:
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
                                📅 {report['date'].strftime("%Y-%m-%d %H:%M:%S")} | 📁 {report['size']}
                            </p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Action buttons
                col1, col2, col3 = st.columns([1, 1, 1])
                
                with col1:
                    if st.button("📄 View", key=f"view_{report['id']}", type="primary"):
                        try:
                            import webbrowser
                            webbrowser.open(report['path'])
                            st.success(f"Opening {report['name']}...")
                        except Exception as e:
                            st.error(f"Failed to open report: {e}")
                
                with col2:
                    if st.button("📥 Download", key=f"dl_{report['id']}", type="secondary"):
                        try:
                            import shutil
                            
                            # Create downloads directory if it doesn't exist
                            downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
                            os.makedirs(downloads_dir, exist_ok=True)
                            
                            # Copy report to downloads
                            dest_path = os.path.join(downloads_dir, os.path.basename(report['path']))
                            shutil.copy2(report['path'], dest_path)
                            st.success(f"Report downloaded to: {dest_path}")
                        except Exception as e:
                            st.error(f"Failed to download report: {e}")
                
                with col3:
                    if st.button("🗑️ Delete", key=f"del_{report['id']}", type="secondary"):
                        try:
                            # Delete the actual file
                            if os.path.exists(report['path']):
                                os.remove(report['path'])
                                st.success(f"Deleted {report['name']}")
                                st.rerun()
                            else:
                                st.error("Report file not found")
                        except Exception as e:
                            st.error(f"Failed to delete report: {e}")
    else:
        st.info("📄 No reports available. Run some VOD checks to generate reports!")
    
    # Report management
    st.markdown("---")
    st.markdown("### ⚙️ Report Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗑️ Clear All Reports", type="secondary"):
            if st.checkbox("⚠️ Confirm delete all reports"):
                try:
                    for report in reports:
                        if os.path.exists(report['path']):
                            os.remove(report['path'])
                    st.success("All reports deleted!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to delete reports: {e}")
    
    with col2:
        if st.button("📥 Export All Reports", type="secondary"):
            try:
                import shutil
                import zipfile
                from datetime import datetime
                
                # Create exports directory
                downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
                exports_dir = os.path.join(downloads_dir, "vod_reports")
                os.makedirs(exports_dir, exist_ok=True)
                
                # Create zip file
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                zip_path = os.path.join(exports_dir, f"vod_reports_{timestamp}.zip")
                
                with zipfile.ZipFile(zip_path, 'w') as zipf:
                    for report in reports:
                        if os.path.exists(report['path']):
                            zipf.write(report['path'], os.path.basename(report['path']))
                
                st.success(f"Reports exported to: {zip_path}")
            except Exception as e:
                st.error(f"Failed to export reports: {e}")

def get_available_reports() -> List[Dict]:
    """Get list of available reports."""
    try:
        # Get path to VOD checker
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        custom_paths_dir = os.path.join(os.path.dirname(current_dir), "custom_paths_vod_checker")
        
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
                        date_str = date_part[:8]  # YYYYMMDD
                        date = datetime.strptime(date_str, "%Y%m%d")
                        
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
                            'description': f"Generated on {date.strftime('%Y-%m-%d')}",
                            'date': date,
                            'size': size_str,
                            'path': report_file
                        })
                
            except Exception:
                continue
        
        # Sort by date (newest first)
        reports.sort(key=lambda x: x['date'], reverse=True)
        return reports
        
    except Exception as e:
        st.error(f"Error getting reports: {e}")
        return []




