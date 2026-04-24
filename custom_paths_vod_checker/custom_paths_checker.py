#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Custom Paths VOD Checker - Check multiple series by specifying exact paths
Features: Manual path input, bulk checking, HTML reports for custom series lists
"""

# Fix Windows console encoding issues
import sys
import io
import os
if sys.platform == 'win32':
    # Force UTF-8 encoding for Windows console
    if sys.stdout.encoding != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
    if sys.stderr.encoding != 'utf-8':
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace', line_buffering=True)
    # Set environment variable for subprocesses
    os.environ['PYTHONIOENCODING'] = 'utf-8'

import requests
import time
import json
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from tqdm import tqdm
import argparse
import logging
import re

# Import our token manager
try:
    from token_manager import FlussonicTokenManager
except ImportError:
    print("⚠️  token_manager.py not found, automatic token refresh disabled")
    FlussonicTokenManager = None

# =============================================================================
# EPISODE RESULT AND CHECKER
# =============================================================================

@dataclass
class EpisodeResult:
    """Episode result with details"""
    episode_number: int
    series_path: str
    series_name: str = ""
    is_working: bool = False
    error_message: str = ""
    response_time: float = 0.0
    status_code: int = 0
    content_type: str = ""
    working_urls: List[str] = None
    vlc_compatible: bool = False
    checked_at: datetime = None
    
    def __post_init__(self):
        if self.working_urls is None:
            self.working_urls = []
        if self.checked_at is None:
            self.checked_at = datetime.now()

class CustomPathsVODChecker:
    """VOD checker for custom series paths"""
    
    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.logger = self.setup_logging()
        # Initialize callbacks
        self.progress_callback = None
        self.status_callback = None
        self.results_callback = None
        # Error handling configuration
        self.max_consecutive_failures = 5  # Stop series after N consecutive failures
        self.max_series_failures = 3  # Stop checking if N series fail completely
        self.quick_validation_timeout = 2  # Fast timeout for initial validation
        self.failed_series_count = 0
    
    def set_callbacks(self, progress_callback=None, status_callback=None, results_callback=None):
        """Set callbacks for progress updates"""
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        self.results_callback = results_callback
    
    def is_valid_series_path(self, path: str) -> bool:
        """Validate if a series path follows expected formats"""
        if not path:
            return False
        
        # Remove leading/trailing slashes and whitespace
        path = path.strip().strip('/')
        
        # Valid patterns with examples
        valid_patterns = [
            # series/ramadan2024/al_atawla
            r'^series/[^/]+/[^/]+$',
            
            # series/ramadan2024/al_atawla/al_atawla
            r'^series/[^/]+/[^/]+/[^/]+$',
            
            # library/series/alwgh_ela25er
            r'^library/series/[^/]+$',
            
            # library/series/alwgh_ela25er/alwgh_ela25er
            r'^library/series/[^/]+/[^/]+$',
            
            # Handle common variations
            r'^series/\d{4}/[^/]+$',  # series/2024/series_name
            r'^series/\d{4}/[^/]+/[^/]+$',  # series/2024/folder/series_name
        ]
        
        # Basic sanity checks
        if len(path) < 5:  # Minimum reasonable length
            return False
            
        if '..' in path or '//' in path:  # No directory traversal
            return False
            
        if not all(c.isalnum() or c in '_-/' for c in path):  # Only allow safe characters
            return False
        
        # Check against valid patterns
        import re
        for pattern in valid_patterns:
            if re.match(pattern, path):
                return True
        
        return False
        
    def validate_paths(self, paths_input: str) -> Dict:
        """Validate a list of series paths"""
        if not paths_input:
            return {'valid': False, 'error': 'No paths provided'}
        
        # Split by lines and clean up
        paths = [path.strip() for path in paths_input.strip().split('\n') if path.strip()]
        
        if not paths:
            return {'valid': False, 'error': 'No valid paths found after cleaning'}
        
        # Validate each path
        valid_paths = []
        invalid_paths = []
        
        for path in paths:
            if not self.is_valid_series_path(path):
                invalid_paths.append(path)
            else:
                valid_paths.append(path)
        
        if not valid_paths:
            error_msg = (
                "No valid paths found. Expected formats:\n"
                "• series/ramadan2024/series_name\n"
                "• series/ramadan2024/series_name/series_name\n"
                "• library/series/series_name\n"
                "• library/series/series_name/series_name\n"
                "• series/2024/series_name"
            )
            return {'valid': False, 'error': error_msg}
        
        return {
            'valid': True,
            'valid_paths': valid_paths,
            'invalid_paths': invalid_paths
        }
    
    def check_series(self, paths_input: str, check_config: Dict) -> None:
        """Check multiple series from input paths with improved error handling"""
        start_time = time.time()  # Track start time
        
        # Validate paths first
        validation = self.validate_paths(paths_input)
        if not validation['valid']:
            if self.results_callback:
                self.results_callback({
                    'success': False,
                    'error': validation['error']
                })
            return
        
        # Quick server connectivity test
        server_url = check_config.get('server_url', 'https://your-server.example.com')
        if not self.test_server_connectivity(server_url, check_config['token']):
            if self.results_callback:
                self.results_callback({
                    'success': False,
                    'error': 'Server connectivity test failed. Check server URL and token.'
                })
            return
        
        # Update status
        if self.status_callback:
            self.status_callback("Starting series checks...")
        
        # Parse paths into series configs
        series_list = parse_series_paths(paths_input)
        total_series = len(series_list)
        completed_series = 0
        all_results = []
        self.failed_series_count = 0
        
        # Check each series with improved error handling
        for series_info in series_list:
            # Check if we should stop due to too many series failures
            if self.failed_series_count >= self.max_series_failures:
                self.logger.warning(f"Stopping check: {self.failed_series_count} series failed completely")
                if self.status_callback:
                    self.status_callback(f"⚠️ Stopping: Too many series failures ({self.failed_series_count})")
                break
            
            # Configuration for this series
            series_config = {
                'path': series_info['path'],
                'max_episodes': check_config.get('max_episodes', 30),
                'series_name': series_info['name']
            }
            
            server_config = {'url': check_config.get('server_url', 'https://your-server.example.com')}
            series_check_config = {
                'timeout': check_config.get('timeout', 10),
                'retry_count': check_config.get('retries', 3)
            }
            
            # Quick validation for this series path
            if not self.quick_validate_series_path(series_config, server_config, check_config['token']):
                self.logger.warning(f"Series {series_info['name']} failed quick validation, skipping")
                self.failed_series_count += 1
                completed_series += 1
                if self.progress_callback:
                    self.progress_callback(
                        completed_series,
                        total_series,
                        f"⚠️ Skipped {series_info['name']} (failed validation) ({completed_series}/{total_series})"
                    )
                continue
            
            # Check series
            try:
                results = self.check_series_parallel(
                    series_config, server_config, check_config['token'], series_check_config
                )
                
                # Check if series completely failed
                working_episodes = sum(1 for r in results if r.is_working)
                if working_episodes == 0 and len(results) > 0:
                    self.failed_series_count += 1
                    self.logger.warning(f"Series {series_info['name']} has no working episodes")
                
                all_results.extend(results)
                
                # Update progress
                completed_series += 1
                success_rate = (working_episodes / len(results)) * 100 if results else 0
                if self.progress_callback:
                    self.progress_callback(
                        completed_series,
                        total_series,
                        f"✅ {series_info['name']}: {working_episodes}/{len(results)} working ({success_rate:.1f}%) ({completed_series}/{total_series})"
                    )
                
            except Exception as e:
                self.logger.error(f"Error checking {series_info['name']}: {str(e)}")
                self.failed_series_count += 1
                completed_series += 1
                if self.progress_callback:
                    self.progress_callback(
                        completed_series,
                        total_series,
                        f"❌ Error checking {series_info['name']}: {str(e)} ({completed_series}/{total_series})"
                    )
        
        # Calculate final statistics
        total_episodes = len(all_results)
        working_episodes = sum(1 for r in all_results if r.is_working)
        success_rate = (working_episodes / total_episodes) * 100 if total_episodes else 0
        response_times = [r.response_time for r in all_results if r.response_time > 0]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Calculate total duration
        total_duration = time.time() - start_time
        
        # Generate HTML report
        try:
            html_file = CustomPathsHTMLReportGenerator.generate_custom_report(
                all_results, series_list, check_config.get('server_url', 'https://your-server.example.com'), 
                total_duration
            )
            self.logger.info(f"📄 HTML report generated: {html_file}")
        except Exception as e:
            self.logger.error(f"❌ Failed to generate HTML report: {e}")
            html_file = None
        
        # Update final results
        if self.results_callback:
            self.results_callback({
                'success': True,
                'summary': {
                    'total_series': total_series,
                    'total_episodes': total_episodes,
                    'working_episodes': working_episodes,
                    'overall_success_rate': success_rate,
                    'avg_response_time': avg_response_time
                },
                'results': all_results,  # Pass the actual EpisodeResult objects
                'series_results': {
                    series['name']: {
                        'total_episodes': len([r for r in all_results if r.series_name == series['name']]),
                        'working_episodes': len([r for r in all_results if r.series_name == series['name'] and r.is_working]),
                        'success_rate': (len([r for r in all_results if r.series_name == series['name'] and r.is_working]) / 
                                       len([r for r in all_results if r.series_name == series['name']]) * 100) 
                                       if len([r for r in all_results if r.series_name == series['name']]) > 0 else 0.0
                    }
                    for series in series_list
                },
                'all_results': all_results,
                'series_list': series_list,
                'server_url': check_config.get('server_url', 'https://your-server.example.com'),
                'html_report': html_file,
                'total_duration': total_duration
            })
    
    def setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logger = logging.getLogger(__name__)
        # Only configure if not already configured
        if not logger.handlers:
            # Check if root logger has handlers to avoid conflicts
            if not logging.root.handlers:
                logging.basicConfig(
                    level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    force=True
                )
            # Add file handler
            file_handler = logging.FileHandler('custom_paths_checker.log', encoding='utf-8')
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            logger.addHandler(file_handler)
            logger.setLevel(logging.INFO)
        return logger
    
    def create_session(self) -> requests.Session:
        """Create a new session for thread-safe operations"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*'
        })
        # Enable SSL verification by default (can be disabled if needed)
        session.verify = True
        return session
    
    def test_server_connectivity(self, server_url: str, token: str) -> bool:
        """Quick test to verify server connectivity and token validity"""
        try:
            session = self.create_session()
            # Try a simple request to test connectivity
            test_url = f"{server_url}/admin/"
            response = session.head(test_url, timeout=self.quick_validation_timeout)
            
            # If we get a response (even 404), server is reachable
            if response.status_code in [200, 404, 403, 401]:
                self.logger.info(f"✅ Server connectivity test passed: {server_url}")
                return True
            else:
                self.logger.warning(f"⚠️ Server returned unexpected status: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Server connectivity test failed: {str(e)}")
            return False
    
    def quick_validate_series_path(self, series_config: Dict, server_config: Dict, token: str) -> bool:
        """Quick validation of series path by testing episode 1"""
        try:
            # Test episode 1 with a very short timeout
            episode_data = (1, series_config, server_config, token, {'timeout': self.quick_validation_timeout, 'retry_count': 1})
            result = self.check_episode_parallel(episode_data)
            
            # If episode 1 works or gives a reasonable error (like 404), path structure is likely OK
            if result.is_working or result.status_code in [404, 403]:
                return True
            
            # If we get connection errors or timeouts, the path might be completely wrong
            if "Connection error" in result.error_message or "Timeout" in result.error_message:
                return False
            
            # For other errors, give it the benefit of the doubt
            return True
            
        except Exception as e:
            self.logger.error(f"Quick validation failed for {series_config['series_name']}: {str(e)}")
            return False
    
    def check_episode_parallel(self, episode_data: Tuple) -> EpisodeResult:
        """Check episode in parallel thread"""
        episode_number, series_config, server_config, token, check_config = episode_data
        
        session = self.create_session()
        result = EpisodeResult(
            episode_number=episode_number, 
            series_path=series_config['path'],
            series_name=series_config['series_name']
        )
        
        # Build episode name EXACTLY like simple_vod_checker.py
        series_path = series_config['path']
        series_name = series_config['series_name']
        
        # Create episode name exactly like simple_vod_checker.py: SERIES_PATH/series_name{episode_number}.mp4
        episode_name = f"{series_path}/{series_name}{episode_number}.mp4"
        
        # Handle library paths correctly - don't double up /library/
        if series_path.startswith('library/'):
            # Path already includes library/, so don't add it again
            # library/series/alwgh_ela25er/alwgh_ela25er -> use as is
            base_url = server_config['url']
        else:
            # Path doesn't include library/, so add it
            # series/ramadan2024/al_atawla -> add /library/ prefix
            base_url = f"{server_config['url']}/library"
        
        # Build URLs EXACTLY like simple_vod_checker.py
        urls = [
            # Primary HLS manifest - EXACT same as simple_vod_checker.py
            f"{base_url}/{episode_name}/tracks-a1/index.fmp4.m3u8?token={token}",
            
            # Alternative HLS patterns - EXACT same as simple_vod_checker.py
            f"{base_url}/{episode_name}/index.m3u8?token={token}",
            f"{base_url}/{episode_name}/tracks-v1/index.m3u8?token={token}",
            
            # Direct video file - EXACT same as simple_vod_checker.py
            f"{base_url}/{episode_name}?token={token}",
            
            # Alternative server paths - EXACT same as simple_vod_checker.py
            f"{server_config['url']}/video/{episode_name}/index.m3u8?token={token}",
            f"{server_config['url']}/video/{episode_name}?token={token}",
        ]
        
        # Headers EXACTLY like simple_vod_checker.py
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*',
            'Referer': f"{server_config['url']}/admin/"
        }
        
        # Debug: Print the first URL being tested (for troubleshooting)
        if episode_number == 1:  # Only print for episode 1 to avoid spam
            print(f"🔍 Testing URL: {urls[0]}")
        
        # Quick check first URL with short timeout
        try:
            # Try primary URL first with short timeout
            response = session.head(urls[0], headers=headers, timeout=2)
            if response.status_code == 404:
                result.error_message = "Episode not found"
                result.status_code = 404
                return result
            elif response.status_code == 403:
                result.error_message = "Access denied"
                result.status_code = 403
                return result
            elif response.status_code == 401:
                result.error_message = "Authentication failed"
                result.status_code = 401
                return result
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            # If quick check fails, continue with full check
            pass
        except Exception as e:
            if "Invalid URL" in str(e):
                result.error_message = "Invalid URL format"
                return result
        
        # Full check with all URLs
        for url in urls:
            try:
                # Try to get the HLS manifest - EXACT same as simple_vod_checker.py
                response = session.get(url, headers=headers, timeout=check_config['timeout'])
                
                if response.status_code == 200:
                    # Check if it's a valid HLS manifest - EXACT same logic as simple_vod_checker.py
                    content_type = response.headers.get('content-type', '')
                    if 'mpegurl' in content_type:
                        manifest_content = response.text
                        if '#EXTM3U' in manifest_content:
                            # Additional checks for VLC compatibility - EXACT same as simple_vod_checker.py
                            if '#EXTINF' in manifest_content:
                                result.is_working = True
                                result.error_message = "Works (VLC Compatible)"
                                result.response_time = response.elapsed.total_seconds()
                                result.status_code = response.status_code
                                result.content_type = content_type
                                result.working_urls.append(url)
                                result.vlc_compatible = True
                                return result
                            else:
                                result.error_message = "Manifest exists but no video segments"
                        else:
                            result.error_message = "Invalid manifest format"
                    elif 'video' in content_type:
                        # Direct video file
                        result.is_working = True
                        result.error_message = "Direct video file accessible"
                        result.response_time = response.elapsed.total_seconds()
                        result.status_code = response.status_code
                        result.content_type = content_type
                        result.working_urls.append(url)
                        result.vlc_compatible = True
                        return result
                    else:
                        result.error_message = f"Wrong content type: {content_type}"
                else:
                    result.error_message = f"HTTP {response.status_code}"
                    result.status_code = response.status_code
                    
            except requests.exceptions.Timeout:
                result.error_message = "Timeout"
            except requests.exceptions.ConnectionError:
                result.error_message = "Connection error"
            except Exception as e:
                result.error_message = f"Error: {str(e)}"
        
        return result
    
    def check_series_parallel(self, series_config: Dict, server_config: Dict, 
                            token: str, check_config: Dict) -> List[EpisodeResult]:
        """Check series using parallel processing with circuit breaker pattern"""
        
        # Prepare episode data for parallel processing
        episode_data_list = [
            (episode_num, series_config, server_config, token, check_config)
            for episode_num in range(1, series_config['max_episodes'] + 1)
        ]
        
        results = []
        total_episodes = len(episode_data_list)
        completed_episodes = 0
        consecutive_failures = 0
        series_name = series_config['series_name']
        
        # Update status
        if self.status_callback:
            self.status_callback(f"Starting check for {series_name}")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_episode = {
                executor.submit(self.check_episode_parallel, episode_data): episode_data[0]
                for episode_data in episode_data_list
            }
            
            # Process results with progress bar and circuit breaker
            with tqdm(total=len(future_to_episode), 
                     desc=f"Checking {series_name}", 
                     leave=False) as pbar:
                for future in as_completed(future_to_episode):
                    episode_num = future_to_episode[future]
                    try:
                        result = future.result()
                        results.append(result)
                        
                        # Circuit breaker logic
                        if result.is_working:
                            consecutive_failures = 0  # Reset counter on success
                            status = "✅"
                        else:
                            consecutive_failures += 1
                            status = "❌"
                            
                            # Check if we should stop this series
                            if consecutive_failures >= self.max_consecutive_failures:
                                self.logger.warning(f"Stopping {series_name} after {consecutive_failures} consecutive failures")
                                pbar.set_postfix(
                                    episode=episode_num,
                                    status="⚠️ STOPPED"
                                )
                                # Cancel remaining futures
                                for remaining_future in future_to_episode:
                                    if not remaining_future.done():
                                        remaining_future.cancel()
                                break
                        
                        pbar.set_postfix(
                            episode=episode_num,
                            status=status,
                            fails=consecutive_failures
                        )
                        pbar.update(1)
                        
                        # Update progress
                        completed_episodes += 1
                        if self.progress_callback:
                            self.progress_callback(
                                completed_episodes,
                                total_episodes,
                                f"Checking {series_name} - Episode {episode_num} {status} (fails: {consecutive_failures})"
                            )
                        
                    except Exception as e:
                        self.logger.error(f"Episode {episode_num} failed: {str(e)}")
                        consecutive_failures += 1
                        pbar.update(1)
                        completed_episodes += 1
                        
                        if self.progress_callback:
                            self.progress_callback(
                                completed_episodes,
                                total_episodes,
                                f"Error checking episode {episode_num}: {str(e)}"
                            )
                        
                        # Check circuit breaker for exceptions too
                        if consecutive_failures >= self.max_consecutive_failures:
                            self.logger.warning(f"Stopping {series_name} after {consecutive_failures} consecutive failures (including exceptions)")
                            break
        
        # Sort results by episode number
        results.sort(key=lambda x: x.episode_number)
        
        # Calculate summary
        working_episodes = sum(1 for r in results if r.is_working)
        success_rate = (working_episodes / len(results)) * 100 if results else 0
        response_times = [r.response_time for r in results if r.response_time > 0]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Update results
        if self.results_callback:
            self.results_callback({
                'success': True,
                'summary': {
                    'series_name': series_name,
                    'total_episodes': len(results),
                    'working_episodes': working_episodes,
                    'overall_success_rate': success_rate,  # Changed from 'success_rate' to 'overall_success_rate'
                    'avg_response_time': avg_response_time
                },
                'results': results
            })
        
        return results

