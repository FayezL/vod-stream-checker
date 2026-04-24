"""
Job status and progress tracking models.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
import uuid


class JobStatus(str, Enum):
    """Job status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class JobProgress(BaseModel):
    """
    Real-time job progress tracking.
    
    Tracks the progress of a VOD checking job with detailed metrics.
    """
    
    # Job identification
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique job ID")
    job_name: str = Field(description="Human-readable job name")
    status: JobStatus = Field(default=JobStatus.PENDING, description="Current job status")
    
    # Progress tracking
    total_series: int = Field(ge=0, description="Total series to check")
    completed_series: int = Field(default=0, ge=0, description="Completed series count")
    current_series_name: Optional[str] = Field(None, description="Currently checking series")
    
    total_episodes: int = Field(ge=0, description="Total episodes to check")
    completed_episodes: int = Field(default=0, ge=0, description="Completed episodes count")
    successful_episodes: int = Field(default=0, ge=0, description="Successful episodes count")
    failed_episodes: int = Field(default=0, ge=0, description="Failed episodes count")
    
    # Time tracking
    started_at: Optional[datetime] = Field(None, description="Job start time")
    completed_at: Optional[datetime] = Field(None, description="Job completion time")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    
    # Performance metrics
    episodes_per_second: float = Field(default=0.0, ge=0.0, description="Processing rate")
    avg_response_time_ms: float = Field(default=0.0, ge=0.0, description="Average response time")
    
    # Error tracking
    error_message: Optional[str] = Field(None, description="Error message if failed")
    recent_errors: List[str] = Field(default_factory=list, description="Recent error messages")
    
    # Configuration
    config_snapshot: Dict[str, Any] = Field(default_factory=dict, description="Job configuration")
    
    @property
    def progress_percentage(self) -> float:
        """Calculate overall progress percentage."""
        if self.total_episodes == 0:
            return 0.0
        return (self.completed_episodes / self.total_episodes) * 100.0
    
    @property
    def series_progress_percentage(self) -> float:
        """Calculate series progress percentage."""
        if self.total_series == 0:
            return 0.0
        return (self.completed_series / self.total_series) * 100.0
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage."""
        if self.completed_episodes == 0:
            return 0.0
        return (self.successful_episodes / self.completed_episodes) * 100.0
    
    @property
    def is_running(self) -> bool:
        """Check if job is currently running."""
        return self.status == JobStatus.RUNNING
    
    @property
    def is_completed(self) -> bool:
        """Check if job is completed (successfully or with errors)."""
        return self.status in [JobStatus.COMPLETED, JobStatus.FAILED]
    
    @property
    def duration_seconds(self) -> float:
        """Calculate job duration in seconds."""
        if not self.started_at:
            return 0.0
        
        end_time = self.completed_at or datetime.now()
        return (end_time - self.started_at).total_seconds()
    
    @property
    def estimated_remaining_seconds(self) -> float:
        """Estimate remaining time in seconds."""
        if self.episodes_per_second <= 0 or self.completed_episodes >= self.total_episodes:
            return 0.0
        
        remaining_episodes = self.total_episodes - self.completed_episodes
        return remaining_episodes / self.episodes_per_second
    
    def start_job(self) -> None:
        """Mark job as started."""
        self.status = JobStatus.RUNNING
        self.started_at = datetime.now()
    
    def complete_job(self, success: bool = True) -> None:
        """Mark job as completed."""
        self.status = JobStatus.COMPLETED if success else JobStatus.FAILED
        self.completed_at = datetime.now()
    
    def cancel_job(self) -> None:
        """Mark job as cancelled."""
        self.status = JobStatus.CANCELLED
        self.completed_at = datetime.now()
    
    def pause_job(self) -> None:
        """Mark job as paused."""
        self.status = JobStatus.PAUSED
    
    def resume_job(self) -> None:
        """Resume paused job."""
        if self.status == JobStatus.PAUSED:
            self.status = JobStatus.RUNNING
    
    def update_progress(self, completed_episodes: int, successful_episodes: int, 
                       failed_episodes: int, current_series: Optional[str] = None) -> None:
        """Update job progress."""
        self.completed_episodes = completed_episodes
        self.successful_episodes = successful_episodes
        self.failed_episodes = failed_episodes
        
        if current_series:
            self.current_series_name = current_series
        
        # Update processing rate
        if self.started_at:
            duration = (datetime.now() - self.started_at).total_seconds()
            if duration > 0:
                self.episodes_per_second = completed_episodes / duration
        
        # Update estimated completion
        if self.episodes_per_second > 0:
            remaining_time = self.estimated_remaining_seconds
            self.estimated_completion = datetime.now() + timedelta(seconds=remaining_time)
    
    def add_error(self, error_message: str, max_errors: int = 10) -> None:
        """Add an error message."""
        self.recent_errors.insert(0, error_message)
        if len(self.recent_errors) > max_errors:
            self.recent_errors = self.recent_errors[:max_errors]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return self.dict()
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True
