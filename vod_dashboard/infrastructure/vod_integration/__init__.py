"""
VOD Integration module for connecting dashboard to real VOD checkers.
"""

from .vod_checker import VODChecker, EpisodeResult
from .token_manager import TokenManager
from .custom_paths import CustomPathsChecker
from .folder_discovery import FolderDiscoveryChecker

__all__ = [
    "VODChecker",
    "EpisodeResult", 
    "TokenManager",
    "CustomPathsChecker",
    "FolderDiscoveryChecker"
]






