"""
Metrics storage module for VOD Dashboard.
Handles persistent storage of metrics, results, and series data.
"""

import os
import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict

@dataclass
class SeriesMetrics:
    """Series metrics data model"""
    series_name: str
    total_episodes: int
    working_episodes: int
    success_rate: float
    health_status: str
    last_check: datetime
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        data = asdict(self)
        data['last_check'] = data['last_check'].isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'SeriesMetrics':
        """Create from dictionary"""
        if isinstance(data['last_check'], str):
            data['last_check'] = datetime.fromisoformat(data['last_check'])
        return cls(**data)

@dataclass
class CheckResult:
    """Check result data model"""
    check_id: str
    series_name: str
    check_type: str
    total_episodes: int
    working_episodes: int
    success_rate: float
    response_time: float
    error_rate: float
    check_date: datetime
    details: Dict
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        data = asdict(self)
        data['check_date'] = data['check_date'].isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CheckResult':
        """Create from dictionary"""
        if isinstance(data['check_date'], str):
            data['check_date'] = datetime.fromisoformat(data['check_date'])
        return cls(**data)

class MetricsStorage:
    """Handles storage and retrieval of metrics data"""
    
    def __init__(self, db_path: str = "metrics.db"):
        """Initialize storage with database path"""
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self) -> None:
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Series metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS series_metrics (
                    series_name TEXT PRIMARY KEY,
                    total_episodes INTEGER,
                    working_episodes INTEGER,
                    success_rate REAL,
                    health_status TEXT,
                    last_check TEXT,
                    data JSON
                )
            """)
            
            # Check results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS check_results (
                    check_id TEXT PRIMARY KEY,
                    series_name TEXT,
                    check_type TEXT,
                    total_episodes INTEGER,
                    working_episodes INTEGER,
                    success_rate REAL,
                    response_time REAL,
                    error_rate REAL,
                    check_date TEXT,
                    details JSON
                )
            """)
            
            conn.commit()
    
    def save_series_metrics(self, metrics: SeriesMetrics) -> bool:
        """Save series metrics to storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO series_metrics (
                        series_name, total_episodes, working_episodes,
                        success_rate, health_status, last_check, data
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    metrics.series_name,
                    metrics.total_episodes,
                    metrics.working_episodes,
                    metrics.success_rate,
                    metrics.health_status,
                    metrics.last_check.isoformat(),
                    json.dumps(metrics.to_dict())
                ))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error saving series metrics: {e}")
            return False
    
    def get_series_metrics(self, series_name: str) -> Optional[SeriesMetrics]:
        """Get series metrics from storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT data FROM series_metrics WHERE series_name = ?
                """, (series_name,))
                row = cursor.fetchone()
                if row:
                    data = json.loads(row[0])
                    return SeriesMetrics.from_dict(data)
                return None
        except Exception as e:
            print(f"Error getting series metrics: {e}")
            return None
    
    def get_all_series_metrics(self) -> List[SeriesMetrics]:
        """Get all series metrics from storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT data FROM series_metrics")
                return [SeriesMetrics.from_dict(json.loads(row[0])) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error getting all series metrics: {e}")
            return []
    
    def delete_series_metrics(self, series_name: str) -> bool:
        """Delete series metrics from storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM series_metrics WHERE series_name = ?", (series_name,))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting series metrics: {e}")
            return False
    
    def save_check_result(self, result: CheckResult) -> bool:
        """Save check result to storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO check_results (
                        check_id, series_name, check_type,
                        total_episodes, working_episodes, success_rate,
                        response_time, error_rate, check_date, details
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    result.check_id,
                    result.series_name,
                    result.check_type,
                    result.total_episodes,
                    result.working_episodes,
                    result.success_rate,
                    result.response_time,
                    result.error_rate,
                    result.check_date.isoformat(),
                    json.dumps(result.details)
                ))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error saving check result: {e}")
            return False
    
    def get_check_results(self, series_name: Optional[str] = None, limit: int = 100) -> List[CheckResult]:
        """Get check results from storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                if series_name:
                    cursor.execute("""
                        SELECT check_id, series_name, check_type,
                               total_episodes, working_episodes, success_rate,
                               response_time, error_rate, check_date, details
                        FROM check_results
                        WHERE series_name = ?
                        ORDER BY check_date DESC
                        LIMIT ?
                    """, (series_name, limit))
                else:
                    cursor.execute("""
                        SELECT check_id, series_name, check_type,
                               total_episodes, working_episodes, success_rate,
                               response_time, error_rate, check_date, details
                        FROM check_results
                        ORDER BY check_date DESC
                        LIMIT ?
                    """, (limit,))
                
                results = []
                for row in cursor.fetchall():
                    result = CheckResult(
                        check_id=row[0],
                        series_name=row[1],
                        check_type=row[2],
                        total_episodes=row[3],
                        working_episodes=row[4],
                        success_rate=row[5],
                        response_time=row[6],
                        error_rate=row[7],
                        check_date=datetime.fromisoformat(row[8]),
                        details=json.loads(row[9])
                    )
                    results.append(result)
                return results
        except Exception as e:
            print(f"Error getting check results: {e}")
            return []
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of all metrics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get overall stats
                cursor.execute("""
                    SELECT COUNT(*) as total_series,
                           SUM(total_episodes) as total_episodes,
                           SUM(working_episodes) as working_episodes,
                           AVG(success_rate) as avg_success_rate
                    FROM series_metrics
                """)
                row = cursor.fetchone()
                
                # Get recent check stats
                cursor.execute("""
                    SELECT AVG(response_time) as avg_response_time,
                           AVG(error_rate) as avg_error_rate
                    FROM check_results
                    WHERE check_date >= datetime('now', '-24 hours')
                """)
                check_row = cursor.fetchone()
                
                return {
                    'total_series': row[0] or 0,
                    'total_episodes': row[1] or 0,
                    'working_episodes': row[2] or 0,
                    'avg_success_rate': row[3] or 0.0,
                    'avg_response_time': check_row[0] or 0.0,
                    'avg_error_rate': check_row[1] or 0.0,
                    'last_updated': datetime.now().isoformat()
                }
        except Exception as e:
            print(f"Error getting metrics summary: {e}")
            return {
                'total_series': 0,
                'total_episodes': 0,
                'working_episodes': 0,
                'avg_success_rate': 0.0,
                'avg_response_time': 0.0,
                'avg_error_rate': 0.0,
                'last_updated': datetime.now().isoformat()
            }

# Initialize global storage instance
metrics_storage = MetricsStorage()




