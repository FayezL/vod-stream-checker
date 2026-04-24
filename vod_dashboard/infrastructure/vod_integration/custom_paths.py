"""
Custom Paths Checker - Dashboard integration for custom series paths checking.
"""

import os
import asyncio
import time
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta

from .vod_checker import VODChecker, EpisodeResult, parse_series_paths
from .token_manager import TokenManager, get_automatic_token


class CustomPathsChecker:
    """
    Custom paths checker integrated with dashboard.
    Handles checking series from user-provided paths.
    """
    
    def __init__(self, server_url: str = None, max_workers: int = 8):
        if server_url is None:
            server_url = os.getenv("FLUSSONIC_SERVER", "https://your-server.example.com")
        self.server_url = server_url
        self.max_workers = max_workers
        self.vod_checker = VODChecker(max_workers=max_workers)
        self.token_manager = TokenManager(server_url)
        
        # Callbacks for dashboard integration
        self.progress_callback: Optional[Callable] = None
        self.status_callback: Optional[Callable] = None
        self.results_callback: Optional[Callable] = None
    
    def set_callbacks(self, 
                     progress_callback: Optional[Callable] = None,
                     status_callback: Optional[Callable] = None,
                     results_callback: Optional[Callable] = None):
        """Set callbacks for dashboard integration"""
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        self.results_callback = results_callback
        
        # Pass callbacks to VOD checker
        if progress_callback:
            self.vod_checker.set_progress_callback(progress_callback)
        if status_callback:
            self.vod_checker.set_status_callback(status_callback)
    
    def validate_paths(self, paths_input: str) -> Dict[str, any]:
        """Validate and parse series paths"""
        if not paths_input.strip():
            return {
                'valid': False,
                'error': 'No paths provided',
                'series_list': [],
                'count': 0
            }
        
        try:
            series_list = parse_series_paths(paths_input)
            
            if not series_list:
                return {
                    'valid': False,
                    'error': 'No valid paths found',
                    'series_list': [],
                    'count': 0
                }
            
            return {
                'valid': True,
                'series_list': series_list,
                'count': len(series_list),
                'estimated_episodes': len(series_list) * 50  # Default max episodes
            }
            
        except Exception as e:
            return {
                'valid': False,
                'error': f'Error parsing paths: {str(e)}',
                'series_list': [],
                'count': 0
            }
    
    def get_token_status(self) -> Dict[str, any]:
        """Get current token status for dashboard"""
        return self.token_manager.get_token_info()
    
    def ensure_token(self) -> Optional[str]:
        """Ensure we have a valid token"""
        if self.status_callback:
            self.status_callback("🔑 Checking authentication...")
        
        token = self.token_manager.get_valid_token()
        
        if not token:
            # Try automatic token acquisition
            if self.status_callback:
                self.status_callback("🔑 Attempting automatic token acquisition...")
            
            token = get_automatic_token(self.server_url)
            
            if token:
                self.token_manager.current_token = token
                self.token_manager.token_expires_at = datetime.now() + timedelta(hours=23)
        
        if token:
            if self.status_callback:
                self.status_callback("✅ Authentication successful")
        else:
            if self.status_callback:
                self.status_callback("❌ Authentication failed")
        
        return token
    
    async def check_custom_paths_async(self, 
                                     paths_input: str, 
                                     max_episodes: int = 50,
                                     timeout: int = 10,
                                     retries: int = 3) -> Dict[str, any]:
        """
        Async method to check custom paths - suitable for dashboard integration.
        Returns structured results for dashboard display.
        """
        
        # Validate paths
        validation = self.validate_paths(paths_input)
        if not validation['valid']:
            return {
                'success': False,
                'error': validation['error'],
                'results': {}
            }
        
        series_list = validation['series_list']
        
        # Update max episodes for each series
        for series in series_list:
            series['max_episodes'] = max_episodes
        
        # Ensure we have a valid token
        token = self.ensure_token()
        if not token:
            return {
                'success': False,
                'error': 'Could not obtain authentication token',
                'results': {}
            }
        
        # Configure checker
        self.vod_checker.timeout = timeout
        self.vod_checker.retries = retries
        
        # Prepare configurations
        server_config = {'url': self.server_url}
        check_config = {
            'timeout': timeout,
            'retries': retries,
            'check_vlc_compatibility': True
        }
        
        if self.status_callback:
            self.status_callback(f"🚀 Starting check of {len(series_list)} series...")
        
        try:
            # Run the checking process
            all_results = await asyncio.get_event_loop().run_in_executor(
                None,
                self.vod_checker.check_multiple_series,
                series_list,
                server_config,
                token,
                check_config
            )
            
            # Process results for dashboard
            processed_results = {}
            total_episodes = 0
            working_episodes = 0
            
            for series_name, results in all_results.items():
                total_episodes += len(results)
                working_count = sum(1 for r in results if r.is_working)
                working_episodes += working_count
                
                processed_results[series_name] = {
                    'results': results,
                    'total_episodes': len(results),
                    'working_episodes': working_count,
                    'success_rate': (working_count / len(results)) * 100 if results else 0,
                    'avg_response_time': sum(r.response_time for r in results) / len(results) if results else 0
                }
            
            # Calculate overall statistics
            overall_success_rate = (working_episodes / total_episodes) * 100 if total_episodes > 0 else 0
            
            final_result = {
                'success': True,
                'results': processed_results,
                'summary': {
                    'total_series': len(series_list),
                    'total_episodes': total_episodes,
                    'working_episodes': working_episodes,
                    'failed_episodes': total_episodes - working_episodes,
                    'overall_success_rate': overall_success_rate,
                    'check_duration': time.time(),  # Will be calculated by caller
                    'checked_at': datetime.now().isoformat()
                }
            }
            
            # Notify results callback
            if self.results_callback:
                self.results_callback(final_result)
            
            if self.status_callback:
                self.status_callback(f"✅ Check completed! {working_episodes}/{total_episodes} episodes working ({overall_success_rate:.1f}%)")
            
            return final_result
            
        except Exception as e:
            error_msg = f"Check failed: {str(e)}"
            if self.status_callback:
                self.status_callback(f"❌ {error_msg}")
            
            return {
                'success': False,
                'error': error_msg,
                'results': {}
            }
    
    def check_custom_paths(self, *args, **kwargs) -> Dict[str, any]:
        """Synchronous wrapper for async check method"""
        return asyncio.run(self.check_custom_paths_async(*args, **kwargs))
