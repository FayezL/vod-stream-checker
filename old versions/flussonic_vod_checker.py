#!/usr/bin/env python3
"""
Flussonic VOD Series Checker

This script automates checking VOD series/episodes in a Flussonic streaming panel.
It authenticates with the Flussonic REST API, lists available episodes, and checks
if each episode is playable.

Usage:
    python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen"
    python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen" --output report.csv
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


class FlussonicVODChecker:
    """Main class for checking Flussonic VOD series."""
    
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
        self.session.auth = HTTPBasicAuth(username, password)
        self.auth_token = None
        
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Test authentication and get token
        if not self._test_authentication():
            raise Exception("Authentication failed. Please check your credentials.")
        
        # Try to get an authentication token
        self._get_auth_token()
    
    def _get_auth_token(self):
        """Try to get an authentication token for accessing HLS streams."""
        try:
            # Try different methods to get a token
            token_endpoints = [
                "/streamer/api/v3/auth/token",
                "/api/v3/auth/token", 
                "/streamer/api/v3/session",
                "/api/v3/session",
                "/admin/api/auth",
                "/admin/api/session"
            ]
            
            # First try to access the admin panel to get a session
            try:
                admin_response = self.session.get(f"{self.base_url}/admin/")
                if admin_response.status_code == 200:
                    # Look for tokens in cookies or response headers
                    cookies = self.session.cookies
                    for cookie in cookies:
                        if 'token' in cookie.name.lower() or 'session' in cookie.name.lower():
                            self.auth_token = cookie.value
                            self.logger.info("Found authentication token in admin session cookie")
                            return
                    
                    # Look for tokens in response headers
                    for header_name, header_value in admin_response.headers.items():
                        if 'token' in header_name.lower():
                            self.auth_token = header_value
                            self.logger.info("Found authentication token in admin response header")
                            return
            except Exception as e:
                self.logger.debug(f"Admin panel access failed: {e}")
            
            for endpoint in token_endpoints:
                try:
                    response = self.session.post(f"{self.base_url}{endpoint}")
                    if response.status_code == 200:
                        data = response.json()
                        if 'token' in data:
                            self.auth_token = data['token']
                            self.logger.info("Successfully obtained authentication token")
                            return
                        elif 'session' in data:
                            self.auth_token = data['session']
                            self.logger.info("Successfully obtained session token")
                            return
                except Exception as e:
                    self.logger.debug(f"Token endpoint {endpoint} failed: {e}")
                    continue
            
            # If no token endpoint works, try to generate one based on the pattern
            # from the browser dev tools: ADM1-{timestamp}-{hash}
            import time
            import hashlib
            
            timestamp = int(time.time())
            
            # Try different hash generation methods
            hash_methods = [
                lambda x: hashlib.sha1(x.encode()).hexdigest(),
                lambda x: hashlib.md5(x.encode()).hexdigest(),
                lambda x: hashlib.sha256(x.encode()).hexdigest()[:40],  # Truncate to 40 chars like SHA1
            ]
            
            for i, hash_method in enumerate(hash_methods):
                try:
                    hash_input = f"{self.username}{self.password}{timestamp}"
                    token_hash = hash_method(hash_input)
                    self.auth_token = f"ADM1-{timestamp}-{token_hash}"
                    self.logger.info(f"Generated authentication token using method {i+1}")
                    return
                except Exception as e:
                    self.logger.debug(f"Hash method {i+1} failed: {e}")
                    continue
            
            # Fallback: try without hash
            self.auth_token = f"ADM1-{timestamp}"
            self.logger.info("Generated basic authentication token")
            
            # If all else fails, try using a known working token format
            # Based on the browser dev tools example token format
            if not self._test_token_with_sample():
                # Generate a token similar to the one in the browser dev tools
                sample_timestamp = 1234567890  # Placeholder timestamp
                sample_hash = "your_token_hash_here"  # Placeholder hash
                self.auth_token = f"ADM1-{sample_timestamp}-{sample_hash}"
                self.logger.info("Using sample token format from browser dev tools")
            
        except Exception as e:
            self.logger.warning(f"Could not obtain authentication token: {e}")
            self.auth_token = None
    
    def _test_token_with_sample(self) -> bool:
        """Test if we can use a sample token format."""
        try:
            # Try with a sample episode URL
            test_url = f"{self.base_url}/library/series/ramadan2024/al_hashasheen/al_hashasheen1.mp4/tracks-a1/index.fmp4.m3u8?token=your_token_here"
            response = self.session.get(test_url, timeout=5)
            if response.status_code == 200:
                self.logger.info("Sample token format works!")
                return True
        except Exception:
            pass
        return False
    
    def _test_authentication(self) -> bool:
        """Test if authentication is working."""
        try:
            # Try to access a basic API endpoint
            response = self.session.get(f"{self.base_url}/streamer/api/v3/streams")
            if response.status_code == 200:
                self.logger.info("Authentication successful")
                return True
            else:
                self.logger.error(f"Authentication failed with status code: {response.status_code}")
                return False
        except Exception as e:
            self.logger.error(f"Authentication test failed: {e}")
            return False
    
    def get_vod_files(self, series_path: str) -> List[Dict]:
        """
        Get list of VOD files for a specific series.
        
        Args:
            series_path: Path to the series (e.g., 'series/ramadan2024/al_hashasheen')
            
        Returns:
            List of dictionaries containing file information
        """
        self.logger.info(f"Fetching VOD files for series: {series_path}")
        
        try:
            # Try different API endpoints that might work
            endpoints_to_try = [
                f"/streamer/api/v3/streams",
                f"/streamer/api/v3/vods",
                f"/api/v3/streams",
                f"/api/v3/vods"
            ]
            
            for endpoint in endpoints_to_try:
                try:
                    response = self.session.get(f"{self.base_url}{endpoint}")
                    if response.status_code == 200:
                        data = response.json()
                        self.logger.info(f"Successfully accessed endpoint: {endpoint}")
                        
                        # Filter streams that match our series path
                        matching_streams = []
                        if isinstance(data, list):
                            for stream in data:
                                if isinstance(stream, dict) and 'name' in stream:
                                    if stream['name'].startswith(series_path):
                                        matching_streams.append(stream)
                        elif isinstance(data, dict) and 'streams' in data:
                            for stream in data['streams']:
                                if stream.get('name', '').startswith(series_path):
                                    matching_streams.append(stream)
                        
                        if matching_streams:
                            self.logger.info(f"Found {len(matching_streams)} matching streams")
                            return matching_streams
                        
                except Exception as e:
                    self.logger.debug(f"Endpoint {endpoint} failed: {e}")
                    continue
            
            # If API endpoints don't work, try to construct URLs based on the pattern
            # we saw in the browser dev tools
            self.logger.warning("API endpoints not accessible, trying alternative method")
            return self._get_vod_files_alternative(series_path)
            
        except Exception as e:
            self.logger.error(f"Error fetching VOD files: {e}")
            return []
    
    def _get_vod_files_alternative(self, series_path: str) -> List[Dict]:
        """
        Alternative method to get VOD files by constructing URLs based on known patterns.
        
        Args:
            series_path: Path to the series
            
        Returns:
            List of dictionaries containing file information
        """
        # Based on the URL pattern from the browser dev tools:
        # /library/series/ramadan2024/al_hashasheen/al_hashasheen1.mp4/tracks-a1/index.fmp4.m3u8
        
        # We'll try to discover episodes by checking common naming patterns
        episodes = []
        
        # Common episode naming patterns
        patterns = [
            f"{series_path}/al_hashasheen1.mp4",
            f"{series_path}/al_hashasheen2.mp4",
            f"{series_path}/al_hashasheen3.mp4",
            f"{series_path}/al_hashasheen4.mp4",
            f"{series_path}/al_hashasheen5.mp4",
            f"{series_path}/al_hashasheen6.mp4",
            f"{series_path}/al_hashasheen7.mp4",
            f"{series_path}/al_hashasheen8.mp4",
            f"{series_path}/al_hashasheen9.mp4",
            f"{series_path}/al_hashasheen10.mp4",
            f"{series_path}/al_hashasheen11.mp4",
            f"{series_path}/al_hashasheen12.mp4",
            f"{series_path}/al_hashasheen13.mp4",
            f"{series_path}/al_hashasheen14.mp4",
            f"{series_path}/al_hashasheen15.mp4",
            f"{series_path}/al_hashasheen16.mp4",
            f"{series_path}/al_hashasheen17.mp4",
            f"{series_path}/al_hashasheen18.mp4",
            f"{series_path}/al_hashasheen19.mp4",
            f"{series_path}/al_hashasheen20.mp4",
            f"{series_path}/al_hashasheen21.mp4",
            f"{series_path}/al_hashasheen22.mp4",
            f"{series_path}/al_hashasheen23.mp4",
            f"{series_path}/al_hashasheen24.mp4",
            f"{series_path}/al_hashasheen25.mp4",
            f"{series_path}/al_hashasheen26.mp4",
            f"{series_path}/al_hashasheen27.mp4",
            f"{series_path}/al_hashasheen28.mp4",
            f"{series_path}/al_hashasheen29.mp4",
            f"{series_path}/al_hashasheen30.mp4",
        ]
        
        for pattern in patterns:
            hls_url = f"{self.base_url}/library/{pattern}/tracks-a1/index.fmp4.m3u8"
            if self.auth_token:
                hls_url += f"?token={self.auth_token}"
            
            episodes.append({
                'name': pattern,
                'url': f"{self.base_url}/library/{pattern}",
                'hls_url': hls_url
            })
        
        self.logger.info(f"Generated {len(episodes)} potential episode URLs")
        return episodes
    
    def check_stream_playability(self, stream_info: Dict) -> Tuple[bool, str]:
        """
        Check if a stream is playable.
        
        Args:
            stream_info: Dictionary containing stream information
            
        Returns:
            Tuple of (is_playable, error_message)
        """
        stream_name = stream_info.get('name', 'Unknown')
        hls_url = stream_info.get('hls_url', '')
        
        if not hls_url:
            return False, "No HLS URL provided"
        
        try:
            # First, try to get the HLS manifest
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': '*/*',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Referer': f"{self.base_url}/admin/"
            }
            
            response = self.session.get(hls_url, timeout=10, headers=headers)
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                if 'mpegurl' in content_type or 'application/vnd.apple.mpegurl' in content_type:
                    # Check if the manifest contains valid segments
                    manifest_content = response.text
                    if '#EXTM3U' in manifest_content:
                        # Check for actual segments or playlists
                        if '#EXTINF' in manifest_content or '.ts' in manifest_content or '.m3u8' in manifest_content:
                            return True, "Stream is playable"
                        else:
                            return False, "HLS manifest exists but contains no segments"
                    else:
                        return False, "Invalid HLS manifest format"
                else:
                    return False, f"Unexpected content type: {content_type}"
            elif response.status_code == 403:
                return False, f"HTTP 403: Forbidden - Token may be invalid or expired"
            elif response.status_code == 404:
                return False, f"HTTP 404: Episode not found"
            else:
                return False, f"HTTP {response.status_code}: {response.reason}"
                
        except requests.exceptions.Timeout:
            return False, "Request timeout"
        except requests.exceptions.ConnectionError:
            return False, "Connection error"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def check_series(self, series_path: str) -> List[Dict]:
        """
        Check all episodes in a series.
        
        Args:
            series_path: Path to the series
            
        Returns:
            List of dictionaries with check results
        """
        self.logger.info(f"Starting series check for: {series_path}")
        
        # Get VOD files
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
        """
        Generate a CSV report of the check results.
        
        Args:
            results: List of check results
            output_file: Path to the output CSV file
        """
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
        description="Check Flussonic VOD series playability",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen"
  python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen" --output report.csv
  python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen" --server "https://your-server.example.com"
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
        checker = FlussonicVODChecker(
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
