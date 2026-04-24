"""
Professional color scheme for VOD Dashboard.
Beautiful blue theme with accessibility considerations.
"""

from typing import Dict, Any


class Colors:
    """
    Rotated vibrant color palette for VOD Dashboard.
    
    Enhanced with more colorful and visible text colors.
    """
    
    # Primary colors - Rotated to vibrant purple/magenta
    PRIMARY_BLUE = "#8B5CF6"           # Vibrant purple (rotated from blue)
    PRIMARY_BLUE_LIGHT = "#A78BFA"     # Light purple for accents
    PRIMARY_BLUE_DARK = "#6D28D9"      # Dark purple for headers
    PRIMARY_BLUE_ULTRA_LIGHT = "#F3E8FF" # Very light purple for backgrounds
    
    # Secondary colors - Rotated to teal/cyan
    SECONDARY_BLUE = "#06B6D4"         # Bright cyan (rotated)
    SECONDARY_BLUE_LIGHT = "#67E8F9"   # Light cyan
    SECONDARY_BLUE_DARK = "#0891B2"    # Dark cyan
    
    # Status colors - Enhanced and rotated
    SUCCESS_GREEN = "#10B981"          # Modern emerald green
    SUCCESS_GREEN_LIGHT = "#6EE7B7"    # Light emerald
    SUCCESS_GREEN_DARK = "#059669"     # Dark emerald
    
    WARNING_YELLOW = "#F59E0B"         # Vibrant amber (rotated)
    WARNING_YELLOW_LIGHT = "#FCD34D"   # Light amber
    WARNING_YELLOW_DARK = "#D97706"    # Dark amber
    
    ERROR_RED = "#EF4444"              # Modern red
    ERROR_RED_LIGHT = "#FCA5A5"        # Light red
    ERROR_RED_DARK = "#DC2626"         # Dark red
    
    # Additional vibrant colors for charts and bars
    VIBRANT_ORANGE = "#FF6B35"         # Vibrant orange
    VIBRANT_PINK = "#FF1493"           # Deep pink
    VIBRANT_LIME = "#32CD32"           # Lime green
    VIBRANT_INDIGO = "#4B0082"         # Indigo
    VIBRANT_CORAL = "#FF7F50"          # Coral
    VIBRANT_GOLD = "#FFD700"           # Gold
    
    # Neutral colors - High contrast
    GRAY_50 = "#FFFFFF"               # Pure white
    GRAY_100 = "#F0F0F0"              # Very light gray
    GRAY_200 = "#D0D0D0"              # Light gray
    GRAY_300 = "#B0B0B0"              # Medium light gray
    GRAY_400 = "#808080"              # Medium gray
    GRAY_500 = "#606060"              # Medium dark gray
    GRAY_600 = "#404040"              # Dark gray
    GRAY_700 = "#303030"              # Very dark gray
    GRAY_800 = "#202020"              # Almost black
    GRAY_900 = "#000000"              # Pure black
    
    # Text colors - Enhanced visibility for bars and charts
    TEXT_PRIMARY = "#000000"           # Pure black for main text
    TEXT_SECONDARY = "#404040"         # Dark gray for secondary text
    TEXT_MUTED = "#606060"             # Medium gray for muted text
    TEXT_WHITE = "#FFFFFF"             # Pure white text
    TEXT_VIBRANT_PURPLE = "#8B5CF6"    # Vibrant purple text
    TEXT_VIBRANT_CYAN = "#06B6D4"      # Vibrant cyan text
    TEXT_VIBRANT_EMERALD = "#10B981"   # Vibrant emerald text
    TEXT_VIBRANT_AMBER = "#F59E0B"     # Vibrant amber text
    
    # Background colors - High contrast
    BACKGROUND_WHITE = "#FFFFFF"       # Pure white background
    BACKGROUND_LIGHT = "#F8F8F8"       # Very light gray background
    BACKGROUND_CARD = "#FFFFFF"        # Pure white card background
    BACKGROUND_SIDEBAR = "#F0F0F0"     # Light gray sidebar
    
    # Border colors - Visible borders
    BORDER_LIGHT = "#C0C0C0"           # Light borders
    BORDER_MEDIUM = "#808080"          # Medium borders
    BORDER_DARK = "#404040"            # Dark borders


