"""
Series-level metrics and aggregated data model.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum
from .episode_result import EpisodeResult


class SeriesHealth(str, Enum):
    """Series health status enumeration."""
    EXCELLENT = "excellent"  # >95% success
    GOOD = "good"           # >90% success  
    WARNING = "warning"     # >80% success
    CRITICAL = "critical"   # <80% success
    UNKNOWN = "unknown"     # No data


class SeriesMetrics(BaseModel):
    """
    Aggregated metrics for a series with health indicators.
    
    Contains calculated statistics and performance metrics
    for a complete series.
    """
    
    # Series identification
    series_name: str = Field(min_length=1, description="Series name")
    series_path: str = Field(min_length=1, description="Series path")
    folder_name: Optional[str] = Field(None, description="Parent folder name")
    
    # Episode statistics
    total_episodes: int = Field(ge=0, description="Total episodes found")
    working_episodes: int = Field(ge=0, description="Working episodes count")
    failed_episodes: int = Field(ge=0, description="Failed episodes count")
    pending_episodes: int = Field(ge=0, description="Pending episodes count")
    
    # Performance metrics
    success_rate: float = Field(ge=0.0, le=100.0, description="Success rate percentage")
    avg_response_time_ms: float = Field(ge=0.0, description="Average response time")
    min_response_time_ms: int = Field(ge=0, description="Minimum response time")
    max_response_time_ms: int = Field(ge=0, description="Maximum response time")
    
    # Health indicators
    health_status: SeriesHealth = Field(description="Overall series health")
    error_rate: float = Field(ge=0.0, le=100.0, description="Error rate percentage")
    timeout_count: int = Field(ge=0, description="Number of timeouts")
    
    # Timestamps
    last_checked: datetime = Field(description="Last check timestamp")
    first_checked: Optional[datetime] = Field(None, description="First check timestamp")
    check_duration_total_ms: int = Field(ge=0, description="Total check duration")
    
    # Error analysis
    common_errors: Dict[str, int] = Field(default_factory=dict, description="Error frequency")
    problematic_episodes: List[int] = Field(default_factory=list, description="Failed episode numbers")
    
    @validator('working_episodes', 'failed_episodes', 'pending_episodes')
    def validate_episode_counts(cls, v: int, values: dict) -> int:
        """Validate episode counts are consistent."""
        total = values.get('total_episodes', 0)
        if v > total:
            raise ValueError(f"Episode count ({v}) cannot exceed total ({total})")
        return v
    
    @validator('success_rate')
    def validate_success_rate(cls, v: float, values: dict) -> float:
        """Validate success rate calculation."""
        total = values.get('total_episodes', 0)
        working = values.get('working_episodes', 0)
        if total > 0:
            expected_rate = (working / total) * 100
            if abs(v - expected_rate) > 0.1:  # Allow small floating point differences
                raise ValueError(f"Success rate {v}% doesn't match calculated rate {expected_rate}%")
        return v
    
    @classmethod
    def from_episode_results(cls, series_name: str, series_path: str, 
                           results: List[EpisodeResult]) -> 'SeriesMetrics':
        """
        Create SeriesMetrics from a list of EpisodeResults.
        
        Args:
            series_name: Name of the series
            series_path: Path of the series
            results: List of episode results
            
        Returns:
            SeriesMetrics instance with calculated statistics
        """
        if not results:
            return cls(
                series_name=series_name,
                series_path=series_path,
                total_episodes=0,
                working_episodes=0,
                failed_episodes=0,
                pending_episodes=0,
                success_rate=0.0,
                avg_response_time_ms=0.0,
                min_response_time_ms=0,
                max_response_time_ms=0,
                health_status=SeriesHealth.UNKNOWN,
                error_rate=0.0,
                timeout_count=0,
                last_checked=datetime.now(),
                check_duration_total_ms=0
            )
        
        # Calculate basic statistics
        total_episodes = len(results)
        working_episodes = sum(1 for r in results if r.is_working)
        failed_episodes = sum(1 for r in results if not r.is_working)
        pending_episodes = sum(1 for r in results if r.status == "pending")
        
        # Calculate performance metrics
        response_times = [r.response_time_ms for r in results if r.response_time_ms > 0]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0.0
        min_response_time = min(response_times) if response_times else 0
        max_response_time = max(response_times) if response_times else 0
        
        # Calculate rates
        success_rate = (working_episodes / total_episodes) * 100 if total_episodes > 0 else 0.0
        error_rate = (failed_episodes / total_episodes) * 100 if total_episodes > 0 else 0.0
        
        # Determine health status
        if success_rate >= 95:
            health_status = SeriesHealth.EXCELLENT
        elif success_rate >= 90:
            health_status = SeriesHealth.GOOD
        elif success_rate >= 80:
            health_status = SeriesHealth.WARNING
        else:
            health_status = SeriesHealth.CRITICAL
        
        # Analyze errors
        common_errors = {}
        problematic_episodes = []
        timeout_count = 0
        
        for result in results:
            if result.error_message:
                error_type = result.error_category or "Unknown Error"
                common_errors[error_type] = common_errors.get(error_type, 0) + 1
                problematic_episodes.append(result.episode_number)
            
            if result.status == "timeout":
                timeout_count += 1
        
        # Calculate total check duration
        check_duration_total = sum(r.check_duration_ms or r.response_time_ms for r in results)
        
        return cls(
            series_name=series_name,
            series_path=series_path,
            total_episodes=total_episodes,
            working_episodes=working_episodes,
            failed_episodes=failed_episodes,
            pending_episodes=pending_episodes,
            success_rate=success_rate,
            avg_response_time_ms=avg_response_time,
            min_response_time_ms=min_response_time,
            max_response_time_ms=max_response_time,
            health_status=health_status,
            error_rate=error_rate,
            timeout_count=timeout_count,
            last_checked=max(r.checked_at for r in results),
            first_checked=min(r.checked_at for r in results),
            check_duration_total_ms=int(check_duration_total),
            common_errors=common_errors,
            problematic_episodes=problematic_episodes
        )
    
    @property
    def avg_response_time_seconds(self) -> float:
        """Average response time in seconds."""
        return self.avg_response_time_ms / 1000.0
    
    @property
    def is_healthy(self) -> bool:
        """Check if series is in good health."""
        return self.health_status in [SeriesHealth.EXCELLENT, SeriesHealth.GOOD]
    
    @property
    def needs_attention(self) -> bool:
        """Check if series needs attention."""
        return self.health_status in [SeriesHealth.WARNING, SeriesHealth.CRITICAL]
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        validate_assignment = True
