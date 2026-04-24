"""
Status indicator component for showing system and job status.
"""

import streamlit as st
from typing import Optional
from shared.constants.colors import Colors


class StatusIndicator:
    """
    Professional status indicator component with color coding.
    
    Shows status with appropriate colors and styling.
    """
    
    @staticmethod
    def render(
        status: str,
        label: Optional[str] = None,
        show_icon: bool = True,
        size: str = "normal"  # "small", "normal", "large"
    ) -> None:
        """
        Render a status indicator with appropriate styling.
        
        Args:
            status: Status value ("healthy", "warning", "error", "running", "completed", etc.)
            label: Optional custom label (defaults to status)
            show_icon: Whether to show status icon
            size: Size of the indicator
        """
        
        # Normalize status for consistent styling
        status_lower = status.lower()
        display_label = label or status.title()
        
        # Determine status class and icon
        if status_lower in ["healthy", "success", "completed", "working", "online"]:
            status_class = "healthy"
            icon = "✅" if show_icon else ""
        elif status_lower in ["warning", "slow", "expiring", "attention"]:
            status_class = "warning" 
            icon = "⚠️" if show_icon else ""
        elif status_lower in ["error", "failed", "critical", "offline", "timeout"]:
            status_class = "error"
            icon = "❌" if show_icon else ""
        elif status_lower in ["running", "checking", "active", "processing"]:
            status_class = "running"
            icon = "🔄" if show_icon else ""
        else:
            status_class = "healthy"
            icon = "ℹ️" if show_icon else ""
        
        # Size-specific styling
        if size == "small":
            font_size = "0.7rem"
            padding = "0.2rem 0.5rem"
        elif size == "large":
            font_size = "0.9rem"
            padding = "0.5rem 1rem"
        else:  # normal
            font_size = "0.8rem"
            padding = "0.25rem 0.75rem"
        
        # Render status indicator
        status_html = f"""
        <div class="status-indicator {status_class}" style="font-size: {font_size}; padding: {padding};">
            {icon} {display_label}
        </div>
        """
        
        st.markdown(status_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_with_pulse(
        status: str,
        label: Optional[str] = None,
        show_icon: bool = True
    ) -> None:
        """
        Render a status indicator with pulsing animation for active states.
        
        Args:
            status: Status value
            label: Optional custom label
            show_icon: Whether to show status icon
        """
        
        status_lower = status.lower()
        pulse_class = "pulse" if status_lower in ["running", "checking", "active", "processing"] else ""
        
        display_label = label or status.title()
        
        # Determine status class and icon
        if status_lower in ["healthy", "success", "completed", "working", "online"]:
            status_class = "healthy"
            icon = "✅" if show_icon else ""
        elif status_lower in ["warning", "slow", "expiring", "attention"]:
            status_class = "warning"
            icon = "⚠️" if show_icon else ""
        elif status_lower in ["error", "failed", "critical", "offline", "timeout"]:
            status_class = "error"
            icon = "❌" if show_icon else ""
        elif status_lower in ["running", "checking", "active", "processing"]:
            status_class = "running"
            icon = "🔄" if show_icon else ""
        else:
            status_class = "healthy"
            icon = "ℹ️" if show_icon else ""
        
        # Render with pulse animation
        status_html = f"""
        <div class="status-indicator {status_class} {pulse_class}">
            {icon} {display_label}
        </div>
        """
        
        st.markdown(status_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_system_health(health_score: float) -> None:
        """
        Render system health indicator based on health score.
        
        Args:
            health_score: Health score from 0-100
        """
        
        if health_score >= 90:
            status = "Excellent"
            status_class = "healthy"
            icon = "💚"
        elif health_score >= 75:
            status = "Good"
            status_class = "healthy"
            icon = "✅"
        elif health_score >= 50:
            status = "Warning"
            status_class = "warning"
            icon = "⚠️"
        else:
            status = "Critical"
            status_class = "error"
            icon = "🚨"
        
        status_html = f"""
        <div class="status-indicator {status_class}">
            {icon} System Health: {status} ({health_score:.1f}%)
        </div>
        """
        
        st.markdown(status_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_job_status_grid(jobs: list) -> None:
        """
        Render a grid of job status indicators.
        
        Args:
            jobs: List of job dictionaries with 'name' and 'status' keys
        """
        
        if not jobs:
            st.info("No active jobs")
            return
        
        # Create responsive columns based on number of jobs
        num_jobs = len(jobs)
        if num_jobs <= 3:
            cols = st.columns(num_jobs)
        elif num_jobs <= 6:
            cols = st.columns(3)
        else:
            cols = st.columns(4)
        
        for i, job in enumerate(jobs):
            with cols[i % len(cols)]:
                st.markdown(f"**{job['name']}**")
                StatusIndicator.render_with_pulse(
                    status=job['status'],
                    show_icon=True
                )






