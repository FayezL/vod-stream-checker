#!/usr/bin/env python3
"""
Enhanced Flussonic VOD Checker - Version 2
Features: HTML Reports, Parallel Processing, Advanced Analytics
"""

import requests
import time
import json
import os
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from tqdm import tqdm
import argparse
import logging

# =============================================================================
# HTML REPORT GENERATOR
# =============================================================================

class HTMLReportGenerator:
    """Generates beautiful HTML reports"""
    
    @staticmethod
    def generate_html_report(results: List['EpisodeResult'], series_name: str, 
                           server_url: str, check_duration: float) -> str:
        """Generate comprehensive HTML report"""
        
        working_count = sum(1 for r in results if r.is_working)
        failed_count = len(results) - working_count
        success_rate = (working_count / len(results)) * 100 if results else 0
        
        # Calculate statistics
        response_times = [r.response_time for r in results if r.response_time > 0]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        min_response_time = min(response_times) if response_times else 0
        max_response_time = max(response_times) if response_times else 0
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"vod_report_{series_name}_{timestamp}.html"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VOD Check Report - {series_name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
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
        
        .results-section {{
            padding: 30px;
        }}
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        .results-table th,
        .results-table td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        .results-table th {{
            background-color: #f8f9fa;
            font-weight: 600;
            color: #333;
        }}
        .status-badge {{
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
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
        .chart-container {{
            padding: 30px;
            text-align: center;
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
        .footer {{
            background-color: #f8f9fa;
            padding: 20px 30px;
            color: #666;
            font-size: 0.9em;
        }}
        .response-time-chart {{
            display: flex;
            align-items: end;
            justify-content: space-around;
            height: 200px;
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
        }}
        .bar {{
            background: linear-gradient(to top, #667eea, #764ba2);
            border-radius: 4px 4px 0 0;
            min-width: 20px;
            margin: 0 2px;
            position: relative;
        }}
        .bar-label {{
            position: absolute;
            bottom: -25px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 0.8em;
            color: #666;
        }}
        @media (max-width: 768px) {{
            .stats {{
                grid-template-columns: 1fr;
            }}
            .results-table {{
                font-size: 0.9em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎬 VOD Check Report</h1>
            <p>Series: {series_name} | Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number success">{working_count}</div>
                <div class="stat-label">Working Episodes</div>
            </div>
            <div class="stat-card">
                <div class="stat-number danger">{failed_count}</div>
                <div class="stat-label">Failed Episodes</div>
            </div>
            <div class="stat-card">
                <div class="stat-number info">{success_rate:.1f}%</div>
                <div class="stat-label">Success Rate</div>
            </div>
            <div class="stat-card">
                <div class="stat-number warning">{avg_response_time:.2f}s</div>
                <div class="stat-label">Avg Response Time</div>
            </div>
        </div>
        
        <div class="chart-container">
            <h3>Success Rate</h3>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {success_rate}%"></div>
            </div>
            <p>{success_rate:.1f}% of episodes are working correctly</p>
        </div>
        
        <div class="results-section">
            <h3>📊 Performance Statistics</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin: 20px 0;">
                <div style="background: #f8f9fa; padding: 15px; border-radius: 8px;">
                    <strong>Check Duration:</strong> {check_duration:.2f} seconds
                </div>
                <div style="background: #f8f9fa; padding: 15px; border-radius: 8px;">
                    <strong>Fastest Response:</strong> {min_response_time:.2f}s
                </div>
                <div style="background: #f8f9fa; padding: 15px; border-radius: 8px;">
                    <strong>Slowest Response:</strong> {max_response_time:.2f}s
                </div>
                <div style="background: #f8f9fa; padding: 15px; border-radius: 8px;">
                    <strong>Server:</strong> {server_url}
                </div>
            </div>
        </div>
        
        <div class="results-section">
            <h3>📋 Detailed Results</h3>
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Episode</th>
                        <th>Status</th>
                        <th>Response Time</th>
                        <th>VLC Compatible</th>
                        <th>Working URLs</th>
                        <th>Error Details</th>
                    </tr>
                </thead>
                <tbody>
"""
        
        # Add episode results
        for result in results:
            status_class = "status-working" if result.is_working else "status-failed"
            status_text = "✅ Working" if result.is_working else "❌ Failed"
            vlc_compatible = "Yes" if result.vlc_compatible else "No"
            working_urls_count = len(result.working_urls)
            response_time = f"{result.response_time:.2f}s" if result.response_time > 0 else "N/A"
            
            html_content += f"""
                    <tr>
                        <td><strong>Episode {result.episode_number}</strong></td>
                        <td><span class="status-badge {status_class}">{status_text}</span></td>
                        <td>{response_time}</td>
                        <td>{vlc_compatible}</td>
                        <td>{working_urls_count}</td>
                        <td>{result.error_message[:50]}{'...' if len(result.error_message) > 50 else ''}</td>
                    </tr>
"""
        
        html_content += f"""
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>🔧 Generated by Enhanced Flussonic VOD Checker v2.0</p>
            <p>Report includes comprehensive testing of {len(results)} episodes with multiple URL patterns and VLC compatibility checks.</p>
        </div>
    </div>
    
    <script>
        // Add some interactivity
        document.addEventListener('DOMContentLoaded', function() {{
            // Animate progress bar
            const progressBar = document.querySelector('.progress-fill');
            progressBar.style.width = '0%';
            setTimeout(() => {{
                progressBar.style.width = '{success_rate}%';
            }}, 500);
            
            // Add hover effects to table rows
            const tableRows = document.querySelectorAll('.results-table tbody tr');
            tableRows.forEach(row => {{
                row.addEventListener('mouseenter', function() {{
                    this.style.backgroundColor = '#f8f9fa';
                }});
                row.addEventListener('mouseleave', function() {{
                    this.style.backgroundColor = '';
                }});
            }});
        }});
    </script>
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filename

# =============================================================================
# PARALLEL PROCESSING CHECKER
# =============================================================================

class ParallelVODChecker:
    """VOD checker with parallel processing capabilities"""
    
    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.session_lock = threading.Lock()
        self.logger = self.setup_logging()
    
    def setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('parallel_vod_checker.log'),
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
    
    def check_episode_parallel(self, episode_data: Tuple) -> 'EpisodeResult':
        """Check episode in parallel thread"""
        episode_number, series_config, server_config, token, check_config = episode_data
        
        # Create thread-local session
        session = self.create_session()
        
        result = EpisodeResult(episode_number, series_config['path'])
        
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
                            token: str, check_config: Dict) -> List['EpisodeResult']:
        """Check series using parallel processing"""
        
        self.logger.info(f"Starting parallel check for series: {series_config['path']}")
        self.logger.info(f"Max workers: {self.max_workers}")
        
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
            with tqdm(total=len(future_to_episode), desc="Checking episodes (parallel)") as pbar:
                for future in as_completed(future_to_episode):
                    episode_num = future_to_episode[future]
                    try:
                        result = future.result()
                        results.append(result)
                        
                        status = "✅" if result.is_working else "❌"
                        pbar.set_postfix(
                            episode=episode_num,
                            status=status,
                            response_time=f"{result.response_time:.2f}s"
                        )
                        pbar.update(1)
                        
                    except Exception as e:
                        self.logger.error(f"Episode {episode_num} failed: {str(e)}")
                        pbar.update(1)
        
        # Sort results by episode number
        results.sort(key=lambda x: x.episode_number)
        return results

# =============================================================================
# EPISODE RESULT CLASS
# =============================================================================

@dataclass
class EpisodeResult:
    """Enhanced episode result with more details"""
    episode_number: int
    series_path: str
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

# =============================================================================
# SERIES DISCOVERY AND INTERACTIVE SETUP
# =============================================================================

def discover_series_from_server(server_url: str, token: str) -> List[str]:
    """Auto-discover available series from the server"""
    print("🔍 Auto-discovering series from server...")
    
    series_list = []
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*'
    })
    
    try:
        # Try to access the series directory
        url = f"{server_url}/library/series/?token={token}"
        response = session.get(url, timeout=15)
        
        if response.status_code == 200:
            content = response.text
            
            # Parse HTML to find series directories
            import re
            # Look for directory links in HTML listing
            matches = re.findall(r'href="([^"]+)/"[^>]*>([^<]+)', content)
            
            for match in matches:
                href, name = match
                # Skip parent directory and hidden files
                if not href.startswith('..') and not href.startswith('.') and href != '/':
                    series_path = f"series/{href.strip('/')}"
                    series_name = name.strip()
                    
                    if series_path not in series_list:
                        series_list.append({
                            'path': series_path,
                            'name': series_name,
                            'display': f"{series_name} ({series_path})"
                        })
                        print(f"  📁 Found: {series_name} -> {series_path}")
        
        # If no series found with basic method, try common patterns
        if not series_list:
            print("  🔍 Trying common series patterns...")
            common_patterns = [
                "ramadan2024", "ramadan2023", "2024", "2023", "movies", "drama", "comedy"
            ]
            
            for pattern in common_patterns:
                try:
                    pattern_url = f"{server_url}/library/series/{pattern}/?token={token}"
                    response = session.get(pattern_url, timeout=10)
                    
                    if response.status_code == 200:
                        content = response.text
                        matches = re.findall(r'href="([^"]+)/"[^>]*>([^<]+)', content)
                        
                        for match in matches:
                            href, name = match
                            if not href.startswith('..') and not href.startswith('.'):
                                series_path = f"series/{pattern}/{href.strip('/')}"
                                series_name = name.strip()
                                
                                series_list.append({
                                    'path': series_path,
                                    'name': series_name,
                                    'display': f"{series_name} ({series_path})"
                                })
                                print(f"  📁 Found: {series_name} -> {series_path}")
                except:
                    continue
    
    except Exception as e:
        print(f"  ⚠️  Auto-discovery failed: {e}")
        print("  💡 You can still enter series manually")
    
    return series_list

def interactive_setup():
    """Interactive setup for easy configuration"""
    print("🎬 Enhanced Flussonic VOD Checker v2.0 - Interactive Setup")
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
    
    # Server URL (default provided)
    print("\n🌐 STEP 2: Server Configuration")
    server = input("🌐 Server URL (default: https://edge66.magictvbox.com): ").strip()
    if not server:
        server = "https://edge66.magictvbox.com"
    
    # Auto-discover series
    print(f"\n📁 STEP 3: Series Selection")
    available_series = discover_series_from_server(server, token)
    
    selected_series = []
    
    if available_series:
        print(f"\n📋 Available Series ({len(available_series)} found):")
        for i, series in enumerate(available_series, 1):
            print(f"  {i:2d}. {series['display']}")
        
        print(f"\n📝 Selection Options:")
        print(f"  • Enter number(s) for specific series (e.g., 1,3,5)")
        print(f"  • Enter 'all' to check all series")
        print(f"  • Enter 'custom' to manually specify a series")
        
        choice = input("\n👉 Your choice: ").strip().lower()
        
        if choice == 'all':
            selected_series = available_series
            print(f"✅ Selected all {len(selected_series)} series")
        elif choice == 'custom':
            custom_path = input("📁 Enter custom series path (e.g., series/ramadan2024/al_hashasheen): ").strip()
            if custom_path:
                custom_name = custom_path.split('/')[-1]
                selected_series = [{
                    'path': custom_path,
                    'name': custom_name,
                    'display': f"{custom_name} ({custom_path})"
                }]
        else:
            # Parse numbers
            try:
                numbers = [int(x.strip()) for x in choice.replace(',', ' ').split() if x.strip().isdigit()]
                for num in numbers:
                    if 1 <= num <= len(available_series):
                        selected_series.append(available_series[num-1])
                
                if selected_series:
                    print(f"✅ Selected {len(selected_series)} series:")
                    for series in selected_series:
                        print(f"   • {series['display']}")
            except:
                print("❌ Invalid selection format")
                return None
    else:
        print("⚠️  No series auto-discovered. Please enter manually:")
        custom_path = input("📁 Enter series path (e.g., series/ramadan2024/al_hashasheen): ").strip()
        if custom_path:
            custom_name = custom_path.split('/')[-1]
            selected_series = [{
                'path': custom_path,
                'name': custom_name,
                'display': f"{custom_name} ({custom_path})"
            }]
    
    if not selected_series:
        print("❌ No series selected!")
        return None
    
    # Get episode settings
    print(f"\n⚙️  STEP 4: Episode Settings")
    max_episodes = input("📺 Max episodes per series (default: 30): ").strip()
    max_episodes = int(max_episodes) if max_episodes.isdigit() else 30
    
    # Get performance settings
    print(f"\n⚡ STEP 5: Performance Settings")
    workers = input("👥 Parallel workers (default: 5, max recommended: 10): ").strip()
    workers = int(workers) if workers.isdigit() and int(workers) <= 10 else 5
    
    timeout = input("⏱️  Request timeout in seconds (default: 10): ").strip()
    timeout = int(timeout) if timeout.isdigit() else 10
    
    retries = input("🔄 Retry attempts (default: 3): ").strip()
    retries = int(retries) if retries.isdigit() else 3
    
    # Report settings
    print(f"\n📊 STEP 6: Report Settings")
    html_report = input("📄 Generate HTML report? (Y/n): ").strip().lower()
    html_report = html_report != 'n'
    
    return {
        'token': token,
        'server': server,
        'series_list': selected_series,
        'max_episodes': max_episodes,
        'workers': workers,
        'timeout': timeout,
        'retries': retries,
        'html_report': html_report
    }

# =============================================================================
# MAIN APPLICATION
# =============================================================================

def main():
    """Enhanced main function with interactive setup and parallel processing"""
    
    parser = argparse.ArgumentParser(description="Enhanced Flussonic VOD Checker v2")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive setup mode")
    parser.add_argument("--series", help="Series name")
    parser.add_argument("--max-episodes", type=int, default=30, help="Maximum episodes to check")
    parser.add_argument("--workers", type=int, default=5, help="Number of parallel workers")
    parser.add_argument("--token", help="Authentication token")
    parser.add_argument("--server", default="https://edge66.magictvbox.com", help="Server URL")
    parser.add_argument("--series-path", help="Series path")
    parser.add_argument("--html-report", action="store_true", help="Generate HTML report")
    parser.add_argument("--timeout", type=int, default=10, help="Request timeout")
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts")
    
    args = parser.parse_args()
    
    # Interactive mode or missing required arguments
    if args.interactive or not args.token or not args.series_path:
        config = interactive_setup()
        if not config:
            return
        
        # Use interactive config
        token = config['token']
        server = config['server']
        series_list = config['series_list']
        max_episodes = config['max_episodes']
        workers = config['workers']
        timeout = config['timeout']
        retries = config['retries']
        html_report = config['html_report']
    else:
        # Use command line arguments
        token = args.token
        server = args.server
        series_list = [{
            'path': args.series_path,
            'name': args.series,
            'display': f"{args.series} ({args.series_path})"
        }]
        max_episodes = args.max_episodes
        workers = args.workers
        timeout = args.timeout
        retries = args.retries
        html_report = args.html_report
    
    print(f"\n🚀 Enhanced VOD Checker v2.0")
    print(f"{'='*70}")
    print(f"🌐 Server: {server}")
    print(f"📁 Series to check: {len(series_list)}")
    print(f"📺 Max episodes per series: {max_episodes}")
    print(f"👥 Parallel workers: {workers}")
    print(f"🔑 Token: {token[:20]}...")
    print(f"{'='*70}")
    
    # Initialize parallel checker
    checker = ParallelVODChecker(max_workers=workers)
    
    try:
        all_results = []
        total_start_time = time.time()
        
        # Check each series
        for i, series_info in enumerate(series_list, 1):
            print(f"\n📺 Checking Series {i}/{len(series_list)}: {series_info['display']}")
            print("─" * 70)
            
            # Extract series name from path for episode pattern
            series_name = series_info['name']
            series_path = series_info['path']
            
            # Configuration for this series
            series_config = {
                'path': series_path,
                'max_episodes': max_episodes,
                'episode_pattern': f"{series_name}{{episode_number}}.mp4",
                'series_name': series_name
            }
            
            server_config = {
                'url': server
            }
            
            check_config = {
                'timeout': timeout,
                'retry_count': retries
            }
            
            # Start timing for this series
            series_start_time = time.time()
            
            # Check series
            results = checker.check_series_parallel(
                series_config, server_config, token, check_config
            )
            
            # Calculate duration for this series
            series_duration = time.time() - series_start_time
            
            all_results.extend(results)
            
            # Generate HTML report for this series
            if html_report:
                html_file = HTMLReportGenerator.generate_html_report(
                    results, series_name, server, series_duration
                )
                print(f"📄 HTML report generated: {html_file}")
            
            # Print summary for this series
            working_count = sum(1 for r in results if r.is_working)
            failed_count = len(results) - working_count
            success_rate = (working_count / len(results)) * 100 if results else 0
            
            print(f"\n📊 Series Summary: {series_name}")
            print(f"⏱️  Duration: {series_duration:.2f} seconds")
            print(f"📊 Episodes checked: {len(results)}")
            print(f"✅ Working: {working_count}")
            print(f"❌ Failed: {failed_count}")
            print(f"📈 Success rate: {success_rate:.1f}%")
            
            if failed_count > 0:
                failed_episodes = [r.episode_number for r in results if not r.is_working]
                print(f"❌ Failed episodes: {', '.join(map(str, failed_episodes))}")
        
        # Overall summary
        total_duration = time.time() - total_start_time
        total_episodes = len(all_results)
        total_working = sum(1 for r in all_results if r.is_working)
        total_failed = total_episodes - total_working
        overall_success_rate = (total_working / total_episodes) * 100 if total_episodes else 0
        
        print(f"\n{'='*70}")
        print(f"🎉 OVERALL SUMMARY")
        print(f"{'='*70}")
        print(f"📁 Series checked: {len(series_list)}")
        print(f"📺 Total episodes: {total_episodes}")
        print(f"✅ Total working: {total_working}")
        print(f"❌ Total failed: {total_failed}")
        print(f"📈 Overall success rate: {overall_success_rate:.1f}%")
        print(f"⏱️  Total duration: {total_duration:.2f} seconds")
        
        # Performance stats
        response_times = [r.response_time for r in all_results if r.response_time > 0]
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            print(f"⚡ Average response time: {avg_response_time:.2f}s")
            print(f"🏃 Fastest response: {min(response_times):.2f}s")
            print(f"🐌 Slowest response: {max(response_times):.2f}s")
    
    except KeyboardInterrupt:
        print("\n⛔ Operation cancelled by user.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        logging.error(f"Unexpected error: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()
