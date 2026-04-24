"""
Professional metric card component with beautiful styling.
"""

import streamlit as st
from typing import Optional, Union
from shared.constants.colors import Colors


class MetricCard:
    """
    Beautiful metric card component for displaying key statistics.
    
    Features professional styling with hover effects and animations.
    """
    
    @staticmethod
    def render(
        title: str,
        value: Union[str, int, float],
        delta: Optional[str] = None,
        delta_color: Optional[str] = None,
        icon: Optional[str] = None,
        help_text: Optional[str] = None,
        color_theme: str = "primary"
    ) -> None:
        """
        Render a beautiful metric card.
        
        Args:
            title: Card title/label
            value: Main metric value to display
            delta: Optional change indicator (e.g., "+5.2%")
            delta_color: Color for delta ("positive", "negative", or None)
            icon: Optional emoji icon
            help_text: Optional tooltip text
            color_theme: Color theme ("primary", "success", "warning", "error")
        """
        
        # Determine colors based on theme
        if color_theme == "success":
            value_color = Colors.SUCCESS_GREEN
            accent_color = Colors.SUCCESS_GREEN_LIGHT
        elif color_theme == "warning":
            value_color = Colors.WARNING_YELLOW
            accent_color = Colors.WARNING_YELLOW_LIGHT
        elif color_theme == "error":
            value_color = Colors.ERROR_RED
            accent_color = Colors.ERROR_RED_LIGHT
        else:  # primary
            value_color = Colors.PRIMARY_BLUE
            accent_color = Colors.PRIMARY_BLUE_LIGHT
        
        # Format value for display
        if isinstance(value, float):
            if value >= 1000:
                formatted_value = f"{value:,.1f}"
            else:
                formatted_value = f"{value:.1f}"
        elif isinstance(value, int):
            formatted_value = f"{value:,}"
        else:
            formatted_value = str(value)
        
        # Build delta HTML
        delta_html = ""
        if delta:
            delta_class = ""
            if delta_color == "positive":
                delta_class = "positive"
            elif delta_color == "negative":
                delta_class = "negative"
            
            delta_html = f'<div class="metric-delta {delta_class}">{delta}</div>'
        
        # Build icon HTML
        icon_html = f'<span style="margin-right: 0.5rem; font-size: 1.5rem;">{icon}</span>' if icon else ""
        
        # Render the card
        card_html = f"""
        <div class="metric-card slide-in">
            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                {icon_html}
                <div class="metric-label">{title}</div>
            </div>
            <div class="metric-value" style="color: {value_color};">{formatted_value}</div>
            {delta_html}
        </div>
        """
        
        if help_text:
            st.markdown(card_html, help=help_text, unsafe_allow_html=True)
        else:
            st.markdown(card_html, unsafe_allow_html=True)
    
    @staticmethod
    def render_grid(metrics: list, columns: int = 4) -> None:
        """
        Render multiple metric cards in a responsive grid.
        
        Args:
            metrics: List of metric dictionaries
            columns: Number of columns in the grid
        """
        
        cols = st.columns(columns)
        
        for i, metric in enumerate(metrics):
            with cols[i % columns]:
                MetricCard.render(**metric)
    
    @staticmethod
    def render_comparison_card(
        title: str,
        current_value: Union[str, int, float],
        previous_value: Union[str, int, float],
        icon: Optional[str] = None,
        format_type: str = "number"  # "number", "percentage", "time"
    ) -> None:
        """
        Render a comparison metric card showing current vs previous values.
        
        Args:
            title: Card title
            current_value: Current period value
            previous_value: Previous period value  
            icon: Optional emoji icon
            format_type: How to format the values
        """
        
        # Calculate change
        if isinstance(current_value, (int, float)) and isinstance(previous_value, (int, float)):
            if previous_value != 0:
                change_percent = ((current_value - previous_value) / previous_value) * 100
                delta = f"{change_percent:+.1f}%"
                delta_color = "positive" if change_percent > 0 else "negative" if change_percent < 0 else None
            else:
                delta = "New"
                delta_color = "positive"
        else:
            delta = None
            delta_color = None
        
        # Format values based on type
        if format_type == "percentage":
            formatted_current = f"{current_value:.1f}%"
        elif format_type == "time":
            formatted_current = f"{current_value:.2f}s"
        else:
            formatted_current = current_value
        
        MetricCard.render(
            title=title,
            value=formatted_current,
            delta=delta,
            delta_color=delta_color,
            icon=icon
        )






