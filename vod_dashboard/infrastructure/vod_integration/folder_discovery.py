"""
Folder Discovery Checker - Dashboard integration for automatic folder discovery.
"""

import os
import requests
import asyncio
import time
from typing import List, Dict, Optional, Callable, Tuple
from datetime import datetime
import re

from .vod_checker import VODChecker, EpisodeResult
from .token_manager import TokenManager, get_automatic_token


class FolderDiscoveryChecker:
    """
    Folder discovery checker integrated with dashboard.
    Handles automatic server scanning and series discovery.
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
        self.discovery_callback: Optional[Callable] = None
    
    def set_callbacks(self, 
                     progress_callback: Optional[Callable] = None,
                     status_callback: Optional[Callable] = None,
                     discovery_callback: Optional[Callable] = None):
        """Set callbacks for dashboard integration"""
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        self.discovery_callback = discovery_callback
        
        # Pass callbacks to VOD checker
        if progress_callback:
            self.vod_checker.set_progress_callback(progress_callback)
        if status_callback:
            self.vod_checker.set_status_callback(status_callback)
    
    def ensure_token(self) -> Optional[str]:
        """Ensure we have a valid token"""
        if self.status_callback:
            self.status_callback("🔑 Checking authentication...")
        
        token = self.token_manager.get_valid_token()
        
        if not token:
            if self.status_callback:
                self.status_callback("🔑 Attempting automatic token acquisition...")
            
            token = get_automatic_token(self.server_url)
            
            if token:
                self.token_manager.current_token = token
        
        if token:
            if self.status_callback:
                self.status_callback("✅ Authentication successful")
        else:
            if self.status_callback:
                self.status_callback("❌ Authentication failed")
        
        return token
    
    def discover_folders(self, token: str, pattern: str = "") -> List[Dict[str, any]]:
        """Discover folders on the server"""
        try:
            library_url = f"{self.server_url}/library/?token={token}"
            
            if self.status_callback:
                self.status_callback("🔍 Scanning server directories...")
            
            response = requests.get(library_url, timeout=30, verify=False)
            
            if response.status_code != 200:
                return []
            
            # Parse the directory listing (simplified)
            folders = []
            content = response.text
            
            # Look for directory links (this is a simplified parser)
            import re
            folder_pattern = r'href="([^"]+)/"'
            matches = re.findall(folder_pattern, content)
            
            for match in matches:
                if match.startswith('.') or match in ['..', '.']:
                    continue
                
                # Apply pattern filter if provided
                if pattern and pattern.lower() not in match.lower():
                    continue
                
                # Try to get folder info
                folder_info = self._get_folder_info(token, match)
                if folder_info:
                    folders.append(folder_info)
            
            return folders
            
        except Exception as e:
            if self.status_callback:
                self.status_callback(f"❌ Discovery failed: {str(e)}")
            return []
    
    def _get_folder_info(self, token: str, folder_name: str) -> Optional[Dict[str, any]]:
        """Get information about a specific folder"""
        try:
            folder_url = f"{self.server_url}/library/{folder_name}/?token={token}"
            response = requests.get(folder_url, timeout=10, verify=False)
            
            if response.status_code != 200:
                return None
            
            # Count series and estimate episodes
            content = response.text
            series_pattern = r'href="([^"]+)/"'
            series_matches = re.findall(series_pattern, content)
            
            # Filter out navigation entries
            series_count = len([m for m in series_matches if not m.startswith('.') and m not in ['..', '.']])
            
            # Estimate total episodes (rough calculation)
            estimated_episodes = series_count * 30  # Assume average 30 episodes per series
            
            return {
                'name': folder_name,
                'path': f"series/{folder_name}",
                'series_count': series_count,
                'estimated_episodes': estimated_episodes,
                'size': f"{estimated_episodes * 0.8:.1f} GB",  # Rough size estimate
                'status': 'ready'
            }
            
        except Exception:
            return None
    
    def discover_series_in_folder(self, token: str, folder_name: str) -> List[Dict[str, any]]:
        """Discover individual series within a folder"""
        try:
            folder_url = f"{self.server_url}/library/series/{folder_name}/?token={token}"
            
            if self.status_callback:
                self.status_callback(f"🔍 Scanning folder: {folder_name}")
            
            response = requests.get(folder_url, timeout=30, verify=False)
            
            if response.status_code != 200:
                return []
            
            series_list = []
            content = response.text
            
            # Parse series directories
            series_pattern = r'href="([^"]+)/"'
            matches = re.findall(series_pattern, content)
            
            for match in matches:
                if match.startswith('.') or match in ['..', '.']:
                    continue
                
                series_info = self._get_series_info(token, folder_name, match)
                if series_info:
                    series_list.append(series_info)
            
            return series_list
            
        except Exception as e:
            if self.status_callback:
                self.status_callback(f"❌ Failed to scan folder {folder_name}: {str(e)}")
            return []
    
    def _get_series_info(self, token: str, folder_name: str, series_name: str) -> Optional[Dict[str, any]]:
        """Get information about a specific series"""
        try:
            series_url = f"{self.server_url}/library/series/{folder_name}/{series_name}/?token={token}"
            response = requests.head(series_url, timeout=5, verify=False)
            
            if response.status_code != 200:
                return None
            
            # Estimate episode count (this would need more sophisticated logic in production)
            episode_count = 30  # Default estimate
            
            return {
                'name': series_name,
                'path': f"series/{folder_name}/{series_name}",
                'folder': folder_name,
                'episodes': episode_count,
                'size': f"{episode_count * 0.8:.1f} GB",
                'status': 'ready'
            }
            
        except Exception:
            return None
    
    async def discover_content_async(self, 
                                   discovery_mode: str = "All Folders",
                                   specific_folder: str = "",
                                   pattern: str = "") -> Dict[str, any]:
        """
        Async method to discover content - suitable for dashboard integration.
        """
        
        # Ensure we have a valid token
        token = self.ensure_token()
        if not token:
            return {
                'success': False,
                'error': 'Could not obtain authentication token',
                'folders': [],
                'series': []
            }
        
        try:
            folders = []
            series = []
            
            if discovery_mode == "All Folders":
                if self.status_callback:
                    self.status_callback("🔍 Discovering all folders...")
                
                folders = await asyncio.get_event_loop().run_in_executor(
                    None, self.discover_folders, token, pattern
                )
                
            elif discovery_mode == "Specific Folder" and specific_folder:
                if self.status_callback:
                    self.status_callback(f"🔍 Discovering series in folder: {specific_folder}")
                
                series = await asyncio.get_event_loop().run_in_executor(
                    None, self.discover_series_in_folder, token, specific_folder
                )
                
            elif discovery_mode == "By Pattern" and pattern:
                if self.status_callback:
                    self.status_callback(f"🔍 Searching for pattern: {pattern}")
                
                folders = await asyncio.get_event_loop().run_in_executor(
                    None, self.discover_folders, token, pattern
                )
            
            # Notify discovery callback
            result = {
                'success': True,
                'folders': folders,
                'series': series,
                'total_folders': len(folders),
                'total_series': len(series),
                'discovered_at': datetime.now().isoformat()
            }
            
            if self.discovery_callback:
                self.discovery_callback(result)
            
            if self.status_callback:
                total_found = len(folders) + len(series)
                self.status_callback(f"✅ Discovery complete! Found {total_found} items")
            
            return result
            
        except Exception as e:
            error_msg = f"Discovery failed: {str(e)}"
            if self.status_callback:
                self.status_callback(f"❌ {error_msg}")
            
            return {
                'success': False,
                'error': error_msg,
                'folders': [],
                'series': []
            }
    
    def discover_content(self, *args, **kwargs) -> Dict[str, any]:
        """Synchronous wrapper for async discovery method"""
        return asyncio.run(self.discover_content_async(*args, **kwargs))