class UITheme:
    """
    Complete UI theme configuration for Streamlit.
    
    Provides consistent styling across all dashboard components.
    """
    
    @staticmethod
    def get_custom_css() -> str:
        """
        Generate custom CSS for Streamlit dashboard.
        
        Returns beautiful, professional styling with blue theme.
        """
        return f"""
        <style>
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* Global Styles */
        .stApp {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: {Colors.BACKGROUND_LIGHT};
            color: {Colors.TEXT_PRIMARY};
        }}
        
        /* Force text visibility */
        .stMarkdown, .stText, p, span, div {{
            color: {Colors.TEXT_PRIMARY} !important;
        }}
        
        /* Ensure all text is visible */
        h1, h2, h3, h4, h5, h6 {{
            color: {Colors.TEXT_PRIMARY} !important;
            font-weight: 700 !important;
        }}
        
        /* Header Styling */
        .main-header {{
            background: linear-gradient(135deg, {Colors.PRIMARY_BLUE} 0%, {Colors.PRIMARY_BLUE_LIGHT} 100%);
            color: {Colors.TEXT_WHITE};
            padding: 2rem 2rem 1rem 2rem;
            border-radius: 0 0 20px 20px;
            margin: -1rem -1rem 2rem -1rem;
            box-shadow: 0 4px 20px rgba(0, 102, 204, 0.3);
            border: 2px solid {Colors.PRIMARY_BLUE_DARK};
        }}
        
        .main-header h1 {{
            font-size: 2.5rem;
            font-weight: 700;
            margin: 0;
            text-align: center;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }}
        
        .main-header .subtitle {{
            font-size: 1.1rem;
            font-weight: 600;
            opacity: 1;
            text-align: center;
            margin-top: 0.5rem;
            text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
        }}
        
        /* Metric Cards */
        .metric-card {{
            background: {Colors.BACKGROUND_CARD};
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
            border: 2px solid {Colors.BORDER_MEDIUM};
            transition: all 0.3s ease;
            margin-bottom: 1rem;
        }}
        
        .metric-card:hover {{
            box-shadow: 0 8px 25px rgba(0, 102, 204, 0.25);
            transform: translateY(-2px);
            border-color: {Colors.PRIMARY_BLUE};
        }}
        
        .metric-value {{
            font-size: 3rem;
            font-weight: 900;
            color: {Colors.PRIMARY_BLUE} !important;
            margin: 0;
            line-height: 1;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
        }}
        
        .metric-label {{
            font-size: 1rem;
            font-weight: 700;
            color: {Colors.TEXT_PRIMARY} !important;
            margin: 0.5rem 0 0 0;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .metric-delta {{
            font-size: 0.85rem;
            font-weight: 500;
            margin-top: 0.25rem;
        }}
        
        .metric-delta.positive {{
            color: {Colors.SUCCESS_GREEN};
        }}
        
        .metric-delta.negative {{
            color: {Colors.ERROR_RED};
        }}
        
        /* Status Indicators */
        .status-indicator {{
            display: inline-flex;
            align-items: center;
            padding: 0.25rem 0.75rem;
            border-radius: 50px;
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .status-indicator.healthy {{
            background-color: rgba(16, 185, 129, 0.1);
            color: {Colors.SUCCESS_GREEN_DARK};
            border: 1px solid rgba(16, 185, 129, 0.2);
        }}
        
        .status-indicator.warning {{
            background-color: rgba(245, 158, 11, 0.1);
            color: {Colors.WARNING_YELLOW_DARK};
            border: 1px solid rgba(245, 158, 11, 0.2);
        }}
        
        .status-indicator.error {{
            background-color: rgba(239, 68, 68, 0.1);
            color: {Colors.ERROR_RED_DARK};
            border: 1px solid rgba(239, 68, 68, 0.2);
        }}
        
        .status-indicator.running {{
            background-color: rgba(59, 130, 246, 0.1);
            color: {Colors.PRIMARY_BLUE_DARK};
            border: 1px solid rgba(59, 130, 246, 0.2);
        }}
        
        /* Progress Bars */
        .progress-container {{
            background-color: {Colors.GRAY_200};
            border-radius: 50px;
            height: 8px;
            overflow: hidden;
            margin: 0.5rem 0;
        }}
        
        .progress-bar {{
            height: 100%;
            border-radius: 50px;
            background: linear-gradient(90deg, {Colors.PRIMARY_BLUE} 0%, {Colors.PRIMARY_BLUE_LIGHT} 100%);
            transition: width 0.3s ease;
        }}
        
        .progress-bar.success {{
            background: linear-gradient(90deg, {Colors.SUCCESS_GREEN} 0%, {Colors.SUCCESS_GREEN_LIGHT} 100%);
        }}
        
        .progress-bar.warning {{
            background: linear-gradient(90deg, {Colors.WARNING_YELLOW} 0%, {Colors.WARNING_YELLOW_LIGHT} 100%);
        }}
        
        .progress-bar.error {{
            background: linear-gradient(90deg, {Colors.ERROR_RED} 0%, {Colors.ERROR_RED_LIGHT} 100%);
        }}
        
        /* Buttons */
        .stButton > button {{
            background: linear-gradient(135deg, {Colors.PRIMARY_BLUE} 0%, {Colors.PRIMARY_BLUE_LIGHT} 100%);
            color: {Colors.TEXT_WHITE};
            border: 2px solid {Colors.PRIMARY_BLUE_DARK};
            border-radius: 12px;
            padding: 0.75rem 2rem;
            font-weight: 700;
            font-size: 1rem;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(0, 102, 204, 0.3);
            text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
        }}
        
        .stButton > button:hover {{
            background: linear-gradient(135deg, {Colors.PRIMARY_BLUE_DARK} 0%, {Colors.PRIMARY_BLUE} 100%);
            box-shadow: 0 6px 20px rgba(0, 102, 204, 0.4);
            transform: translateY(-2px);
            border-color: {Colors.PRIMARY_BLUE_LIGHT};
        }}
        
        /* Sidebar Styling */
        .css-1d391kg {{
            background-color: {Colors.BACKGROUND_SIDEBAR};
        }}
        
        /* Data Tables */
        .dataframe {{
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
            border: 1px solid {Colors.BORDER_LIGHT};
        }}
        
        .dataframe th {{
            background-color: {Colors.PRIMARY_BLUE};
            color: {Colors.TEXT_WHITE};
            font-weight: 600;
            padding: 1rem;
            text-align: left;
        }}
        
        .dataframe td {{
            padding: 0.75rem 1rem;
            border-bottom: 1px solid {Colors.BORDER_LIGHT};
        }}
        
        .dataframe tr:hover {{
            background-color: {Colors.PRIMARY_BLUE_ULTRA_LIGHT};
        }}
        
        /* Charts */
        .chart-container {{
            background: {Colors.BACKGROUND_CARD};
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
            border: 1px solid {Colors.BORDER_LIGHT};
            margin-bottom: 1rem;
        }}
        
        /* Alert Messages */
        .alert {{
            padding: 1rem 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
            font-weight: 500;
        }}
        
        .alert.info {{
            background-color: rgba(59, 130, 246, 0.1);
            color: {Colors.PRIMARY_BLUE_DARK};
            border-left: 4px solid {Colors.PRIMARY_BLUE};
        }}
        
        .alert.success {{
            background-color: rgba(16, 185, 129, 0.1);
            color: {Colors.SUCCESS_GREEN_DARK};
            border-left: 4px solid {Colors.SUCCESS_GREEN};
        }}
        
        .alert.warning {{
            background-color: rgba(245, 158, 11, 0.1);
            color: {Colors.WARNING_YELLOW_DARK};
            border-left: 4px solid {Colors.WARNING_YELLOW};
        }}
        
        .alert.error {{
            background-color: rgba(239, 68, 68, 0.1);
            color: {Colors.ERROR_RED_DARK};
            border-left: 4px solid {Colors.ERROR_RED};
        }}
        
        /* Animations */
        @keyframes pulse {{
            0% {{ opacity: 1; }}
            50% {{ opacity: 0.7; }}
            100% {{ opacity: 1; }}
        }}
        
        .pulse {{
            animation: pulse 2s infinite;
        }}
        
        @keyframes slideIn {{
            from {{ transform: translateY(20px); opacity: 0; }}
            to {{ transform: translateY(0); opacity: 1; }}
        }}
        
        .slide-in {{
            animation: slideIn 0.5s ease-out;
        }}
        
        /* Responsive Design */
        @media (max-width: 768px) {{
            .main-header {{
                padding: 1.5rem 1rem;
            }}
            
            .main-header h1 {{
                font-size: 2rem;
            }}
            
            .metric-card {{
                padding: 1rem;
            }}
            
            .metric-value {{
                font-size: 2rem;
            }}
        }}
        </style>
        """

    @staticmethod
    def get_plotly_theme() -> dict:
        """Returns Plotly theme configuration for consistent styling."""
        return {
            'layout': {
                'font': {
                    'family': 'Inter, -apple-system, BlinkMacSystemFont, sans-serif',
                    'color': Colors.TEXT_PRIMARY,
                    'size': 12
                },
                'paper_bgcolor': Colors.BACKGROUND_CARD,
                'plot_bgcolor': Colors.BACKGROUND_CARD,
                'colorway': [
                    Colors.PRIMARY_BLUE,
                    Colors.SUCCESS_GREEN,
                    Colors.SECONDARY_BLUE,
                    Colors.WARNING_YELLOW,
                    Colors.VIBRANT_ORANGE,
                    Colors.VIBRANT_PINK,
                    Colors.VIBRANT_LIME,
                    Colors.VIBRANT_CORAL,
                    Colors.ERROR_RED,
                    Colors.VIBRANT_GOLD
                ],
                'title': {
                    'font': {
                        'size': 16,
                        'color': Colors.TEXT_PRIMARY,
                        'family': 'Inter, -apple-system, BlinkMacSystemFont, sans-serif'
                    }
                },
                'xaxis': {
                    'gridcolor': Colors.BORDER_LIGHT,
                    'linecolor': Colors.BORDER_MEDIUM,
                    'tickcolor': Colors.BORDER_MEDIUM,
                    'title': {
                        'font': {
                            'color': Colors.TEXT_PRIMARY,
                            'size': 14
                        }
                    }
                },
                'yaxis': {
                    'gridcolor': Colors.BORDER_LIGHT,
                    'linecolor': Colors.BORDER_MEDIUM,
                    'tickcolor': Colors.BORDER_MEDIUM,
                    'title': {
                        'font': {
                            'color': Colors.TEXT_PRIMARY,
                            'size': 14
                        }
                    }
                }
            }
        }
