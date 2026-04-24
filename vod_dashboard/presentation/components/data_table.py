"""
Beautiful data table component with professional styling.
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional
from shared.constants.colors import Colors


class DataTable:
    """
    Professional data table component with sorting, filtering, and styling.
    
    Provides consistent table displays throughout the dashboard.
    """
    
    @staticmethod
    def render(
        data: pd.DataFrame,
        title: Optional[str] = None,
        show_index: bool = False,
        height: Optional[int] = None,
        use_container_width: bool = True
    ) -> None:
        """
        Render a beautiful data table.
        
        Args:
            data: DataFrame to display
            title: Optional table title
            show_index: Whether to show row indices
            height: Optional table height
            use_container_width: Whether to use full container width
        """
        
        if title:
            st.subheader(title)
        
        # Style the dataframe
        styled_df = data.style.set_properties(**{
            'background-color': Colors.BACKGROUND_CARD,
            'color': Colors.TEXT_PRIMARY,
            'border-color': Colors.BORDER_LIGHT
        })
        
        st.dataframe(
            styled_df,
            use_container_width=use_container_width,
            height=height,
            hide_index=not show_index
        )
    
    @staticmethod
    def render_with_status(
        data: pd.DataFrame,
        status_column: str,
        title: Optional[str] = None,
        show_index: bool = False
    ) -> None:
        """
        Render a data table with status-based row coloring.
        
        Args:
            data: DataFrame to display
            status_column: Column name containing status values
            title: Optional table title
            show_index: Whether to show row indices
        """
        
        if title:
            st.subheader(title)
        
        def style_status_row(row):
            """Style rows based on status."""
            status = row[status_column].lower() if status_column in row else ""
            
            if status in ['healthy', 'success', 'completed', 'working']:
                return [f'background-color: rgba(16, 185, 129, 0.1)'] * len(row)
            elif status in ['warning', 'slow', 'attention']:
                return [f'background-color: rgba(245, 158, 11, 0.1)'] * len(row)
            elif status in ['error', 'failed', 'critical']:
                return [f'background-color: rgba(239, 68, 68, 0.1)'] * len(row)
            else:
                return [''] * len(row)
        
        styled_df = data.style.apply(style_status_row, axis=1)
        
        st.dataframe(
            styled_df,
            use_container_width=True,
            hide_index=not show_index
        )
    
    @staticmethod
    def render_metrics_table(
        metrics: List[Dict[str, Any]],
        title: Optional[str] = None
    ) -> None:
        """
        Render a table specifically for metrics data.
        
        Args:
            metrics: List of metric dictionaries
            title: Optional table title
        """
        
        if not metrics:
            st.info("No metrics data available")
            return
        
        df = pd.DataFrame(metrics)
        
        if title:
            st.subheader(title)
        
        # Style metrics table
        def style_metric_values(val):
            """Style metric values based on type."""
            if isinstance(val, (int, float)):
                if val > 0:
                    return f'color: {Colors.SUCCESS_GREEN}; font-weight: bold'
                elif val < 0:
                    return f'color: {Colors.ERROR_RED}; font-weight: bold'
            return ''
        
        styled_df = df.style.applymap(style_metric_values)
        
        st.dataframe(styled_df, use_container_width=True)
    
    @staticmethod
    def render_paginated_table(
        data: pd.DataFrame,
        page_size: int = 25,
        title: Optional[str] = None
    ) -> None:
        """
        Render a paginated data table for large datasets.
        
        Args:
            data: DataFrame to display
            page_size: Number of rows per page
            title: Optional table title
        """
        
        if title:
            st.subheader(title)
        
        if len(data) <= page_size:
            # No pagination needed
            DataTable.render(data)
            return
        
        # Calculate pagination
        total_pages = len(data) // page_size + (1 if len(data) % page_size > 0 else 0)
        
        # Page selector
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            page = st.selectbox(
                "Page",
                range(1, total_pages + 1),
                format_func=lambda x: f"Page {x} of {total_pages}"
            )
        
        # Calculate slice
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_data = data.iloc[start_idx:end_idx]
        
        # Display page data
        DataTable.render(page_data)
        
        # Show pagination info
        st.caption(f"Showing {start_idx + 1}-{min(end_idx, len(data))} of {len(data)} rows")