# =============================================================================
# HTML REPORT GENERATOR FOR CUSTOM PATHS
# =============================================================================

class CustomPathsHTMLReportGenerator:
    """Generates HTML reports for custom series paths"""
    
    @staticmethod
    def generate_custom_report(all_results: List[EpisodeResult], series_list: List[Dict], 
                             server_url: str, total_duration: float) -> str:
        """Generate comprehensive HTML report for custom series paths"""
        
        # Group results by series
        series_results = {}
        for result in all_results:
            series_name = result.series_name
            if series_name not in series_results:
                series_results[series_name] = []
            series_results[series_name].append(result)
        
        # Calculate overall statistics
        total_episodes = len(all_results)
        total_working = sum(1 for r in all_results if r.is_working)
        total_failed = total_episodes - total_working
        overall_success_rate = (total_working / total_episodes) * 100 if total_episodes else 0
        
        # Calculate response time statistics
        response_times = [r.response_time for r in all_results if r.response_time > 0]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        min_response_time = min(response_times) if response_times else 0
        max_response_time = max(response_times) if response_times else 0
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"custom_paths_report_{timestamp}.html"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Custom Paths VOD Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
        }}
        .stat-card {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            border-left: 4px solid #667eea;
        }}
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }}
        .stat-label {{
            color: #666;
            margin-top: 5px;
        }}
        .success {{ color: #28a745; }}
        .danger {{ color: #dc3545; }}
        .warning {{ color: #ffc107; }}
        .info {{ color: #17a2b8; }}
        
        .paths-section {{
            padding: 30px;
            background: #f8f9fa;
            margin: 20px;
            border-radius: 8px;
        }}
        .paths-list {{
            font-family: monospace;
            background: white;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }}
        .path-item {{
            padding: 5px 0;
            border-bottom: 1px solid #eee;
        }}
        .path-item:last-child {{
            border-bottom: none;
        }}
        
        .series-section {{
            padding: 30px;
            border-bottom: 1px solid #eee;
        }}
        .series-header {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            cursor: pointer;
            user-select: none;
        }}
        .series-header:hover {{
            background-color: #e9ecef;
        }}
        .series-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }}
        .mini-stat {{
            background: white;
            border: 1px solid #ddd;
            border-radius: 6px;
            padding: 10px;
            text-align: center;
        }}
        .mini-stat-number {{
            font-size: 1.5em;
            font-weight: bold;
        }}
        .mini-stat-label {{
            font-size: 0.8em;
            color: #666;
        }}
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}
        .results-table th,
        .results-table td {{
            padding: 8px 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
            font-size: 0.9em;
        }}
        .results-table th {{
            background-color: #f8f9fa;
            font-weight: 600;
            color: #333;
        }}
        .status-badge {{
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.75em;
            font-weight: bold;
        }}
        .status-working {{
            background-color: #d4edda;
            color: #155724;
        }}
        .status-failed {{
            background-color: #f8d7da;
            color: #721c24;
        }}
        .content {{
            display: none;
        }}
        .content.active {{
            display: block;
        }}
        .footer {{
            background-color: #f8f9fa;
            padding: 20px 30px;
            color: #666;
            font-size: 0.9em;
        }}
        .progress-bar {{
            width: 100%;
            height: 30px;
            background-color: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            margin: 20px 0;
        }}
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #28a745 0%, #20c997 100%);
            border-radius: 15px;
            transition: width 0.3s ease;
        }}
        @media (max-width: 768px) {{
            .stats {{
                grid-template-columns: 1fr;
            }}
            .series-stats {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 Custom Paths VOD Report</h1>
            <p>{len(series_list)} Custom Series | Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="paths-section">
            <h3>📁 Checked Series Paths</h3>
            <div class="paths-list">
"""
        
        # Add the paths that were checked
        for series in series_list:
            html_content += f'                <div class="path-item">📺 {series["display_path"]}</div>\n'
        
        html_content += f"""
            </div>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number info">{len(series_list)}</div>
                <div class="stat-label">Custom Series</div>
            </div>
            <div class="stat-card">
                <div class="stat-number success">{total_working}</div>
                <div class="stat-label">Working Episodes</div>
            </div>
            <div class="stat-card">
                <div class="stat-number danger">{total_failed}</div>
                <div class="stat-label">Failed Episodes</div>
            </div>
            <div class="stat-card">
                <div class="stat-number warning">{overall_success_rate:.1f}%</div>
                <div class="stat-label">Overall Success Rate</div>
            </div>
            <div class="stat-card">
                <div class="stat-number info">{avg_response_time:.2f}s</div>
                <div class="stat-label">Avg Response Time</div>
            </div>
            <div class="stat-card">
                <div class="stat-number warning">{total_duration:.1f}s</div>
                <div class="stat-label">Total Check Time</div>
            </div>
        </div>
        
        <div style="padding: 30px; text-align: center;">
            <h3>Overall Success Rate</h3>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {overall_success_rate}%"></div>
            </div>
            <p>{overall_success_rate:.1f}% of all episodes across custom series are working correctly</p>
        </div>
"""
        
        # Add each series section
        for series_name, results in series_results.items():
            working_count = sum(1 for r in results if r.is_working)
            failed_count = len(results) - working_count
            success_rate = (working_count / len(results)) * 100 if results else 0
            series_response_times = [r.response_time for r in results if r.response_time > 0]
            series_avg_time = sum(series_response_times) / len(series_response_times) if series_response_times else 0
            
            # Find the full path for this series
            series_path = next((s["display_path"] for s in series_list if s["name"] == series_name), series_name)
            
            html_content += f"""
        <div class="series-section">
            <div class="series-header" onclick="toggleContent('{series_name}')">
                <div>
                    <h3>📺 {series_name}</h3>
                    <small style="color: #666; font-family: monospace;">{series_path}</small>
                </div>
                <div>
                    <span class="status-badge {'status-working' if success_rate > 80 else 'status-failed'}">{success_rate:.1f}% Success</span>
                </div>
            </div>
            
            <div id="{series_name}" class="content">
                <div class="series-stats">
                    <div class="mini-stat">
                        <div class="mini-stat-number success">{working_count}</div>
                        <div class="mini-stat-label">Working</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-stat-number danger">{failed_count}</div>
                        <div class="mini-stat-label">Failed</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-stat-number info">{len(results)}</div>
                        <div class="mini-stat-label">Total Episodes</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-stat-number warning">{series_avg_time:.2f}s</div>
                        <div class="mini-stat-label">Avg Response</div>
                    </div>
                </div>
                
                <table class="results-table">
                    <thead>
                        <tr>
                            <th>Episode</th>
                            <th>Status</th>
                            <th>Response Time</th>
                            <th>VLC Compatible</th>
                            <th>Error Details</th>
                        </tr>
                    </thead>
                    <tbody>
"""
            
            # Add episode results for this series
            for result in results:
                status_class = "status-working" if result.is_working else "status-failed"
                status_text = "✅ Working" if result.is_working else "❌ Failed"
                vlc_compatible = "Yes" if result.vlc_compatible else "No"
                response_time = f"{result.response_time:.2f}s" if result.response_time > 0 else "N/A"
                
                html_content += f"""
                        <tr>
                            <td><strong>Episode {result.episode_number}</strong></td>
                            <td><span class="status-badge {status_class}">{status_text}</span></td>
                            <td>{response_time}</td>
                            <td>{vlc_compatible}</td>
                            <td>{result.error_message[:40]}{'...' if len(result.error_message) > 40 else ''}</td>
                        </tr>
"""
            
            html_content += """
                    </tbody>
                </table>
            </div>
        </div>
"""
        
        html_content += f"""
        <div class="footer">
            <p>🔧 Generated by Custom Paths VOD Checker</p>
            <p>Custom series analysis including {total_episodes} episodes across {len(series_list)} manually specified series paths.</p>
            <p>🌐 Server: {server_url}</p>
        </div>
    </div>
    
    <script>
        function toggleContent(seriesName) {{
            const content = document.getElementById(seriesName);
            content.classList.toggle('active');
        }}
        
        // Auto-expand first series
        document.addEventListener('DOMContentLoaded', function() {{
            const firstContent = document.querySelector('.content');
            if (firstContent) {{
                firstContent.classList.add('active');
            }}
            
            // Animate progress bar
            const progressBar = document.querySelector('.progress-fill');
            if (progressBar) {{
                progressBar.style.width = '0%';
                setTimeout(() => {{
                    progressBar.style.width = '{overall_success_rate}%';
                }}, 500);
            }}
        }});
    </script>
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filename

# =============================================================================
# PATH PARSING AND VALIDATION
# =============================================================================

def parse_series_paths(paths_input: str) -> List[Dict]:
    """Parse and validate series paths from input with improved validation"""
    series_list = []
    
    # Split by lines and clean up
    paths = [path.strip() for path in paths_input.strip().split('\n') if path.strip()]
    
    for path in paths:
        if not path:
            continue
        
        # Remove any leading/trailing slashes and normalize
        path = path.strip('/')
        
        # Validate path format
        if not is_valid_series_path(path):
            print(f"⚠️  Invalid path format: {path}")
            print(f"    Expected formats:")
            print(f"    • series/ramadan2024/series_name")
            print(f"    • library/series/series_name")
            continue
        
        # Extract series name from path
        path_parts = path.split('/')
        
        if len(path_parts) >= 2:
            # Improved series name extraction
            if path.startswith('library/series/'):
                # library/series/series_name format
                series_name = path_parts[2] if len(path_parts) >= 3 else path_parts[-1]
            elif path.startswith('series/'):
                # series/folder/series_name format
                series_name = path_parts[-1]  # Last part is series name
            else:
                # Generic fallback
                series_name = path_parts[-1]
            
            # Validate series name
            if not series_name or len(series_name) < 2:
                print(f"⚠️  Invalid series name extracted from: {path}")
                continue
            
            series_list.append({
                'path': path,
                'name': series_name,
                'display_path': path,
                'display': f"{series_name} ({path})"
            })
        else:
            print(f"⚠️  Path too short: {path}")
    
    return series_list

def is_valid_series_path(path: str) -> bool:
    """Validate if a series path follows expected formats"""
    if not path:
        return False
    
    # Remove leading/trailing slashes
    path = path.strip('/')
    
    # Valid patterns
    valid_patterns = [
        r'^series/[^/]+/[^/]+$',           # series/folder/series_name
        r'^series/[^/]+/[^/]+/[^/]+$',     # series/folder/subfolder/series_name
        r'^library/series/[^/]+$',         # library/series/series_name
        r'^library/series/[^/]+/[^/]+$',   # library/series/series_name/series_name
    ]
    
    import re
    for pattern in valid_patterns:
        if re.match(pattern, path):
            return True
    
    return False

# =============================================================================
# INTERACTIVE SETUP FOR CUSTOM PATHS
# =============================================================================

def get_automatic_token(server_url: str = None) -> Optional[str]:
    """Get token automatically using token manager or fallback to manual methods"""
    
    # Try environment variable first (highest priority for manual override)
    env_token = os.getenv('FLUSSONIC_TOKEN')
    if env_token:
        print(f"✅ Using token from environment variable: {env_token[:20]}...")
        return env_token
    
    # Try automatic token manager if available
    if FlussonicTokenManager:
        try:
            # Load credentials from config
            config_file = "token_config.json"
            if os.path.exists(config_file):
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"❌ token_config.json is corrupted (invalid JSON): {e}")
                    print("   Please fix or recreate the config file")
                    return None
                except Exception as e:
                    print(f"❌ Error reading token_config.json: {e}")
                    return None
                
                server = config.get('server_url', server_url or 'https://your-server.example.com')
                username = config.get('username')
                password = config.get('password')
                
                if username and password:
                    print("🤖 Attempting automatic token acquisition...")
                    try:
                        token_manager = FlussonicTokenManager(server, username, password)
                        token = token_manager.get_valid_token()
                        if token:
                            print(f"✅ Automatic token obtained: {token[:20]}...")
                            return token
                        else:
                            print("❌ Automatic token acquisition failed")
                            print("   Check the error messages above for details")
                            print("   Falling back to manual methods...")
                    except Exception as e:
                        import traceback
                        print(f"❌ Error creating token manager: {e}")
                        print(f"Traceback:\n{traceback.format_exc()}")
                else:
                    print("⚠️  Username/password not found in config, skipping automatic token")
                    if not username:
                        print("   Missing: username")
                    if not password:
                        print("   Missing: password")
            else:
                print("⚠️  token_config.json not found, skipping automatic token")
        except Exception as e:
            import traceback
            print(f"❌ Automatic token failed with exception: {e}")
            print(f"Traceback:\n{traceback.format_exc()}")
    
    # Fallback to saved token file
    if os.path.exists('saved_token.json'):
        try:
            with open('saved_token.json', 'r') as f:
                data = json.load(f)
            
            if 'token' in data and data['token']:
                token = data['token']
                # Check if token is expired
                if 'expires_at' in data and data['expires_at']:
                    try:
                        from datetime import datetime, timedelta
                        expires_at = datetime.fromisoformat(data['expires_at'])
                        now = datetime.now()
                        # Add 5 minute buffer
                        if expires_at > now + timedelta(minutes=5):
                            print(f"✅ Using saved token: {token[:20]}...")
                            return token
                        else:
                            print(f"⚠️  Saved token expired at {expires_at}, will get new one")
                    except Exception as e:
                        print(f"⚠️  Could not parse token expiry: {e}, checking token anyway")
                        # If we can't parse expiry, check token format
                        if token.startswith('ADM1-'):
                            print(f"✅ Using saved token (expiry unknown): {token[:20]}...")
                            return token
                else:
                    # No expiry info, check token format
                    if token.startswith('ADM1-'):
                        print(f"✅ Using saved token (no expiry info): {token[:20]}...")
                        return token
        except json.JSONDecodeError as e:
            print(f"⚠️  saved_token.json is corrupted: {e}")
        except Exception as e:
            print(f"⚠️  Error reading saved_token.json: {e}")
    
    # Fallback to config file token
    if os.path.exists('token_config.json'):
        try:
            with open('token_config.json', 'r') as f:
                data = json.load(f)
            
            if 'saved_token' in data and data['saved_token']:
                token = data['saved_token']
                # Basic validation - check token format
                if token.startswith('ADM1-'):
                    print(f"✅ Using token from config: {token[:20]}...")
                    return token
                else:
                    print(f"⚠️  Token in config has invalid format")
        except json.JSONDecodeError as e:
            print(f"⚠️  token_config.json is corrupted: {e}")
        except Exception as e:
            print(f"⚠️  Error reading token_config.json: {e}")
    
    return None

def interactive_custom_setup():
    """Interactive setup for custom paths checking"""
    print("🎯 Custom Paths VOD Checker - Interactive Setup")
    print("=" * 70)
    
    # Try to get token automatically first
    print("🔑 STEP 1: Authentication Token")
    print("   Trying automatic token acquisition...")
    
    auto_token = get_automatic_token()
    
    if auto_token:
        use_auto = input(f"🔑 Use automatically obtained token ({auto_token[:20]}...)? (Y/n): ").strip().lower()
        if use_auto != 'n':
            token = auto_token
        else:
            token = None
    else:
        token = None
    
    if not token:
        print("   Get this from your browser:")
        print("   1. Open Flussonic admin panel")
        print("   2. Play any episode")
        print("   3. Press F12 → Network tab")
        print("   4. Look for request with 'token=' and copy the value")
        print()
        
        token = input("🔑 Enter your authentication token: ").strip()
        if not token:
            print("❌ Token is required!")
            return None
        
        # Ask if user wants to save this token
        save_token = input("💾 Save this token for future use? (Y/n): ").strip().lower()
        if save_token != 'n':
            try:
                import json
                from datetime import datetime, timedelta
                
                token_data = {
                    'token': token,
                    'created_at': datetime.now().isoformat(),
                    'expires_at': (datetime.now() + timedelta(hours=24)).isoformat()
                }
                
                with open('saved_token.json', 'w') as f:
                    json.dump(token_data, f, indent=2)
                
                print("✅ Token saved to saved_token.json")
            except Exception as e:
                print(f"⚠️  Could not save token: {e}")
    
    # Server URL
    print("\n🌐 STEP 2: Server Configuration")
    server = input("🌐 Server URL (default: https://your-server.example.com): ").strip()
    if not server:
        server = "https://your-server.example.com"
    
    # Get custom paths
    print(f"\n📁 STEP 3: Custom Series Paths")
    print("   Enter your series paths, one per line.")
    print("   Supported formats:")
    print("     • series/ramadan2024/al_atawla/al_atawla")
    print("     • library/series/alwgh_ela25er/alwgh_ela25er")
    print("     • series/2023/drama_series/drama_series")
    print()
    print("   Enter paths (press Enter twice when done):")
    
    paths_input = ""
    while True:
        line = input("📺 ")
        if not line:
            break
        paths_input += line + "\n"
    
    if not paths_input.strip():
        print("❌ No paths provided!")
        return None
    
    # Parse and validate paths
    series_list = parse_series_paths(paths_input)
    
    if not series_list:
        print("❌ No valid paths found!")
        return None
    
    print(f"\n✅ Parsed {len(series_list)} series paths:")
    for series in series_list:
        print(f"   • {series['display']}")
    
    # Get episode settings
    print(f"\n⚙️  STEP 4: Episode Settings")
    max_episodes = input("📺 Max episodes per series (default: 30): ").strip()
    max_episodes = int(max_episodes) if max_episodes.isdigit() else 30
    
    # Get performance settings
    print(f"\n⚡ STEP 5: Performance Settings")
    workers = input("👥 Parallel workers (default: 8, max recommended: 15): ").strip()
    workers = int(workers) if workers.isdigit() and int(workers) <= 15 else 8
    
    timeout = input("⏱️  Request timeout in seconds (default: 10): ").strip()
    timeout = int(timeout) if timeout.isdigit() else 10
    
    retries = input("🔄 Retry attempts (default: 3): ").strip()
    retries = int(retries) if retries.isdigit() else 3
    
    # Error handling settings
    print(f"\n⚠️  STEP 6: Error Handling")
    max_failures = input("❌ Max consecutive episode failures before stopping series (default: 5): ").strip()
    max_failures = int(max_failures) if max_failures.isdigit() else 5
    
    max_series_failures = input("⚠️  Max series failures before stopping completely (default: 3): ").strip()
    max_series_failures = int(max_series_failures) if max_series_failures.isdigit() else 3
    
    quick_mode = input("⚡ Enable quick mode for faster checking? (y/N): ").strip().lower()
    quick_mode = quick_mode == 'y'
    
    return {
        'token': token,
        'server': server,
        'series_list': series_list,
        'max_episodes': max_episodes,
        'workers': workers,
        'timeout': timeout,
        'retries': retries,
        'max_failures': max_failures,
        'max_series_failures': max_series_failures,
        'quick_mode': quick_mode
    }

# =============================================================================
# MAIN APPLICATION
# =============================================================================

def main():
    """Main function for custom paths VOD checking"""
    
    parser = argparse.ArgumentParser(description="Custom Paths VOD Checker")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive setup mode")
    parser.add_argument("--paths-file", help="File containing series paths (one per line)")
    parser.add_argument("--token", help="Authentication token")
    parser.add_argument("--server", default="https://your-server.example.com", help="Server URL")
    parser.add_argument("--max-episodes", type=int, default=30, help="Max episodes per series")
    parser.add_argument("--workers", type=int, default=8, help="Number of parallel workers")
    parser.add_argument("--timeout", type=int, default=10, help="Request timeout")
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts")
    parser.add_argument("--max-failures", type=int, default=5, help="Max consecutive failures before stopping series")
    parser.add_argument("--max-series-failures", type=int, default=3, help="Max series failures before stopping completely")
    parser.add_argument("--quick-mode", action="store_true", help="Enable quick mode with faster timeouts")
    
    args = parser.parse_args()
    
    # Interactive mode or missing required arguments
    if args.interactive or not args.token:
        # If no token provided, try automatic acquisition first
        if not args.token and not args.interactive:
            print("🔑 No token provided, trying automatic acquisition...")
            auto_token = get_automatic_token(args.server)
            if auto_token:
                args.token = auto_token
                print(f"✅ Using automatically obtained token: {auto_token[:20]}...")
        
        # If still no token or interactive mode requested, use interactive setup
        if not args.token or args.interactive:
            config = interactive_custom_setup()
            if not config:
                return
            
            token = config['token']
            server = config['server']
            series_list = config['series_list']
            max_episodes = config['max_episodes']
            workers = config['workers']
            timeout = config['timeout']
            retries = config['retries']
            max_failures = config.get('max_failures', 5)
            max_series_failures = config.get('max_series_failures', 3)
            quick_mode = config.get('quick_mode', False)
        else:
            # We got a token automatically, but still need other parameters
            if not args.paths_file:
                print("❌ Please provide --paths-file or use --interactive mode")
                return
            
            token = args.token
            server = args.server
            max_episodes = args.max_episodes
            workers = args.workers
            timeout = args.timeout
            retries = args.retries
            max_failures = getattr(args, 'max_failures', 5)
            max_series_failures = getattr(args, 'max_series_failures', 3)
            quick_mode = getattr(args, 'quick_mode', False)
            
            # Load paths from file
            try:
                with open(args.paths_file, 'r', encoding='utf-8') as f:
                    paths_input = f.read()
                
                series_list = parse_series_paths(paths_input)
                if not series_list:
                    print("❌ No valid paths found in file!")
                    return
                    
            except FileNotFoundError:
                print(f"❌ File not found: {args.paths_file}")
                return
    
    elif args.paths_file:
        # Load paths from file
        try:
            with open(args.paths_file, 'r', encoding='utf-8') as f:
                paths_input = f.read()
            
            series_list = parse_series_paths(paths_input)
            if not series_list:
                print("❌ No valid paths found in file!")
                return
            
            token = args.token
            server = args.server
            max_episodes = args.max_episodes
            workers = args.workers
            timeout = args.timeout
            retries = args.retries
            max_failures = getattr(args, 'max_failures', 5)
            max_series_failures = getattr(args, 'max_series_failures', 3)
            quick_mode = getattr(args, 'quick_mode', False)
            
        except FileNotFoundError:
            print(f"❌ File not found: {args.paths_file}")
            return
    
    else:
        print("❌ Please use --interactive mode or provide --paths-file")
        return
    
    print(f"\n🎯 Custom Paths VOD Checker")
    print(f"{'='*70}")
    print(f"🌐 Server: {server}")
    print(f"📁 Custom series: {len(series_list)}")
    print(f"📺 Max episodes per series: {max_episodes}")
    print(f"👥 Parallel workers: {workers}")
    print(f"🔑 Token: {token[:20]}...")
    print(f"{'='*70}")
    
    # Confirm before starting
    print(f"\n⚠️  This will check {len(series_list)} custom series with up to {max_episodes} episodes each")
    print(f"   Estimated total episodes: {len(series_list) * max_episodes}")
    print(f"   Error handling: Stop series after {max_failures if 'max_failures' in locals() else 5} consecutive failures")
    print(f"   Error handling: Stop completely after {max_series_failures if 'max_series_failures' in locals() else 3} series failures")
    print(f"   ⚡ TIP: Press Ctrl+C at any time to stop gracefully and generate report")
    try:
        input("\nPress Enter to start checking, or Ctrl+C to cancel...")
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user.")
        return
    
    # Initialize checker with error handling configuration
    checker = CustomPathsVODChecker(max_workers=workers)
    
    # Configure error handling
    if 'max_failures' in locals():
        checker.max_consecutive_failures = max_failures
    if 'max_series_failures' in locals():
        checker.max_series_failures = max_series_failures
    if 'quick_mode' in locals() and quick_mode:
        checker.quick_validation_timeout = 1
        timeout = min(timeout, 5)  # Reduce timeout in quick mode
        print(f"⚡ Quick mode enabled: faster timeouts, early failure detection")
    
    try:
        all_results = []
        total_start_time = time.time()
        
        # Check each custom series with interruption handling
        for i, series_info in enumerate(series_list, 1):
            print(f"\n📺 Checking Series {i}/{len(series_list)}: {series_info['display']}")
            print("─" * 70)
            
            # Check if we should stop due to too many failures
            if checker.failed_series_count >= checker.max_series_failures:
                print(f"\n⚠️ Stopping: {checker.failed_series_count} series failed completely")
                break
            
            # Configuration for this series
            series_config = {
                'path': series_info['path'],
                'max_episodes': max_episodes,
                'series_name': series_info['name']
            }
            
            server_config = {'url': server}
            check_config = {'timeout': timeout, 'retry_count': retries}
            
            # Check series with interruption handling
            try:
                results = checker.check_series_parallel(
                    series_config, server_config, token, check_config
                )
                
                all_results.extend(results)
                
                # Print summary for this series
                working_count = sum(1 for r in results if r.is_working)
                failed_count = len(results) - working_count
                success_rate = (working_count / len(results)) * 100 if results else 0
                
                print(f"📊 {series_info['name']}: {working_count}/{len(results)} working ({success_rate:.1f}%)")
                
                # Check if series completely failed
                if working_count == 0 and len(results) > 0:
                    checker.failed_series_count += 1
                    print(f"   ⚠️ Series failed completely ({checker.failed_series_count}/{checker.max_series_failures} series failures)")
                    
            except KeyboardInterrupt:
                print(f"\n⚠️ Interrupted during {series_info['name']} check")
                break
        
        # Calculate final statistics
        total_duration = time.time() - total_start_time
        total_episodes = len(all_results)
        total_working = sum(1 for r in all_results if r.is_working)
        total_failed = total_episodes - total_working
        overall_success_rate = (total_working / total_episodes) * 100 if total_episodes else 0
        
        # Generate HTML report
        html_file = CustomPathsHTMLReportGenerator.generate_custom_report(
            all_results, series_list, server, total_duration
        )
        
        # Print final summary
        print(f"\n{'='*70}")
        print(f"🎉 CUSTOM PATHS CHECK COMPLETE")
        print(f"{'='*70}")
        print(f"📺 Custom series checked: {len(series_list)}")
        print(f"📊 Total episodes: {total_episodes}")
        print(f"✅ Working episodes: {total_working}")
        print(f"❌ Failed episodes: {total_failed}")
        print(f"📈 Overall success rate: {overall_success_rate:.1f}%")
        print(f"⏱️  Total duration: {total_duration:.2f} seconds")
        print(f"📄 HTML report: {html_file}")
        
        # Performance stats
        response_times = [r.response_time for r in all_results if r.response_time > 0]
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            print(f"⚡ Average response time: {avg_response_time:.2f}s")
    
    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user.")
        print("Generating report with partial results...")
        
        # Generate report even with partial results
        if all_results:
            try:
                total_duration = time.time() - total_start_time
                html_file = CustomPathsHTMLReportGenerator.generate_custom_report(
                    all_results, series_list, server, total_duration
                )
                print(f"📄 Partial results report: {html_file}")
            except Exception as e:
                print(f"Could not generate partial report: {e}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        
        # Try to generate report even on error if we have some results
        if 'all_results' in locals() and all_results:
            try:
                total_duration = time.time() - total_start_time if 'total_start_time' in locals() else 0
                html_file = CustomPathsHTMLReportGenerator.generate_custom_report(
                    all_results, series_list, server, total_duration
                )
                print(f"📄 Error recovery report: {html_file}")
            except Exception as report_error:
                print(f"Could not generate error recovery report: {report_error}")

if __name__ == "__main__":
    main()

