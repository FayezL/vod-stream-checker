"""
Episode result data model with comprehensive validation and typing.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, validator
from enum import Enum


class EpisodeStatus(str, Enum):
    """Episode check status enumeration."""
    WORKING = "working"
    FAILED = "failed"
    TIMEOUT = "timeout"
    PENDING = "pending"
    CHECKING = "checking"


class EpisodeResult(BaseModel):
    """
    Clean, validated episode result model.
    
    Represents the result of checking a single episode with comprehensive
    metadata and validation.
    """
    
    # Core identification
    episode_number: int = Field(ge=1, description="Episode number (1-based)")
    series_name: str = Field(min_length=1, description="Series name")
    series_path: str = Field(min_length=1, description="Series path on server")
    
    # Check results
    status: EpisodeStatus = Field(description="Episode check status")
    is_working: bool = Field(description="Whether episode is accessible")
    
    # Performance metrics
    response_time_ms: int = Field(ge=0, description="Response time in milliseconds")
    status_code: int = Field(ge=0, le=999, description="HTTP status code")
    
    # Error information
    error_message: Optional[str] = Field(None, description="Error details if failed")
    error_category: Optional[str] = Field(None, description="Error classification")
    
    # Technical details
    content_type: Optional[str] = Field(None, description="Content type header")
    content_length: Optional[int] = Field(None, ge=0, description="Content length")
    working_urls: List[str] = Field(default_factory=list, description="Working URLs")
    vlc_compatible: bool = Field(default=False, description="VLC playback compatible")
    
    # Metadata
    checked_at: datetime = Field(default_factory=datetime.now, description="Check timestamp")
    check_duration_ms: Optional[int] = Field(None, ge=0, description="Total check duration")
    retry_count: int = Field(default=0, ge=0, description="Number of retries performed")
    
    @validator('response_time_ms')
    def validate_response_time(cls, v: int) -> int:
        """Validate response time is reasonable."""
        if v > 60000:  # 60 seconds
            raise ValueError("Response time cannot exceed 60 seconds")
        return v
    
    @validator('working_urls')
    def validate_urls(cls, v: List[str]) -> List[str]:
        """Basic URL validation."""
        for url in v:
            if not url.startswith(('http://', 'https://')):
                raise ValueError(f"Invalid URL format: {url}")
        return v
    
    @property
    def response_time_seconds(self) -> float:
        """Response time in seconds."""
        return self.response_time_ms / 1000.0
    
    @property
    def is_slow_response(self) -> bool:
        """Check if response is considered slow (>5 seconds)."""
        return self.response_time_ms > 5000
    
    @property
    def has_error(self) -> bool:
        """Check if episode has any error."""
        return self.error_message is not None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return self.dict()
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True
        arbitrary_types_allowed = True






