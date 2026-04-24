#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Folder Discovery VOD Checker - Automatic folder and series discovery with token management
Features: Auto folder discovery, series browsing, parallel checking, HTML reports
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
import re
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from tqdm import tqdm
import argparse
import logging

# Import our token manager
try:
    from token_manager import FlussonicTokenManager
except ImportError:
    print("⚠️  token_manager.py not found, automatic token refresh disabled")
    FlussonicTokenManager = None

# =============================================================================
# EPISODE RESULT AND CHECKER (Same as custom_paths_checker.py)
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

class FolderDiscoveryVODChecker:
    """VOD checker with automatic folder discovery"""
    
    def __init__(self, max_workers: int = 8):
        self.max_workers = max_workers
        self.logger = self.setup_logging()
        self.discovery_api_base = "/streamer/api/v3/vods/library/storages/0/files"
    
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
            file_handler = logging.FileHandler('folder_discovery_checker.log', encoding='utf-8')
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

    # =============================================================================
    # FOLDER DISCOVERY FUNCTIONS
    # =============================================================================

    def discover_all_content(self, server_url: str, token: str) -> Tuple[List[Dict], List[Dict]]:
        """Discover all folders and individual series with improved error handling"""
        try:
            session = self.create_session()
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Referer': f"{server_url}/admin/"
            }
            
            # Get all series content - use token in URL like the working examples
            url = f"{server_url}{self.discovery_api_base}?folder=series&token={token}"
            self.logger.info(f"🔍 Discovering content from: {url}")
            
            response = session.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    files = data.get('files', [])
                    
                    if not files:
                        self.logger.warning("⚠️ No files found in API response")
                        return [], []
                    
                    # Categorize into folders and individual series
                    folders, individual_series = self.categorize_content(files)
                    
                    self.logger.info(f"✅ Discovered {len(folders)} folders and {len(individual_series)} individual series")
                    return folders, individual_series
                    
                except json.JSONDecodeError as e:
                    self.logger.error(f"❌ Invalid JSON response: {e}")
                    self.logger.debug(f"Response content: {response.text[:500]}...")
                    return [], []
                    
            elif response.status_code == 401:
                self.logger.error("❌ Authentication failed - token may be expired or invalid")
                return [], []
            elif response.status_code == 403:
                self.logger.error("❌ Access forbidden - check permissions")
                return [], []
            else:
                self.logger.error(f"❌ Failed to discover content: HTTP {response.status_code}")
                self.logger.debug(f"Response: {response.text[:200]}...")
                return [], []
                
        except requests.exceptions.Timeout:
            self.logger.error("❌ Request timeout - server may be slow or unreachable")
            return [], []
        except requests.exceptions.ConnectionError:
            self.logger.error("❌ Connection error - check server URL and network")
            return [], []
        except Exception as e:
            self.logger.error(f"❌ Unexpected error discovering content: {e}")
            return [], []

    def discover_series_in_folder(self, server_url: str, token: str, folder_name: str) -> List[Dict]:
        """Discover all series within a specific folder"""
        try:
            session = self.create_session()
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Referer': f"{server_url}/admin/"
            }
            
            # URL encode the folder path and include token in URL
            folder_path = f"series/{folder_name}".replace('/', '%2F')
            url = f"{server_url}{self.discovery_api_base}?folder={folder_path}&token={token}"
            response = session.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                files = data.get('files', [])
                
                self.logger.info(f"✅ Found {len(files)} series in folder '{folder_name}'")
                return files
            else:
                self.logger.error(f"❌ Failed to discover series in folder '{folder_name}': {response.status_code}")
                return []
                
        except Exception as e:
            self.logger.error(f"❌ Error discovering series in folder '{folder_name}': {e}")
            return []

    def categorize_content(self, files: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        """Separate folders from individual series"""
        folders = []
        individual_series = []
        
        for file in files:
            if self.is_folder_collection(file['name']):
                folders.append(file)
            else:
                individual_series.append(file)
        
        return folders, individual_series

    def is_folder_collection(self, name: str) -> bool:
        """Detect if this is a folder containing multiple series with improved detection"""
        if not name:
            return False
        
        name_lower = name.lower()
        
        # Check for common folder patterns
        folder_patterns = [
            r'ramadan\d{4}',     # ramadan2022, ramadan2023, etc.
            r'drama\d{4}',       # drama2023, drama2024, etc.
            r'comedy\d{4}',      # comedy2023, etc.
            r'action\d{4}',      # action2023, etc.
            r'movies\d{4}',      # movies2023, etc.
            r'series\d{4}',      # series2023, etc.
            r'\d{4}$',           # Any 4-digit year at end
            r'season\d+',        # season1, season2, etc.
            r'collection',       # collection folders
        ]
        
        # Check for known folder keywords
        folder_keywords = [
            'ramadan', 'drama', 'comedy', 'action', 'movies', 'series',
            'collection', 'archive', 'season', 'episodes', 'shows'
        ]
        
        # Pattern matching
        for pattern in folder_patterns:
            if re.search(pattern, name_lower):
                return True
        
        # Keyword matching
        for keyword in folder_keywords:
            if keyword in name_lower and len(name_lower) > len(keyword):
                # Only match if there's additional content (like year or number)
                return True
        
        # Check if name contains year pattern anywhere
        if re.search(r'20\d{2}', name_lower):  # 2000-2099
            return True
        
        return False

    def convert_api_response_to_series_list(self, files: List[Dict]) -> List[Dict]:
        """Convert API response to our series list format"""
        series_list = []
        
        for file in files:
            # Extract series information
            subpath = file.get('subpath', '')  # "series/ramadan2022/al_ekhtiar"
            name = file.get('name', '')        # "library/series/ramadan2022/al_ekhtiar"
            
            if subpath:
                # Extract series name (last part of path)
                path_parts = subpath.split('/')
                series_name = path_parts[-1] if path_parts else 'unknown'
                
                series_list.append({
                    'path': subpath,
                    'name': series_name,
                    'display_path': subpath,
                    'display': f"{series_name} ({subpath})",
                    'api_name': name,
                    'folder': '/'.join(path_parts[1:-1]) if len(path_parts) > 2 else ''
                })
        
        return series_list

    def get_folder_preview(self, server_url: str, token: str, folder_name: str, max_preview: int = 3) -> str:
        """Get a preview of series names in a folder"""
        try:
            series_files = self.discover_series_in_folder(server_url, token, folder_name)
            if not series_files:
                return "No series found"
            
            # Extract series names
            series_names = []
            for file in series_files[:max_preview]:
                subpath = file.get('subpath', '')
                if subpath:
                    series_name = subpath.split('/')[-1]
                    series_names.append(series_name)
            
            preview = ', '.join(series_names)
            if len(series_files) > max_preview:
                preview += f", and {len(series_files) - max_preview} more"
            
            return preview
            
        except Exception as e:
            self.logger.warning(f"⚠️  Could not get preview for folder '{folder_name}': {e}")
            return "Preview unavailable"

    # =============================================================================
    # EPISODE CHECKING (Same logic as custom_paths_checker.py)
    # =============================================================================

    def check_episode_parallel(self, episode_data: Tuple) -> EpisodeResult:
        """Check episode in parallel thread - EXACT same logic as custom_paths_checker.py"""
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
            base_url = server_config['url']
        else:
            # Path doesn't include library/, so add it
            base_url = f"{server_config['url']}/library"
        
        # Build URLs EXACTLY like simple_vod_checker.py
        urls = [
            # Primary HLS manifest
            f"{base_url}/{episode_name}/tracks-a1/index.fmp4.m3u8?token={token}",
            # Alternative HLS patterns
            f"{base_url}/{episode_name}/index.m3u8?token={token}",
            f"{base_url}/{episode_name}/tracks-v1/index.m3u8?token={token}",
            # Direct video file
            f"{base_url}/{episode_name}?token={token}",
            # Alternative server paths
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
                            # Additional checks for VLC compatibility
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
                    
            except requests.exceptions.Timeout:
                result.error_message = "Timeout"
            except requests.exceptions.ConnectionError:
                result.error_message = "Connection error"
            except Exception as e:
                result.error_message = f"Error: {str(e)}"
        
        return result

    def check_series_parallel(self, series_config: Dict, server_config: Dict, 
                            token: str, check_config: Dict) -> List[EpisodeResult]:
        """Check series using parallel processing - same as custom_paths_checker.py"""
        
        # Prepare episode data for parallel processing
        episode_data_list = [
            (episode_num, series_config, server_config, token, check_config)
            for episode_num in range(1, series_config['max_episodes'] + 1)
        ]
        
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_episode = {
                executor.submit(self.check_episode_parallel, episode_data): episode_data[0]
                for episode_data in episode_data_list
            }
            
            # Process results with progress bar
            series_name = series_config['series_name']
            with tqdm(total=len(future_to_episode), 
                     desc=f"Checking {series_name}", 
                     leave=False) as pbar:
                for future in as_completed(future_to_episode):
                    episode_num = future_to_episode[future]
                    try:
                        result = future.result()
                        results.append(result)
                        
                        status = "✅" if result.is_working else "❌"
                        pbar.set_postfix(
                            episode=episode_num,
                            status=status
                        )
                        pbar.update(1)
                        
                    except Exception as e:
                        self.logger.error(f"Episode {episode_num} failed: {str(e)}")
                        pbar.update(1)
        
        # Sort results by episode number
        results.sort(key=lambda x: x.episode_number)
        return results

# =============================================================================
# HTML REPORT GENERATOR (Enhanced for folder discovery)
# =============================================================================

class FolderDiscoveryHTMLReportGenerator:
    """Generates HTML reports for folder discovery results"""
    
    @staticmethod
    def generate_folder_discovery_report(all_results: List[EpisodeResult], series_list: List[Dict], 
                                       server_url: str, total_duration: float, discovery_mode: str) -> str:
        """Generate comprehensive HTML report for folder discovery results"""
        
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
        
        # Group series by folder
        folder_groups = {}
        for series in series_list:
            folder = series.get('folder', 'Individual Series')
            if folder not in folder_groups:
                folder_groups[folder] = []
            folder_groups[folder].append(series)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"folder_discovery_report_{timestamp}.html"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Folder Discovery VOD Report</title>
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
        .discovery-info {{
            background: #e3f2fd;
            padding: 20px;
            margin: 20px;
            border-radius: 8px;
            border-left: 4px solid #2196f3;
        }}
        .discovery-mode {{
            font-weight: bold;
            color: #1976d2;
            font-size: 1.1em;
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
        
        .folder-groups {{
            padding: 30px;
            background: #f8f9fa;
            margin: 20px;
            border-radius: 8px;
        }}
        .folder-group {{
            background: white;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }}
        .folder-title {{
            font-weight: bold;
            font-size: 1.1em;
            color: #333;
            margin-bottom: 10px;
        }}
        .series-item {{
            display: inline-block;
            background: #e9ecef;
            padding: 5px 10px;
            margin: 2px;
            border-radius: 3px;
            font-size: 0.9em;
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
            <h1>🎯 Folder Discovery VOD Report</h1>
            <p>{len(series_list)} Series Discovered | Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="discovery-info">
            <div class="discovery-mode">🔍 Discovery Mode: {discovery_mode}</div>
            <p>Automatically discovered and checked series using live API discovery</p>
        </div>
        
        <div class="folder-groups">
            <h3>📁 Discovered Content Structure</h3>
"""
        
        # Add folder groups
        for folder_name, folder_series in folder_groups.items():
            if folder_name and folder_name != 'Individual Series':
                html_content += f"""
            <div class="folder-group">
                <div class="folder-title">📂 {folder_name} ({len(folder_series)} series)</div>
                <div>
"""
                for series in folder_series:
                    html_content += f'<span class="series-item">{series["name"]}</span>'
                
                html_content += """
                </div>
            </div>
"""
        
        # Add individual series if any
        individual_series = folder_groups.get('Individual Series', []) or folder_groups.get('', [])
        if individual_series:
            html_content += f"""
            <div class="folder-group">
                <div class="folder-title">📺 Individual Series ({len(individual_series)} series)</div>
                <div>
"""
            for series in individual_series:
                html_content += f'<span class="series-item">{series["name"]}</span>'
            
            html_content += """
                </div>
            </div>
"""
        
        html_content += f"""
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number info">{len(series_list)}</div>
                <div class="stat-label">Discovered Series</div>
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
            <p>{overall_success_rate:.1f}% of all episodes across discovered series are working correctly</p>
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
            <p>🔧 Generated by Folder Discovery VOD Checker</p>
            <p>Automatic discovery and analysis of {total_episodes} episodes across {len(series_list)} series.</p>
            <p>🌐 Server: {server_url}</p>
            <p>🔍 Discovery: Live API scanning with automatic folder detection</p>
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
# TOKEN MANAGEMENT (Same as custom_paths_checker.py)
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

# =============================================================================
# INTERACTIVE SETUP FOR FOLDER DISCOVERY
# =============================================================================

def interactive_folder_discovery_setup():
    """Interactive setup for folder discovery checking"""
    print("🎯 Folder Discovery VOD Checker - Interactive Setup")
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
        print("   Manual token entry required:")
        print("   1. Open Flussonic admin panel")
        print("   2. Play any episode")
        print("   3. Press F12 → Network tab")
        print("   4. Look for request with 'token=' and copy the value")
        print()
        
        token = input("🔑 Enter your authentication token: ").strip()
        if not token:
            print("❌ Token is required!")
            return None
    
    # Server URL
    print("\n🌐 STEP 2: Server Configuration")
    server = input("🌐 Server URL (default: https://your-server.example.com): ").strip()
    if not server:
        server = "https://your-server.example.com"
    
    # Discovery mode selection
    print(f"\n📁 STEP 3: Discovery Mode")
    print("   Choose how to discover and select content:")
    print("   1. 🔍 Browse all folders (ramadan2022, ramadan2023, etc.)")
    print("   2. 📺 Browse all individual series")
    print("   3. 🎯 Custom folder selection")
    print("   4. 📝 Manual path entry (like custom_paths_checker)")
    print()
    
    mode_choice = input("Select discovery mode (1-4): ").strip()
    
    if mode_choice == "4":
        # Manual path entry mode
        print(f"\n📝 Manual Path Entry Mode")
        print("   Enter your series paths, one per line.")
        print("   Supported formats:")
        print("     • series/ramadan2024/al_atawla")
        print("     • library/series/alwgh_ela25er")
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
        
        # Parse manual paths
        from custom_paths_checker import parse_series_paths
        series_list = parse_series_paths(paths_input)
        discovery_mode = "Manual Path Entry"
        
    else:
        # Automatic discovery modes
        print(f"\n🔍 Discovering content from server...")
        
        # Initialize checker for discovery
        checker = FolderDiscoveryVODChecker()
        folders, individual_series = checker.discover_all_content(server, token)
        
        if not folders and not individual_series:
            print("❌ No content discovered! Please check your server URL and token.")
            return None
        
        print(f"✅ Discovered {len(folders)} folders and {len(individual_series)} individual series")
        
        if mode_choice == "1":
            # Browse all folders mode
            if not folders:
                print("❌ No folders found!")
                return None
            
            print(f"\n📂 Available Folders:")
            for i, folder in enumerate(folders, 1):
                folder_name = folder['subpath'].split('/')[-1]
                preview = checker.get_folder_preview(server, token, folder_name)
                print(f"   {i}. {folder_name} - {preview}")
            
            print(f"\nSelect folders to check:")
            print(f"   • Enter numbers separated by commas (e.g., 1,3,5)")
            print(f"   • Enter 'all' to check all folders")
            print()
            
            selection = input("📂 Select folders: ").strip().lower()
            
            if selection == 'all':
                selected_folders = folders
            else:
                try:
                    indices = [int(x.strip()) - 1 for x in selection.split(',')]
                    selected_folders = [folders[i] for i in indices if 0 <= i < len(folders)]
                except:
                    print("❌ Invalid selection!")
                    return None
            
            if not selected_folders:
                print("❌ No folders selected!")
                return None
            
            # Get all series from selected folders
            all_series = []
            for folder in selected_folders:
                folder_name = folder['subpath'].split('/')[-1]
                print(f"🔍 Discovering series in {folder_name}...")
                series_files = checker.discover_series_in_folder(server, token, folder_name)
                folder_series = checker.convert_api_response_to_series_list(series_files)
                all_series.extend(folder_series)
            
            series_list = all_series
            discovery_mode = f"Folder Browse ({len(selected_folders)} folders)"
            
        elif mode_choice == "2":
            # Browse all individual series mode
            if not individual_series:
                print("❌ No individual series found!")
                return None
            
            series_list = checker.convert_api_response_to_series_list(individual_series)
            discovery_mode = f"Individual Series Browse ({len(series_list)} series)"
            
        elif mode_choice == "3":
            # Custom folder selection
            if not folders:
                print("❌ No folders found!")
                return None
            
            print(f"\n📂 Available Folders:")
            for i, folder in enumerate(folders, 1):
                folder_name = folder['subpath'].split('/')[-1]
                preview = checker.get_folder_preview(server, token, folder_name)
                print(f"   {i}. {folder_name} - {preview}")
            
            folder_name = input(f"\n📂 Enter folder name to check: ").strip()
            
            # Find matching folder
            matching_folder = None
            for folder in folders:
                if folder_name in folder['subpath']:
                    matching_folder = folder
                    break
            
            if not matching_folder:
                print(f"❌ Folder '{folder_name}' not found!")
                return None
            
            # Get series from the selected folder
            folder_path = matching_folder['subpath'].split('/')[-1]
            print(f"🔍 Discovering series in {folder_path}...")
            series_files = checker.discover_series_in_folder(server, token, folder_path)
            series_list = checker.convert_api_response_to_series_list(series_files)
            discovery_mode = f"Custom Folder: {folder_path}"
            
        else:
            print("❌ Invalid mode selection!")
            return None
    
    if not series_list:
        print("❌ No series found!")
        return None
    
    print(f"\n✅ Selected {len(series_list)} series:")
    for i, series in enumerate(series_list[:5], 1):
        print(f"   {i}. {series['display']}")
    if len(series_list) > 5:
        print(f"   ... and {len(series_list) - 5} more series")
    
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
    
    return {
        'token': token,
        'server': server,
        'series_list': series_list,
        'max_episodes': max_episodes,
        'workers': workers,
        'timeout': timeout,
        'retries': retries,
        'discovery_mode': discovery_mode
    }

# =============================================================================
# MAIN APPLICATION
# =============================================================================

def main():
    """Main function for folder discovery VOD checking"""
    
    parser = argparse.ArgumentParser(description="Folder Discovery VOD Checker")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive setup mode")
    parser.add_argument("--folder", help="Specific folder to check (e.g., ramadan2022)")
    parser.add_argument("--all-folders", action="store_true", help="Check all discovered folders")
    parser.add_argument("--individual-series", action="store_true", help="Check all individual series")
    parser.add_argument("--token", help="Authentication token")
    parser.add_argument("--server", default="https://your-server.example.com", help="Server URL")
    parser.add_argument("--max-episodes", type=int, default=30, help="Max episodes per series")
    parser.add_argument("--workers", type=int, default=8, help="Number of parallel workers")
    parser.add_argument("--timeout", type=int, default=10, help="Request timeout")
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts")
    
    args = parser.parse_args()
    
    # Always try to get automatic token first if not provided
    if not args.token:
        print("🔑 No token provided, trying automatic acquisition...")
        auto_token = get_automatic_token(args.server)
        if auto_token:
            args.token = auto_token
            print(f"✅ Using automatically obtained token: {auto_token[:20]}...")

    # Interactive mode or missing required arguments
    if args.interactive:
        config = interactive_folder_discovery_setup()
        if not config:
            return
        
        token = config['token']
        server = config['server']
        series_list = config['series_list']
        max_episodes = config['max_episodes']
        workers = config['workers']
        timeout = config['timeout']
        retries = config['retries']
        discovery_mode = config['discovery_mode']
    
    elif args.token and (args.folder or args.all_folders or args.individual_series):
        # Command line mode with token and specific action
        token = args.token
        server = args.server
        max_episodes = args.max_episodes
        workers = args.workers
        timeout = args.timeout
        retries = args.retries
        
        # Initialize checker for discovery
        checker = FolderDiscoveryVODChecker(max_workers=workers)
        print(f"🔍 Discovering content from {server}...")
        folders, individual_series = checker.discover_all_content(server, token)
        
        if not folders and not individual_series:
            print("❌ No content discovered! Please check your server URL and token.")
            return
        
        print(f"✅ Discovered {len(folders)} folders and {len(individual_series)} individual series")
        
        # Determine what to check based on arguments
        if args.all_folders:
            # Check all folders
            print(f"📂 Checking all {len(folders)} folders...")
            all_series = []
            for folder in folders:
                folder_name = folder['subpath'].split('/')[-1]
                print(f"🔍 Discovering series in {folder_name}...")
                series_files = checker.discover_series_in_folder(server, token, folder_name)
                folder_series = checker.convert_api_response_to_series_list(series_files)
                all_series.extend(folder_series)
            
            series_list = all_series
            discovery_mode = f"All Folders ({len(folders)} folders)"
            
        elif args.individual_series:
            # Check all individual series
            print(f"📺 Checking all {len(individual_series)} individual series...")
            series_list = checker.convert_api_response_to_series_list(individual_series)
            discovery_mode = f"All Individual Series ({len(series_list)} series)"
            
        elif args.folder:
            # Check specific folder
            matching_folder = None
            for folder in folders:
                if args.folder in folder['subpath']:
                    matching_folder = folder
                    break
            
            if not matching_folder:
                print(f"❌ Folder '{args.folder}' not found!")
                available_folders = [f['subpath'].split('/')[-1] for f in folders]
                print(f"Available folders: {', '.join(available_folders)}")
                return
            
            folder_path = matching_folder['subpath'].split('/')[-1]
            print(f"🎯 Checking folder: {folder_path}")
            print(f"🔍 Discovering series in {folder_path}...")
            series_files = checker.discover_series_in_folder(server, token, folder_path)
            series_list = checker.convert_api_response_to_series_list(series_files)
            discovery_mode = f"Specific Folder: {folder_path}"
    
    else:
        print("❌ Please use one of the following:")
        print("   • --interactive (guided setup)")
        print("   • --all-folders (check all discovered folders)")
        print("   • --individual-series (check all individual series)")
        print("   • --folder FOLDER_NAME (check specific folder)")
        return
    
    if not series_list:
        print("❌ No series found to check!")
        return
    
    print(f"\n🎯 Folder Discovery VOD Checker")
    print(f"{'='*70}")
    print(f"🌐 Server: {server}")
    print(f"🔍 Discovery Mode: {discovery_mode}")
    print(f"📺 Series to check: {len(series_list)}")
    print(f"📊 Max episodes per series: {max_episodes}")
    print(f"👥 Parallel workers: {workers}")
    print(f"🔑 Token: {token[:20]}...")
    print(f"{'='*70}")
    
    # Confirm before starting
    estimated_episodes = len(series_list) * max_episodes
    print(f"\n⚠️  This will check {len(series_list)} series with up to {max_episodes} episodes each")
    print(f"   Estimated total episodes: {estimated_episodes}")
    try:
        input("\nPress Enter to start checking, or Ctrl+C to cancel...")
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user.")
        return
    
    # Initialize checker
    checker = FolderDiscoveryVODChecker(max_workers=workers)
    
    try:
        all_results = []
        total_start_time = time.time()
        
        # Check each discovered series
        for i, series_info in enumerate(series_list, 1):
            print(f"\n📺 Checking Series {i}/{len(series_list)}: {series_info['display']}")
            print("─" * 70)
            
            # Configuration for this series
            series_config = {
                'path': series_info['path'],
                'max_episodes': max_episodes,
                'series_name': series_info['name']
            }
            
            server_config = {'url': server}
            check_config = {'timeout': timeout, 'retry_count': retries}
            
            # Check series
            results = checker.check_series_parallel(
                series_config, server_config, token, check_config
            )
            
            all_results.extend(results)
            
            # Print summary for this series
            working_count = sum(1 for r in results if r.is_working)
            failed_count = len(results) - working_count
            success_rate = (working_count / len(results)) * 100 if results else 0
            
            print(f"📊 {series_info['name']}: {working_count}/{len(results)} working ({success_rate:.1f}%)")
        
        # Calculate final statistics
        total_duration = time.time() - total_start_time
        total_episodes = len(all_results)
        total_working = sum(1 for r in all_results if r.is_working)
        total_failed = total_episodes - total_working
        overall_success_rate = (total_working / total_episodes) * 100 if total_episodes else 0
        
        # Generate HTML report
        html_file = FolderDiscoveryHTMLReportGenerator.generate_folder_discovery_report(
            all_results, series_list, server, total_duration, discovery_mode
        )
        
        # Print final summary
        print(f"\n{'='*70}")
        print(f"🎉 FOLDER DISCOVERY CHECK COMPLETE")
        print(f"{'='*70}")
        print(f"🔍 Discovery mode: {discovery_mode}")
        print(f"📺 Series checked: {len(series_list)}")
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
        print("\n⛔ Operation cancelled by user.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()
