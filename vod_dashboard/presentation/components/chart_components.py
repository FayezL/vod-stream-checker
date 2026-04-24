"""
Chart components for beautiful data visualizations.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List, Dict, Any, Optional
from shared.constants.colors import Colors, UITheme


class ChartComponents:
    """
    Beautiful chart components using Plotly with professional styling.
    
    Provides consistent, reusable chart components for the dashboard.
    """
    
    @staticmethod
    def render_line_chart(
        data: pd.DataFrame,
        x_column: str,
        y_column: str,
        title: str,
        color: str = Colors.PRIMARY_BLUE,
        height: int = 400
    ) -> None:
        """
        Render a beautiful line chart.
        
        Args:
            data: DataFrame with chart data
            x_column: Column name for X-axis
            y_column: Column name for Y-axis
            title: Chart title
            color: Line color
            height: Chart height in pixels
        """
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=data[x_column],
            y=data[y_column],
            mode='lines+markers',
            name=y_column,
            line=dict(color=color, width=3),
            marker=dict(color=color, size=6),
            fill='tonexty',
            fillcolor=f'rgba({color[1:3]}, {color[3:5]}, {color[5:7]}, 0.1)'
        ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_column,
            yaxis_title=y_column,
            **UITheme.get_plotly_theme()['layout'],
            height=height
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def render_bar_chart(
        data: pd.DataFrame,
        x_column: str,
        y_column: str,
        title: str,
        color: str = Colors.PRIMARY_BLUE,
        height: int = 400
    ) -> None:
        """
        Render a beautiful bar chart.
        
        Args:
            data: DataFrame with chart data
            x_column: Column name for X-axis
            y_column: Column name for Y-axis
            title: Chart title
            color: Bar color
            height: Chart height in pixels
        """
        
        fig = go.Figure(data=[go.Bar(
            x=data[x_column],
            y=data[y_column],
            marker_color=color,
            opacity=0.8
        )])
        
        fig.update_layout(
            title=title,
            xaxis_title=x_column,
            yaxis_title=y_column,
            **UITheme.get_plotly_theme()['layout'],
            height=height
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def render_pie_chart(
        labels: List[str],
        values: List[float],
        title: str,
        colors: Optional[List[str]] = None,
        height: int = 400
    ) -> None:
        """
        Render a beautiful pie chart.
        
        Args:
            labels: Labels for pie slices
            values: Values for pie slices
            title: Chart title
            colors: Custom colors for slices
            height: Chart height in pixels
        """
        
        if colors is None:
            colors = [
                Colors.PRIMARY_BLUE,
                Colors.SECONDARY_BLUE,
                Colors.SUCCESS_GREEN,
                Colors.WARNING_YELLOW,
                Colors.ERROR_RED
            ]
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            hole=0.4,
            marker_colors=colors
        )])
        
        fig.update_layout(
            title=title,
            **UITheme.get_plotly_theme()['layout'],
            height=height
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def render_heatmap(
        data: List[List[float]],
        x_labels: List[str],
        y_labels: List[str],
        title: str,
        colorscale: str = 'Blues',
        height: int = 400
    ) -> None:
        """
        Render a beautiful heatmap.
        
        Args:
            data: 2D array of values
            x_labels: Labels for X-axis
            y_labels: Labels for Y-axis
            title: Chart title
            colorscale: Plotly colorscale name
            height: Chart height in pixels
        """
        
        fig = go.Figure(data=go.Heatmap(
            z=data,
            x=x_labels,
            y=y_labels,
            colorscale=colorscale,
            showscale=True
        ))
        
        fig.update_layout(
            title=title,
            **UITheme.get_plotly_theme()['layout'],
            height=height
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def render_gauge_chart(
        value: float,
        title: str,
        min_value: float = 0,
        max_value: float = 100,
        color: str = Colors.PRIMARY_BLUE,
        height: int = 300
    ) -> None:
        """
        Render a beautiful gauge chart.
        
        Args:
            value: Current value
            title: Chart title
            min_value: Minimum value
            max_value: Maximum value
            color: Gauge color
            height: Chart height in pixels
        """
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=value,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': title},
            gauge={
                'axis': {'range': [None, max_value]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, max_value * 0.5], 'color': Colors.GRAY_200},
                    {'range': [max_value * 0.5, max_value * 0.8], 'color': Colors.GRAY_300}
                ],
                'threshold': {
                    'line': {'color': Colors.ERROR_RED, 'width': 4},
                    'thickness': 0.75,
                    'value': max_value * 0.9
                }
            }
        ))
        
        fig.update_layout(
            **UITheme.get_plotly_theme()['layout'],
            height=height
        )
        
        st.plotly_chart(fig, use_container_width=True)






