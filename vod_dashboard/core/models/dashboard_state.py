"""
Dashboard state management model for real-time UI updates.
"""

from datetime import datetime
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


class SystemStatus(str, Enum):
    """System status enumeration."""
    HEALTHY = "healthy"
    WARNING = "warning"
    ERROR = "error"
    MAINTENANCE = "maintenance"
    OFFLINE = "offline"


class DashboardState(BaseModel):
    """
    Central state management for dashboard real-time updates.
    
    Manages the current state of all dashboard components
    and provides clean state transitions.
    """
    
    # System status
    system_status: SystemStatus = Field(default=SystemStatus.HEALTHY, description="Overall system status")
    last_update: datetime = Field(default_factory=datetime.now, description="Last state update")
    
    # Active operations
    is_checking: bool = Field(default=False, description="VOD checking in progress")
    active_jobs: List[str] = Field(default_factory=list, description="Active job IDs")
    current_progress: float = Field(default=0.0, ge=0.0, le=100.0, description="Overall progress percentage")
    
    # Daily statistics
    total_checks_today: int = Field(default=0, ge=0, description="Total checks performed today")
    successful_checks_today: int = Field(default=0, ge=0, description="Successful checks today")
    failed_checks_today: int = Field(default=0, ge=0, description="Failed checks today")
    
    # Performance metrics
    avg_response_time_today: float = Field(default=0.0, ge=0.0, description="Average response time today")
    total_series_checked: int = Field(default=0, ge=0, description="Total series checked")
    total_episodes_checked: int = Field(default=0, ge=0, description="Total episodes checked")
    
    # Server connectivity
    server_online: bool = Field(default=True, description="Server connectivity status")
    token_valid: bool = Field(default=True, description="Authentication token validity")
    token_expires_at: Optional[datetime] = Field(None, description="Token expiration time")
    
    # Recent activity
    recent_errors: List[str] = Field(default_factory=list, description="Recent error messages")
    recent_completions: List[str] = Field(default_factory=list, description="Recently completed series")
    
    # Configuration state
    current_config: Dict[str, Any] = Field(default_factory=dict, description="Current configuration")
    config_last_modified: Optional[datetime] = Field(None, description="Config last modification")
    
    @property
    def success_rate_today(self) -> float:
        """Calculate today's success rate percentage."""
        if self.total_checks_today == 0:
            return 0.0
        return (self.successful_checks_today / self.total_checks_today) * 100.0
    
    @property
    def is_token_expiring_soon(self) -> bool:
        """Check if token expires within 1 hour."""
        if not self.token_expires_at:
            return False
        time_until_expiry = self.token_expires_at - datetime.now()
        return time_until_expiry.total_seconds() < 3600  # 1 hour
    
    @property
    def has_recent_errors(self) -> bool:
        """Check if there are recent errors."""
        return len(self.recent_errors) > 0
    
    @property
    def system_health_score(self) -> float:
        """Calculate overall system health score (0-100)."""
        score = 100.0
        
        # Deduct for system issues
        if not self.server_online:
            score -= 30.0
        if not self.token_valid:
            score -= 20.0
        if self.is_token_expiring_soon:
            score -= 10.0
        
        # Deduct for recent errors
        error_penalty = min(len(self.recent_errors) * 5, 20)
        score -= error_penalty
        
        # Deduct for poor success rate
        if self.total_checks_today > 0:
            success_rate = self.success_rate_today
            if success_rate < 90:
                score -= (90 - success_rate) * 0.5
        
        return max(0.0, score)
    
    def add_recent_error(self, error_message: str, max_errors: int = 10) -> None:
        """Add a recent error message."""
        self.recent_errors.insert(0, error_message)
        if len(self.recent_errors) > max_errors:
            self.recent_errors = self.recent_errors[:max_errors]
        self.last_update = datetime.now()
    
    def add_recent_completion(self, series_name: str, max_completions: int = 5) -> None:
        """Add a recently completed series."""
        self.recent_completions.insert(0, series_name)
        if len(self.recent_completions) > max_completions:
            self.recent_completions = self.recent_completions[:max_completions]
        self.last_update = datetime.now()
    
    def start_job(self, job_id: str) -> None:
        """Start a new checking job."""
        if job_id not in self.active_jobs:
            self.active_jobs.append(job_id)
        self.is_checking = len(self.active_jobs) > 0
        self.last_update = datetime.now()
    
    def complete_job(self, job_id: str) -> None:
        """Complete a checking job."""
        if job_id in self.active_jobs:
            self.active_jobs.remove(job_id)
        self.is_checking = len(self.active_jobs) > 0
        self.current_progress = 0.0 if not self.is_checking else self.current_progress
        self.last_update = datetime.now()
    
    def update_progress(self, progress: float) -> None:
        """Update overall progress."""
        self.current_progress = max(0.0, min(100.0, progress))
        self.last_update = datetime.now()
    
    def update_daily_stats(self, successful: int = 0, failed: int = 0) -> None:
        """Update daily statistics."""
        self.successful_checks_today += successful
        self.failed_checks_today += failed
        self.total_checks_today += successful + failed
        self.last_update = datetime.now()
    
    def reset_daily_stats(self) -> None:
        """Reset daily statistics (called at midnight)."""
        self.total_checks_today = 0
        self.successful_checks_today = 0
        self.failed_checks_today = 0
        self.avg_response_time_today = 0.0
        self.recent_errors.clear()
        self.recent_completions.clear()
        self.last_update = datetime.now()
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True






