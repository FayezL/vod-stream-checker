"""
Beautiful progress bar component with animations and styling.
"""

import streamlit as st
from typing import Optional
from shared.constants.colors import Colors


class ProgressBar:
    """
    Professional progress bar component with smooth animations.
    
    Features customizable colors, labels, and styling.
    """
    
    @staticmethod
    def render(
        progress: float,
        label: Optional[str] = None,
        show_percentage: bool = True,
        color_theme: str = "primary",
        height: int = 8,
        animated: bool = True
    ) -> None:
        """
        Render a beautiful progress bar.
        
        Args:
            progress: Progress value (0-100)
            label: Optional label text
            show_percentage: Whether to show percentage text
            color_theme: Color theme ("primary", "success", "warning", "error")
            height: Height of progress bar in pixels
            animated: Whether to show smooth animation
        """
        
        # Ensure progress is within bounds
        progress = max(0.0, min(100.0, progress))
        
        # Determine color class based on theme
        if color_theme == "success":
            bar_class = "success"
        elif color_theme == "warning":
            bar_class = "warning"
        elif color_theme == "error":
            bar_class = "error"
        else:
            bar_class = ""
        
        # Build label HTML
        label_html = ""
        if label or show_percentage:
            label_parts = []
            if label:
                label_parts.append(label)
            if show_percentage:
                label_parts.append(f"{progress:.1f}%")
            
            label_text = " - ".join(label_parts)
            label_html = f'<div style="margin-bottom: 0.5rem; font-weight: 500; color: {Colors.TEXT_SECONDARY};">{label_text}</div>'
        
        # Animation class
        animation_class = "animated" if animated else ""
        
        # Render progress bar
        progress_html = f"""
        <div>
            {label_html}
            <div class="progress-container" style="height: {height}px;">
                <div class="progress-bar {bar_class} {animation_class}" style="width: {progress}%;"></div>
            </div>
        </div>
        """
        
        st.markdown(progress_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_multi_progress(
        progress_items: list,
        total_height: int = 20
    ) -> None:
        """
        Render a stacked progress bar with multiple segments.
        
        Args:
            progress_items: List of dicts with 'value', 'label', 'color' keys
            total_height: Total height of the progress bar
        """
        
        if not progress_items:
            return
        
        # Calculate total and percentages
        total_value = sum(item['value'] for item in progress_items)
        
        if total_value == 0:
            return
        
        # Build segments HTML
        segments_html = ""
        for item in progress_items:
            percentage = (item['value'] / total_value) * 100
            color = item.get('color', Colors.PRIMARY_BLUE)
            
            segments_html += f"""
            <div style="
                width: {percentage}%;
                height: 100%;
                background-color: {color};
                display: inline-block;
                transition: all 0.3s ease;
            "></div>
            """
        
        # Build legend HTML
        legend_html = '<div style="display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 0.5rem;">'
        for item in progress_items:
            color = item.get('color', Colors.PRIMARY_BLUE)
            legend_html += f"""
            <div style="display: flex; align-items: center; font-size: 0.85rem;">
                <div style="
                    width: 12px;
                    height: 12px;
                    background-color: {color};
                    border-radius: 2px;
                    margin-right: 0.5rem;
                "></div>
                {item['label']}: {item['value']}
            </div>
            """
        legend_html += '</div>'
        
        # Render multi-progress bar
        multi_progress_html = f"""
        <div>
            <div style="
                width: 100%;
                height: {total_height}px;
                background-color: {Colors.GRAY_200};
                border-radius: 10px;
                overflow: hidden;
                display: flex;
            ">
                {segments_html}
            </div>
            {legend_html}
        </div>
        """
        
        st.markdown(multi_progress_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_circular_progress(
        progress: float,
        size: int = 100,
        label: Optional[str] = None,
        color: str = Colors.PRIMARY_BLUE
    ) -> None:
        """
        Render a circular progress indicator.
        
        Args:
            progress: Progress value (0-100)
            size: Size of the circular progress in pixels
            label: Optional center label
            color: Progress color
        """
        
        # Ensure progress is within bounds
        progress = max(0.0, min(100.0, progress))
        
        # Calculate stroke dash values
        circumference = 2 * 3.14159 * 45  # radius = 45
        stroke_dasharray = circumference
        stroke_dashoffset = circumference - (progress / 100) * circumference
        
        # Center label
        center_label = label or f"{progress:.1f}%"
        
        # Render circular progress
        circular_html = f"""
        <div style="display: flex; justify-content: center; margin: 1rem 0;">
            <div style="position: relative; width: {size}px; height: {size}px;">
                <svg width="{size}" height="{size}" style="transform: rotate(-90deg);">
                    <circle
                        cx="{size//2}"
                        cy="{size//2}"
                        r="45"
                        fill="none"
                        stroke="{Colors.GRAY_200}"
                        stroke-width="8"
                    />
                    <circle
                        cx="{size//2}"
                        cy="{size//2}"
                        r="45"
                        fill="none"
                        stroke="{color}"
                        stroke-width="8"
                        stroke-linecap="round"
                        stroke-dasharray="{stroke_dasharray}"
                        stroke-dashoffset="{stroke_dashoffset}"
                        style="transition: stroke-dashoffset 0.5s ease;"
                    />
                </svg>
                <div style="
                    position: absolute;
                    top: 50%;
                    left: 50%;
                    transform: translate(-50%, -50%);
                    font-weight: 600;
                    font-size: 0.9rem;
                    color: {Colors.TEXT_PRIMARY};
                    text-align: center;
                ">
                    {center_label}
                </div>
            </div>
        </div>
        """
        
        st.markdown(circular_html, unsafe_allow_html=True)






