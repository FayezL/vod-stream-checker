#!/usr/bin/env python3
"""
Folder VOD Checker - Check all series in a specific folder
Features: Folder discovery, bulk checking, HTML reports for entire folders
"""

import requests
import time
import json
import os
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from tqdm import tqdm
import argparse
import logging
import re

# =============================================================================
# FOLDER DISCOVERY AND MANAGEMENT
# =============================================================================

def discover_folders_from_server(server_url: str, token: str) -> List[Dict]:
    """Discover available folders/categories on the server"""
    print("🗂️  Discovering available folders...")
    
    folders = []
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*'
    })
    
    try:
        url = f"{server_url}/library/series/?token={token}"
        response = session.get(url, timeout=15)
        
        if response.status_code == 200:
            content = response.text
            matches = re.findall(r'href="([^"]+)/"[^>]*>([^<]+)', content)
            
            for match in matches:
                href, name = match
                if not href.startswith('..') and not href.startswith('.') and href != '/':
                    folder_name = href.strip('/')
                    folders.append({
                        'name': folder_name,
                        'display': f"📁 {name.strip()} ({folder_name})",
                        'path': f"series/{folder_name}"
                    })
                    print(f"  📁 Found folder: {name.strip()} -> {folder_name}")
    
    except Exception as e:
        print(f"  ⚠️  Folder discovery failed: {e}")
    
    return folders

def discover_series_in_folder(server_url: str, token: str, folder_name: str) -> List[Dict]:
    """Discover all series in a specific folder"""
    print(f"🔍 Discovering series in folder: {folder_name}")
    
    series_list = []
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*'
    })
    
    try:
        url = f"{server_url}/library/series/{folder_name}/?token={token}"
        response = session.get(url, timeout=15)
        
        if response.status_code == 200:
            content = response.text
            matches = re.findall(r'href="([^"]+)/"[^>]*>([^<]+)', content)
            
            for match in matches:
                href, name = match
                if not href.startswith('..') and not href.startswith('.') and href != '/':
                    series_path = f"series/{folder_name}/{href.strip('/')}"
                    series_name = href.strip('/')
                    display_name = name.strip()
                    
                    series_list.append({
                        'path': series_path,
                        'name': series_name,
                        'display': f"{display_name} ({series_name})",
                        'folder': folder_name
                    })
                    print(f"  📺 Found series: {display_name} -> {series_path}")
        else:
            print(f"  ⚠️  Could not access folder '{folder_name}' (HTTP {response.status_code})")
    
    except Exception as e:
        print(f"  ⚠️  Series discovery failed for folder '{folder_name}': {e}")
    
    return series_list

# =============================================================================
# EPISODE RESULT AND CHECKER (Reused from enhanced version)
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

