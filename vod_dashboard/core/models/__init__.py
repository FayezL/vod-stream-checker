"""
Core data models for VOD Dashboard.
Clean, type-safe data structures with validation.
"""

from .episode_result import EpisodeResult
from .series_metrics import SeriesMetrics
from .dashboard_state import DashboardState
from .check_config import CheckConfig, ServerConfig
from .job_status import JobStatus, JobProgress

__all__ = [
    "EpisodeResult",
    "SeriesMetrics", 
    "DashboardState",
    "CheckConfig",
    "ServerConfig",
    "JobStatus",
    "JobProgress",
]

