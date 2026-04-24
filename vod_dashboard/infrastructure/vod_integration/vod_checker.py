"""
Core VOD Checker - Adapted from custom_paths_vod_checker for dashboard integration.
"""

import requests
import time
import asyncio
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import logging
import re


@dataclass
class EpisodeResult:
    """Episode result with details - compatible with dashboard models"""
    episode_number: int
    series_path: str
    series_name: str = ""
    is_working: bool = False
    error_message: str = ""
    response_time: float = 0.0
    status_code: int = 0
    content_type: str = ""
    working_urls: List[str] = field(default_factory=list)
    vlc_compatible: bool = False
    checked_at: datetime = field(default_factory=datetime.now)
    
    def to_dashboard_model(self):
        """Convert to dashboard EpisodeResult model"""
        from core.models.episode_result import EpisodeResult as DashboardEpisodeResult, EpisodeStatus
        
        # Determine status
        if self.is_working:
            status = EpisodeStatus.WORKING
        elif self.error_message:
            status = EpisodeStatus.FAILED
        else:
            status = EpisodeStatus.PENDING
        
        return DashboardEpisodeResult(
            episode_number=self.episode_number,
            series_path=self.series_path,
            series_name=self.series_name,
            status=status.value,
            error_message=self.error_message,
            response_time_ms=int(self.response_time * 1000),
            status_code=self.status_code,
            content_type=self.content_type,
            working_urls=self.working_urls,
            vlc_compatible=self.vlc_compatible,
            checked_at=self.checked_at
        )


class VODChecker:
    """
    Core VOD checker class - adapted from custom_paths_vod_checker.
    Handles episode checking with progress callbacks for dashboard integration.
    """
    
    def __init__(self, max_workers: int = 8, timeout: int = 10, retries: int = 3):
        self.max_workers = max_workers
        self.timeout = timeout
        self.retries = retries
        self.logger = self._setup_logging()
        
        # Progress callback for dashboard integration
        self.progress_callback: Optional[Callable] = None
        self.status_callback: Optional[Callable] = None
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
        return logging.getLogger(__name__)
    
    def set_progress_callback(self, callback: Callable[[int, int, str], None]):
        """Set callback for progress updates (current, total, message)"""
        self.progress_callback = callback
    
    def set_status_callback(self, callback: Callable[[str], None]):
        """Set callback for status updates"""
        self.status_callback = callback
    
    def create_session(self) -> requests.Session:
        """Create requests session with proper headers"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'VOD-Dashboard-Checker/1.0',
            'Accept': '*/*',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive'
        })
        return session
    
    def check_episode_parallel(self, episode_data: Tuple) -> EpisodeResult:
        """Check single episode in parallel thread"""
        episode_number, series_config, server_config, token, check_config = episode_data
        
        session = self.create_session()
        result = EpisodeResult(
            episode_number=episode_number,
            series_path=series_config['path'],
            series_name=series_config['series_name']
        )
        
        # Build episode URLs exactly like the original checker
        series_path = series_config['path']
        series_name = series_config['series_name']
        episode_name = f"{series_path}/{series_name}{episode_number}.mp4"
        
        # Handle library paths correctly
        if series_path.startswith('library/'):
            base_url = server_config['url']
        else:
            base_url = f"{server_config['url']}/library"
        
        # Build URLs to test
        urls = [
            f"{base_url}/{episode_name}?token={token}",
            f"{base_url}/{episode_name}?token={token}&format=hls",
            f"{server_config['url']}/{episode_name}?token={token}",
        ]
        
        # Test each URL
        for url_index, url in enumerate(urls):
            try:
                start_time = time.time()
                response = session.head(
                    url, 
                    timeout=self.timeout,
                    allow_redirects=True
                )
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    result.is_working = True
                    result.response_time = response_time
                    result.status_code = response.status_code
                    result.content_type = response.headers.get('content-type', '')
                    result.working_urls.append(url)
                    result.vlc_compatible = 'video' in result.content_type.lower()
                    break
                    
            except Exception as e:
                result.error_message = str(e)
                continue
        
        return result
    
    def check_series_parallel(self, series_config: Dict, server_config: Dict, 
                            token: str, check_config: Dict) -> List[EpisodeResult]:
        """Check entire series using parallel processing with progress callbacks"""
        
        # Prepare episode data for parallel processing
        episode_data_list = [
            (episode_num, series_config, server_config, token, check_config)
            for episode_num in range(1, series_config['max_episodes'] + 1)
        ]
        
        results = []
        total_episodes = len(episode_data_list)
        completed = 0
        
        # Update status
        if self.status_callback:
            self.status_callback(f"Checking {series_config['series_name']}...")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_episode = {
                executor.submit(self.check_episode_parallel, episode_data): episode_data[0]
                for episode_data in episode_data_list
            }
            
            # Process results with progress updates
            for future in as_completed(future_to_episode):
                episode_num = future_to_episode[future]
                try:
                    result = future.result()
                    results.append(result)
                    completed += 1
                    
                    # Update progress
                    if self.progress_callback:
                        status = "✅" if result.is_working else "❌"
                        message = f"Episode {episode_num}: {status}"
                        self.progress_callback(completed, total_episodes, message)
                        
                except Exception as e:
                    self.logger.error(f"Episode {episode_num} failed: {str(e)}")
                    completed += 1
                    
                    if self.progress_callback:
                        self.progress_callback(completed, total_episodes, f"Episode {episode_num}: Error")
        
        # Sort results by episode number
        results.sort(key=lambda x: x.episode_number)
        return results
    
    def check_multiple_series(self, series_list: List[Dict], server_config: Dict, 
                            token: str, check_config: Dict) -> Dict[str, List[EpisodeResult]]:
        """Check multiple series and return results organized by series"""
        all_results = {}
        
        for i, series_config in enumerate(series_list):
            series_name = series_config['series_name']
            
            # Update overall status
            if self.status_callback:
                self.status_callback(f"Checking series {i+1}/{len(series_list)}: {series_name}")
            
            try:
                results = self.check_series_parallel(series_config, server_config, token, check_config)
                all_results[series_name] = results
                
            except Exception as e:
                self.logger.error(f"Failed to check series {series_name}: {str(e)}")
                all_results[series_name] = []
        
        return all_results


def parse_series_paths(paths_input: str) -> List[Dict]:
    """Parse series paths from input text - adapted from original checker"""
    series_list = []
    
    for line in paths_input.strip().split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        
        # Extract series name from path
        path_parts = line.split('/')
        series_name = path_parts[-1] if path_parts else line
        
        # Clean up series name
        series_name = re.sub(r'[^a-zA-Z0-9_]', '_', series_name)
        
        series_list.append({
            'path': line,
            'series_name': series_name,
            'max_episodes': 50  # Default, can be overridden
        })
    
    return series_list