class FolderVODChecker:
    """VOD checker optimized for checking entire folders"""
    
    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.logger = self.setup_logging()
    
    def setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('folder_vod_checker.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def create_session(self) -> requests.Session:
        """Create a new session for thread-safe operations"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*'
        })
        return session
    
    def check_episode_parallel(self, episode_data: Tuple) -> EpisodeResult:
        """Check episode in parallel thread"""
        episode_number, series_config, server_config, token, check_config = episode_data
        
        session = self.create_session()
        result = EpisodeResult(
            episode_number=episode_number, 
            series_path=series_config['path'],
            series_name=series_config['series_name']
        )
        
        # Build URLs
        episode_filename = series_config['episode_pattern'].format(
            series_name=series_config['series_name'],
            episode_number=episode_number
        )
        episode_path = f"{series_config['path']}/{episode_filename}"
        
        urls = [
            f"{server_config['url']}/library/{episode_path}/tracks-a1/index.fmp4.m3u8?token={token}",
            f"{server_config['url']}/library/{episode_path}/index.m3u8?token={token}",
            f"{server_config['url']}/library/{episode_path}/tracks-v1/index.m3u8?token={token}",
            f"{server_config['url']}/library/{episode_path}?token={token}",
        ]
        
        for url in urls:
            for attempt in range(check_config['retry_count']):
                start_time = time.time()
                
                try:
                    response = session.get(url, timeout=check_config['timeout'])
                    response_time = time.time() - start_time
                    
                    if response.status_code == 200:
                        content_type = response.headers.get('content-type', '')
                        
                        if 'mpegurl' in content_type:
                            manifest = response.text
                            if '#EXTM3U' in manifest and '#EXTINF' in manifest:
                                result.is_working = True
                                result.error_message = "HLS manifest with segments"
                                result.response_time = response_time
                                result.status_code = response.status_code
                                result.content_type = content_type
                                result.working_urls.append(url)
                                result.vlc_compatible = True
                                return result
                        
                        elif 'video' in content_type:
                            result.is_working = True
                            result.error_message = "Direct video file"
                            result.response_time = response_time
                            result.status_code = response.status_code
                            result.content_type = content_type
                            result.working_urls.append(url)
                            result.vlc_compatible = True
                            return result
                
                except Exception as e:
                    if attempt == check_config['retry_count'] - 1:
                        result.error_message = f"Error: {str(e)}"
                        result.response_time = time.time() - start_time
                
                if attempt < check_config['retry_count'] - 1:
                    time.sleep(0.5)
        
        return result
    
    def check_series_parallel(self, series_config: Dict, server_config: Dict, 
                            token: str, check_config: Dict) -> List[EpisodeResult]:
        """Check series using parallel processing"""
        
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
# HTML REPORT GENERATOR FOR FOLDERS
# =============================================================================

class FolderHTMLReportGenerator:
    """Generates HTML reports for entire folders"""
    
    @staticmethod
    def generate_folder_report(all_results: List[EpisodeResult], folder_name: str, 
                             series_list: List[Dict], server_url: str, 
                             total_duration: float) -> str:
        """Generate comprehensive HTML report for entire folder"""
        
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
        filename = f"folder_report_{folder_name}_{timestamp}.html"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Folder VOD Report - {folder_name}</title>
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
            <h1>📁 Folder VOD Report</h1>
            <p>Folder: {folder_name} | {len(series_list)} Series | Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number info">{len(series_list)}</div>
                <div class="stat-label">Series Checked</div>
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
            <p>{overall_success_rate:.1f}% of all episodes in folder '{folder_name}' are working correctly</p>
        </div>
"""
        
        # Add each series section
        for series_name, results in series_results.items():
            working_count = sum(1 for r in results if r.is_working)
            failed_count = len(results) - working_count
            success_rate = (working_count / len(results)) * 100 if results else 0
            series_response_times = [r.response_time for r in results if r.response_time > 0]
            series_avg_time = sum(series_response_times) / len(series_response_times) if series_response_times else 0
            
            html_content += f"""
        <div class="series-section">
            <div class="series-header" onclick="toggleContent('{series_name}')">
                <h3>📺 {series_name}</h3>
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
            <p>🔧 Generated by Folder VOD Checker</p>
            <p>Complete folder analysis of '{folder_name}' including {total_episodes} episodes across {len(series_list)} series.</p>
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
# INTERACTIVE SETUP FOR FOLDER CHECKING
# =============================================================================

def interactive_folder_setup():
    """Interactive setup for folder checking"""
    print("📁 Folder VOD Checker - Interactive Setup")
    print("=" * 70)
    
    # Get token
    print("🔑 STEP 1: Authentication Token")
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
    
    # Server URL
    print("\n🌐 STEP 2: Server Configuration")
    server = input("🌐 Server URL (default: https://edge66.magictvbox.com): ").strip()
    if not server:
        server = "https://edge66.magictvbox.com"
    
    # Discover folders
    print(f"\n📁 STEP 3: Folder Selection")
    available_folders = discover_folders_from_server(server, token)
    
    if not available_folders:
        print("⚠️  No folders discovered. Please enter manually:")
        custom_folder = input("📁 Enter folder name (e.g., ramadan2024): ").strip()
        if not custom_folder:
            print("❌ Folder name is required!")
            return None
        selected_folder = custom_folder
    else:
        print(f"\n📋 Available Folders ({len(available_folders)} found):")
        for i, folder in enumerate(available_folders, 1):
            print(f"  {i:2d}. {folder['display']}")
        
        print(f"\n📝 Selection Options:")
        print(f"  • Enter number for specific folder (e.g., 1)")
        print(f"  • Enter 'custom' to manually specify a folder")
        
        choice = input("\n👉 Your choice: ").strip().lower()
        
        if choice == 'custom':
            custom_folder = input("📁 Enter folder name (e.g., ramadan2024): ").strip()
            if not custom_folder:
                print("❌ Folder name is required!")
                return None
            selected_folder = custom_folder
        else:
            try:
                folder_num = int(choice)
                if 1 <= folder_num <= len(available_folders):
                    selected_folder = available_folders[folder_num-1]['name']
                    print(f"✅ Selected folder: {available_folders[folder_num-1]['display']}")
                else:
                    print("❌ Invalid folder number!")
                    return None
            except ValueError:
                print("❌ Invalid selection!")
                return None
    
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
        'folder': selected_folder,
        'max_episodes': max_episodes,
        'workers': workers,
        'timeout': timeout,
        'retries': retries
    }

# =============================================================================
# MAIN APPLICATION
# =============================================================================

def main():
    """Main function for folder VOD checking"""
    
    parser = argparse.ArgumentParser(description="Folder VOD Checker - Check all series in a folder")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive setup mode")
    parser.add_argument("--folder", help="Folder name to check (e.g., ramadan2024)")
    parser.add_argument("--token", help="Authentication token")
    parser.add_argument("--server", default="https://edge66.magictvbox.com", help="Server URL")
    parser.add_argument("--max-episodes", type=int, default=30, help="Max episodes per series")
    parser.add_argument("--workers", type=int, default=8, help="Number of parallel workers")
    parser.add_argument("--timeout", type=int, default=10, help="Request timeout")
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts")
    
    args = parser.parse_args()
    
    # Interactive mode or missing required arguments
    if args.interactive or not args.token or not args.folder:
        config = interactive_folder_setup()
        if not config:
            return
        
        token = config['token']
        server = config['server']
        folder = config['folder']
        max_episodes = config['max_episodes']
        workers = config['workers']
        timeout = config['timeout']
        retries = config['retries']
    else:
        token = args.token
        server = args.server
        folder = args.folder
        max_episodes = args.max_episodes
        workers = args.workers
        timeout = args.timeout
        retries = args.retries
    
    print(f"\n📁 Folder VOD Checker")
    print(f"{'='*70}")
    print(f"🌐 Server: {server}")
    print(f"📁 Folder: {folder}")
    print(f"📺 Max episodes per series: {max_episodes}")
    print(f"👥 Parallel workers: {workers}")
    print(f"🔑 Token: {token[:20]}...")
    print(f"{'='*70}")
    
    # Discover series in folder
    series_list = discover_series_in_folder(server, token, folder)
    
    if not series_list:
        print(f"❌ No series found in folder '{folder}'")
        return
    
    print(f"\n📊 Found {len(series_list)} series in folder '{folder}':")
    for series in series_list:
        print(f"   • {series['display']}")
    
    # Confirm before starting
    print(f"\n⚠️  This will check {len(series_list)} series with up to {max_episodes} episodes each")
    print(f"   Estimated total episodes: {len(series_list) * max_episodes}")
    try:
        input("\nPress Enter to start checking, or Ctrl+C to cancel...")
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user.")
        return
    
    # Initialize checker
    checker = FolderVODChecker(max_workers=workers)
    
    try:
        all_results = []
        total_start_time = time.time()
        
        # Check each series in the folder
        for i, series_info in enumerate(series_list, 1):
            print(f"\n📺 Checking Series {i}/{len(series_list)}: {series_info['display']}")
            print("─" * 70)
            
            # Configuration for this series
            series_config = {
                'path': series_info['path'],
                'max_episodes': max_episodes,
                'episode_pattern': f"{series_info['name']}{{episode_number}}.mp4",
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
        html_file = FolderHTMLReportGenerator.generate_folder_report(
            all_results, folder, series_list, server, total_duration
        )
        
        # Print final summary
        print(f"\n{'='*70}")
        print(f"🎉 FOLDER CHECK COMPLETE")
        print(f"{'='*70}")
        print(f"📁 Folder: {folder}")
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

