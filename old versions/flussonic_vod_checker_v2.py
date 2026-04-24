#!/usr/bin/env python3
"""
Alternative Flussonic VOD Checker - Uses admin panel session to get valid tokens
"""

import argparse
import csv
import json
import logging
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

import requests
from requests.auth import HTTPBasicAuth


class FlussonicVODCheckerV2:
    """Alternative VOD checker that uses admin panel session."""
    
    def __init__(self, base_url: str, username: str, password: str):
        """
        Initialize the VOD checker.
        
        Args:
            base_url: Base URL of the Flussonic server (e.g., 'https://your-server.example.com')
            username: Admin username
            password: Admin password
        """
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Set up session with proper headers
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Authenticate and get session
        if not self._authenticate():
            raise Exception("Authentication failed. Please check your credentials.")
    
    def _authenticate(self) -> bool:
        """Authenticate with the Flussonic admin panel."""
        try:
            # First, try to access the admin panel
            admin_url = f"{self.base_url}/admin/"
            self.logger.info(f"Accessing admin panel: {admin_url}")
            
            # Try basic auth first
            response = self.session.get(admin_url, auth=HTTPBasicAuth(self.username, self.password))
            
            if response.status_code == 200:
                self.logger.info("Basic authentication successful")
                return True
            elif response.status_code == 401:
                # Try form-based authentication
                self.logger.info("Trying form-based authentication...")
                return self._form_authenticate()
            else:
                self.logger.error(f"Unexpected response: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Authentication error: {e}")
            return False
    
    def _form_authenticate(self) -> bool:
        """Try form-based authentication."""
        try:
            # Get the login page
            login_url = f"{self.base_url}/admin/login"
            response = self.session.get(login_url)
            
            if response.status_code == 200:
                # Try to submit login form
                login_data = {
                    'username': self.username,
                    'password': self.password,
                }
                
                response = self.session.post(login_url, data=login_data)
                if response.status_code == 200:
                    self.logger.info("Form authentication successful")
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Form authentication error: {e}")
            return False
    
    def get_vod_files(self, series_path: str) -> List[Dict]:
        """
        Get list of VOD files for a specific series.
        """
        self.logger.info(f"Fetching VOD files for series: {series_path}")
        
        # Try to access the VOD library through the admin panel
        try:
            # Try different admin panel endpoints
            endpoints = [
                f"/admin/#/vods/library/tree/0?query={series_path.split('/')[-1]}",
                f"/admin/api/vods",
                f"/admin/api/streams",
                f"/streamer/api/v3/streams",
                f"/streamer/api/v3/vods"
            ]
            
            for endpoint in endpoints:
                try:
                    url = f"{self.base_url}{endpoint}"
                    self.logger.debug(f"Trying endpoint: {url}")
                    
                    response = self.session.get(url)
                    if response.status_code == 200:
                        self.logger.info(f"Successfully accessed endpoint: {endpoint}")
                        
                        # Try to parse JSON response
                        try:
                            data = response.json()
                            if isinstance(data, list):
                                matching_streams = [s for s in data if isinstance(s, dict) and s.get('name', '').startswith(series_path)]
                            elif isinstance(data, dict) and 'streams' in data:
                                matching_streams = [s for s in data['streams'] if s.get('name', '').startswith(series_path)]
                            else:
                                matching_streams = []
                            
                            if matching_streams:
                                self.logger.info(f"Found {len(matching_streams)} matching streams via API")
                                return matching_streams
                        except json.JSONDecodeError:
                            # Not JSON, might be HTML
                            pass
                            
                except Exception as e:
                    self.logger.debug(f"Endpoint {endpoint} failed: {e}")
                    continue
            
            # If API doesn't work, use pattern-based discovery
            self.logger.warning("API endpoints not accessible, using pattern-based discovery")
            return self._get_vod_files_pattern(series_path)
            
        except Exception as e:
            self.logger.error(f"Error fetching VOD files: {e}")
            return []
    
    def _get_vod_files_pattern(self, series_path: str) -> List[Dict]:
        """Generate VOD files based on common patterns."""
        episodes = []
        
        # Generate episode patterns
        for i in range(1, 31):  # Check episodes 1-30
            episode_name = f"{series_path}/al_hashasheen{i}.mp4"
            episodes.append({
                'name': episode_name,
                'url': f"{self.base_url}/library/{episode_name}",
                'hls_url': f"{self.base_url}/library/{episode_name}/tracks-a1/index.fmp4.m3u8"
            })
        
        self.logger.info(f"Generated {len(episodes)} potential episode URLs")
        return episodes
    
    def check_stream_playability(self, stream_info: Dict) -> Tuple[bool, str]:
        """
        Check if a stream is playable by trying different authentication methods.
        """
        stream_name = stream_info.get('name', 'Unknown')
        hls_url = stream_info.get('hls_url', '')
        
        if not hls_url:
            return False, "No HLS URL provided"
        
        # Try different authentication methods
        auth_methods = [
            self._check_with_session,
            self._check_with_basic_auth,
            self._check_with_token_generation,
        ]
        
        for method in auth_methods:
            try:
                is_playable, error_message = method(hls_url)
                if is_playable:
                    return True, error_message
                elif "403" not in error_message and "401" not in error_message:
                    # If it's not an auth error, return the result
                    return is_playable, error_message
            except Exception as e:
                self.logger.debug(f"Auth method failed: {e}")
                continue
        
        return False, "All authentication methods failed"
    
    def _check_with_session(self, hls_url: str) -> Tuple[bool, str]:
        """Check using the current session."""
        try:
            response = self.session.get(hls_url, timeout=10)
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                if 'mpegurl' in content_type:
                    manifest_content = response.text
                    if '#EXTM3U' in manifest_content:
                        return True, "Stream is playable (session auth)"
                    else:
                        return False, "Invalid HLS manifest format"
                else:
                    return False, f"Unexpected content type: {content_type}"
            else:
                return False, f"HTTP {response.status_code}: {response.reason}"
                
        except Exception as e:
            return False, f"Session auth error: {str(e)}"
    
    def _check_with_basic_auth(self, hls_url: str) -> Tuple[bool, str]:
        """Check using basic authentication."""
        try:
            response = requests.get(
                hls_url, 
                auth=HTTPBasicAuth(self.username, self.password),
                timeout=10,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': '*/*',
                }
            )
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                if 'mpegurl' in content_type:
                    manifest_content = response.text
                    if '#EXTM3U' in manifest_content:
                        return True, "Stream is playable (basic auth)"
                    else:
                        return False, "Invalid HLS manifest format"
                else:
                    return False, f"Unexpected content type: {content_type}"
            else:
                return False, f"HTTP {response.status_code}: {response.reason}"
                
        except Exception as e:
            return False, f"Basic auth error: {str(e)}"
    
    def _check_with_token_generation(self, hls_url: str) -> Tuple[bool, str]:
        """Check using generated token."""
        try:
            import hashlib
            
            # Generate token similar to browser dev tools
            timestamp = int(time.time())
            hash_input = f"{self.username}{self.password}{timestamp}"
            token_hash = hashlib.sha1(hash_input.encode()).hexdigest()
            token = f"ADM1-{timestamp}-{token_hash}"
            
            # Add token to URL
            if '?' in hls_url:
                token_url = f"{hls_url}&token={token}"
            else:
                token_url = f"{hls_url}?token={token}"
            
            response = requests.get(
                token_url,
                timeout=10,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': '*/*',
                    'Referer': f"{self.base_url}/admin/"
                }
            )
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                if 'mpegurl' in content_type:
                    manifest_content = response.text
                    if '#EXTM3U' in manifest_content:
                        return True, "Stream is playable (generated token)"
                    else:
                        return False, "Invalid HLS manifest format"
                else:
                    return False, f"Unexpected content type: {content_type}"
            else:
                return False, f"HTTP {response.status_code}: {response.reason}"
                
        except Exception as e:
            return False, f"Token generation error: {str(e)}"
    
    def check_series(self, series_path: str) -> List[Dict]:
        """Check all episodes in a series."""
        self.logger.info(f"Starting series check for: {series_path}")
        
        vod_files = self.get_vod_files(series_path)
        
        if not vod_files:
            self.logger.warning(f"No VOD files found for series: {series_path}")
            return []
        
        results = []
        
        for i, vod_file in enumerate(vod_files, 1):
            stream_name = vod_file.get('name', f'Episode {i}')
            self.logger.info(f"Checking {stream_name}...")
            
            is_playable, error_message = self.check_stream_playability(vod_file)
            
            result = {
                'episode': stream_name,
                'episode_number': i,
                'status': '✅ Works' if is_playable else '❌ Failed',
                'is_playable': is_playable,
                'error_message': error_message,
                'url': vod_file.get('url', ''),
                'hls_url': vod_file.get('hls_url', ''),
                'checked_at': datetime.now().isoformat()
            }
            
            results.append(result)
            
            # Print result immediately
            print(f"{result['episode']} {result['status']}")
            if not is_playable:
                print(f"  Error: {error_message}")
            
            # Small delay to avoid overwhelming the server
            time.sleep(0.5)
        
        return results
    
    def generate_csv_report(self, results: List[Dict], output_file: str):
        """Generate a CSV report of the check results."""
        if not results:
            self.logger.warning("No results to write to CSV")
            return
        
        fieldnames = [
            'episode_number',
            'episode',
            'status',
            'is_playable',
            'error_message',
            'url',
            'hls_url',
            'checked_at'
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        
        self.logger.info(f"CSV report saved to: {output_file}")


def main():
    """Main function to run the VOD checker."""
    parser = argparse.ArgumentParser(
        description="Check Flussonic VOD series playability (Alternative Version)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python flussonic_vod_checker_v2.py --series "series/ramadan2024/al_hashasheen"
  python flussonic_vod_checker_v2.py --series "series/ramadan2024/al_hashasheen" --output report.csv
        """
    )
    
    parser.add_argument(
        '--series',
        required=True,
        help='Series path (e.g., "series/ramadan2024/al_hashasheen")'
    )
    
    parser.add_argument(
        '--server',
        default='https://your-server.example.com',
        help='Flussonic server URL (default: https://your-server.example.com)'
    )
    
    parser.add_argument(
        '--username',
        default='your_username',
        help='Admin username (default: your_username)'
    )
    
    parser.add_argument(
        '--password',
        default='your_password',
        help='Admin password (default: your_password)'
    )
    
    parser.add_argument(
        '--output',
        help='Output CSV file path (optional)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Initialize checker
        checker = FlussonicVODCheckerV2(
            base_url=args.server,
            username=args.username,
            password=args.password
        )
        
        # Check series
        results = checker.check_series(args.series)
        
        if not results:
            print("No episodes found or checked.")
            sys.exit(1)
        
        # Print summary
        total_episodes = len(results)
        working_episodes = sum(1 for r in results if r['is_playable'])
        failed_episodes = total_episodes - working_episodes
        
        print(f"\n{'='*50}")
        print(f"SUMMARY")
        print(f"{'='*50}")
        print(f"Total episodes: {total_episodes}")
        print(f"Working episodes: {working_episodes}")
        print(f"Failed episodes: {failed_episodes}")
        print(f"Success rate: {(working_episodes/total_episodes)*100:.1f}%")
        
        # Generate CSV report if requested
        if args.output:
            checker.generate_csv_report(results, args.output)
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

