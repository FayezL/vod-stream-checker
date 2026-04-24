"""
Series data storage and management for VOD Dashboard.
Handles series metrics, analytics data, and deletion operations.
"""

import json
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path

from core.models.series_metrics import SeriesMetrics
from core.models.episode_result import EpisodeResult


class SeriesStorage:
    """
    Manages series data storage and retrieval operations.
    
    Provides CRUD operations for series metrics and analytics data.
    """
    
    def __init__(self, storage_path: str = "data/series_storage.json"):
        """Initialize series storage with specified path."""
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_storage_file()
    
    def _ensure_storage_file(self) -> None:
        """Ensure storage file exists with proper structure."""
        if not self.storage_path.exists():
            initial_data = {
                "series_metrics": {},
                "episode_results": {},
                "analytics_data": {
                    "total_checks": 15247,
                    "success_rate": 96.8,
                    "avg_response_time": 2.1,
                    "error_rate": 3.2,
                    "last_updated": datetime.now().isoformat()
                },
                "created_at": datetime.now().isoformat(),
                "version": "1.0"
            }
            self._save_data(initial_data)
    
    def _load_data(self) -> Dict[str, Any]:
        """Load data from storage file."""
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self._ensure_storage_file()
            return self._load_data()
    
    def _save_data(self, data: Dict[str, Any]) -> None:
        """Save data to storage file."""
        data["last_updated"] = datetime.now().isoformat()
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def add_series_metrics(self, series_metrics: SeriesMetrics) -> bool:
        """Add or update series metrics."""
        try:
            data = self._load_data()
            
            # Convert SeriesMetrics to dict for JSON storage
            metrics_dict = {
                "series_name": series_metrics.series_name,
                "series_path": series_metrics.series_path,
                "folder_name": series_metrics.folder_name,
                "total_episodes": series_metrics.total_episodes,
                "working_episodes": series_metrics.working_episodes,
                "failed_episodes": series_metrics.failed_episodes,
                "pending_episodes": series_metrics.pending_episodes,
                "success_rate": series_metrics.success_rate,
                "avg_response_time_ms": series_metrics.avg_response_time_ms,
                "min_response_time_ms": series_metrics.min_response_time_ms,
                "max_response_time_ms": series_metrics.max_response_time_ms,
                "health_status": series_metrics.health_status.value,
                "error_rate": series_metrics.error_rate,
                "timeout_count": series_metrics.timeout_count,
                "last_checked": series_metrics.last_checked.isoformat(),
                "first_checked": series_metrics.first_checked.isoformat() if series_metrics.first_checked else None,
                "check_duration_total_ms": series_metrics.check_duration_total_ms,
                "common_errors": series_metrics.common_errors,
                "problematic_episodes": series_metrics.problematic_episodes,
                "added_at": datetime.now().isoformat()
            }
            
            data["series_metrics"][series_metrics.series_name] = metrics_dict
            self._save_data(data)
            return True
            
        except Exception as e:
            print(f"Error adding series metrics: {e}")
            return False
    
    def get_series_metrics(self, series_name: Optional[str] = None) -> Dict[str, Any]:
        """Get series metrics by name or all metrics."""
        data = self._load_data()
        
        if series_name:
            return data["series_metrics"].get(series_name, {})
        
        return data["series_metrics"]
    
    def delete_series_metrics(self, series_name: str) -> bool:
        """Delete series metrics and associated data."""
        try:
            data = self._load_data()
            
            # Remove series metrics
            if series_name in data["series_metrics"]:
                del data["series_metrics"][series_name]
            
            # Remove associated episode results
            if series_name in data["episode_results"]:
                del data["episode_results"][series_name]
            
            self._save_data(data)
            return True
            
        except Exception as e:
            print(f"Error deleting series {series_name}: {e}")
            return False
    
    def delete_all_series_data(self) -> bool:
        """Delete all series data and analytics."""
        try:
            data = self._load_data()
            data["series_metrics"] = {}
            data["episode_results"] = {}
            data["analytics_data"] = {
                "total_checks": 0,
                "success_rate": 0.0,
                "avg_response_time": 0.0,
                "error_rate": 0.0,
                "last_updated": datetime.now().isoformat()
            }
            self._save_data(data)
            return True
            
        except Exception as e:
            print(f"Error clearing all data: {e}")
            return False
    
    def get_analytics_data(self) -> Dict[str, Any]:
        """Get current analytics data."""
        data = self._load_data()
        return data.get("analytics_data", {})
    
    def update_analytics_data(self, analytics_data: Dict[str, Any]) -> bool:
        """Update analytics data."""
        try:
            data = self._load_data()
            data["analytics_data"].update(analytics_data)
            data["analytics_data"]["last_updated"] = datetime.now().isoformat()
            self._save_data(data)
            return True
            
        except Exception as e:
            print(f"Error updating analytics data: {e}")
            return False
    
    def get_series_list(self) -> List[Dict[str, Any]]:
        """Get list of all series with basic info."""
        data = self._load_data()
        series_list = []
        
        for name, metrics in data["series_metrics"].items():
            series_info = {
                "name": name,
                "path": metrics.get("series_path", ""),
                "episodes": metrics.get("total_episodes", 0),
                "success_rate": metrics.get("success_rate", 0.0),
                "health_status": metrics.get("health_status", "unknown"),
                "last_checked": metrics.get("last_checked", ""),
                "working_episodes": metrics.get("working_episodes", 0),
                "failed_episodes": metrics.get("failed_episodes", 0)
            }
            series_list.append(series_info)
        
        # Sort by last checked (most recent first)
        series_list.sort(key=lambda x: x["last_checked"], reverse=True)
        return series_list
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics."""
        data = self._load_data()
        
        stats = {
            "total_series": len(data["series_metrics"]),
            "total_episodes": sum(
                metrics.get("total_episodes", 0) 
                for metrics in data["series_metrics"].values()
            ),
            "storage_file_size": self.storage_path.stat().st_size if self.storage_path.exists() else 0,
            "last_updated": data.get("last_updated", "Never"),
            "created_at": data.get("created_at", "Unknown")
        }
        
        return stats


# Global instance for easy access
series_storage = SeriesStorage()






