"""
Configuration models for VOD checking operations.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum


class CheckMode(str, Enum):
    """VOD check mode enumeration."""
    CUSTOM_PATHS = "custom_paths"
    FOLDER_DISCOVERY = "folder_discovery"
    SINGLE_SERIES = "single_series"
    BATCH_CHECK = "batch_check"


class ServerConfig(BaseModel):
    """
    Server configuration for VOD checking.
    
    Contains all server-related settings and credentials.
    """
    
    # Server connection
    server_url: str = Field(description="Server base URL")
    username: str = Field(description="Username for authentication")
    password: str = Field(description="Password for authentication")
    
    # Connection settings
    timeout_seconds: int = Field(default=30, ge=1, le=300, description="Request timeout")
    max_retries: int = Field(default=3, ge=0, le=10, description="Maximum retry attempts")
    retry_delay_seconds: float = Field(default=1.0, ge=0.1, le=10.0, description="Delay between retries")
    
    # Performance settings
    max_workers: int = Field(default=10, ge=1, le=50, description="Maximum worker threads")
    rate_limit_requests_per_second: Optional[float] = Field(None, ge=0.1, description="Rate limiting")
    
    @validator('server_url')
    def validate_server_url(cls, v: str) -> str:
        """Validate server URL format."""
        if not v.startswith(('http://', 'https://')):
            raise ValueError("Server URL must start with http:// or https://")
        if v.endswith('/'):
            v = v.rstrip('/')
        return v
    
    @validator('username', 'password')
    def validate_credentials(cls, v: str) -> str:
        """Validate credentials are not empty."""
        if not v.strip():
            raise ValueError("Username and password cannot be empty")
        return v.strip()
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True


class CheckConfig(BaseModel):
    """
    Configuration for VOD checking operations.
    
    Defines how VOD checks should be performed.
    """
    
    # Check mode and scope
    mode: CheckMode = Field(description="Check mode")
    series_paths: List[str] = Field(default_factory=list, description="Series paths to check")
    folder_paths: List[str] = Field(default_factory=list, description="Folder paths for discovery")
    
    # Episode settings
    max_episodes_per_series: int = Field(default=50, ge=1, le=1000, description="Max episodes to check")
    start_episode: int = Field(default=1, ge=1, description="Starting episode number")
    episode_step: int = Field(default=1, ge=1, description="Episode number increment")
    
    # Check behavior
    stop_on_first_failure: bool = Field(default=False, description="Stop series check on first failure")
    check_vlc_compatibility: bool = Field(default=True, description="Test VLC compatibility")
    validate_content_type: bool = Field(default=True, description="Validate content type headers")
    
    # Performance settings
    parallel_series_checks: bool = Field(default=True, description="Check series in parallel")
    parallel_episode_checks: bool = Field(default=True, description="Check episodes in parallel")
    batch_size: int = Field(default=10, ge=1, le=100, description="Batch size for parallel checks")
    
    # Output settings
    generate_html_report: bool = Field(default=True, description="Generate HTML report")
    save_raw_results: bool = Field(default=True, description="Save raw JSON results")
    include_working_urls: bool = Field(default=True, description="Include working URLs in results")
    
    # Advanced settings
    custom_headers: Dict[str, str] = Field(default_factory=dict, description="Custom HTTP headers")
    user_agent: str = Field(default="VOD-Dashboard/1.0", description="User agent string")
    follow_redirects: bool = Field(default=True, description="Follow HTTP redirects")
    
    @validator('series_paths', 'folder_paths')
    def validate_paths(cls, v: List[str]) -> List[str]:
        """Validate paths are not empty strings."""
        return [path.strip() for path in v if path.strip()]
    
    @validator('max_episodes_per_series')
    def validate_max_episodes(cls, v: int) -> int:
        """Validate reasonable episode limits."""
        if v > 500:
            # Warning for very high episode counts
            pass
        return v
    
    @property
    def has_series_paths(self) -> bool:
        """Check if series paths are configured."""
        return len(self.series_paths) > 0
    
    @property
    def has_folder_paths(self) -> bool:
        """Check if folder paths are configured."""
        return len(self.folder_paths) > 0
    
    @property
    def total_estimated_checks(self) -> int:
        """Estimate total number of checks."""
        series_count = len(self.series_paths) if self.has_series_paths else len(self.folder_paths)
        return series_count * self.max_episodes_per_series
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return self.dict()
    
    @classmethod
    def create_custom_paths_config(cls, series_paths: List[str], 
                                 max_episodes: int = 50) -> 'CheckConfig':
        """Create configuration for custom paths checking."""
        return cls(
            mode=CheckMode.CUSTOM_PATHS,
            series_paths=series_paths,
            max_episodes_per_series=max_episodes
        )
    
    @classmethod
    def create_folder_discovery_config(cls, folder_paths: List[str], 
                                     max_episodes: int = 50) -> 'CheckConfig':
        """Create configuration for folder discovery checking."""
        return cls(
            mode=CheckMode.FOLDER_DISCOVERY,
            folder_paths=folder_paths,
            max_episodes_per_series=max_episodes
        )
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True






