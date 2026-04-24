"""
Token Manager - Adapted from custom_paths_vod_checker for dashboard integration.
"""

import requests
import base64
import json
import os
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging
from pathlib import Path


class TokenManager:
    """
    Manages Flussonic authentication tokens with auto-refresh.
    Adapted from original token_manager.py for dashboard integration.
    """
    
    def __init__(self, server_url: str, username: str = "", password: str = ""):
        self.server_url = server_url.rstrip('/')
        self.username = username
        self.password = password
        self.token_endpoint = f"{self.server_url}/streamer/api/v3/admin_view_token"
        
        # Use dashboard data directory
        self.data_dir = Path("data")
        self.data_dir.mkdir(exist_ok=True)
        self.token_file = self.data_dir / "saved_token.json"
        self.config_file = self.data_dir / "token_config.json"
        
        self.logger = self._setup_logging()
        
        # Current token info
        self.current_token = None
        self.token_expires_at = None
        
        # Load existing config
        self._load_config()
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for token manager"""
        logging.basicConfig(level=logging.INFO)
        return logging.getLogger(__name__)
    
    def _load_config(self):
        """Load configuration from file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    
                # Use config values if not provided in constructor
                if not self.username:
                    self.username = config.get('username', '')
                if not self.password:
                    self.password = config.get('password', '')
                if not self.server_url or self.server_url == 'http://':
                    self.server_url = config.get('server_url', '').rstrip('/')
                    self.token_endpoint = f"{self.server_url}/streamer/api/v3/admin_view_token"
                    
        except Exception as e:
            self.logger.warning(f"Could not load config: {e}")
    
    def _save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            self.logger.warning(f"Could not save config: {e}")
    
    def encode_credentials(self) -> str:
        """Encode username:password to Base64 for Bearer auth"""
        credentials = f"{self.username}:{self.password}"
        return base64.b64encode(credentials.encode()).decode()
    
    def get_new_token(self) -> Optional[str]:
        """Get a fresh token from the API"""
        if not self.username or not self.password:
            self.logger.warning("Username or password not configured")
            return None
            
        try:
            # Prepare request exactly like the original
            encoded_creds = self.encode_credentials()
            headers = {
                'Authorization': f'Bearer {encoded_creds}',
                'Content-Type': 'application/json',
                'User-Agent': 'VOD-Dashboard/1.0'
            }
            
            self.logger.info(f"Getting new token from {self.token_endpoint}")
            
            response = requests.post(
                self.token_endpoint,
                headers=headers,
                timeout=30,
                verify=False  # For self-signed certificates
            )
            
            if response.status_code == 200:
                data = response.json()
                token = data.get('token')
                
                if token:
                    # Calculate expiration (tokens typically last 24 hours)
                    expires_at = datetime.now() + timedelta(hours=23)
                    
                    # Save token
                    self._save_token(token, expires_at)
                    
                    self.current_token = token
                    self.token_expires_at = expires_at
                    
                    self.logger.info(f"✅ Got new token: {token[:20]}...")
                    return token
                else:
                    self.logger.error("No token in API response")
                    
            else:
                self.logger.error(f"API request failed: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.logger.error(f"Failed to get token: {str(e)}")
        
        return None
    
    def _save_token(self, token: str, expires_at: datetime):
        """Save token to file"""
        try:
            token_data = {
                'token': token,
                'created_at': datetime.now().isoformat(),
                'expires_at': expires_at.isoformat(),
                'server_url': self.server_url,
                'username': self.username
            }
            
            with open(self.token_file, 'w') as f:
                json.dump(token_data, f, indent=2)
                
        except Exception as e:
            self.logger.warning(f"Could not save token: {e}")
    
    def load_saved_token(self) -> Optional[str]:
        """Load previously saved token if still valid"""
        try:
            if not self.token_file.exists():
                return None
                
            with open(self.token_file, 'r') as f:
                token_data = json.load(f)
            
            token = token_data.get('token')
            expires_str = token_data.get('expires_at')
            
            if not token or not expires_str:
                return None
            
            # Check if token is still valid
            expires_at = datetime.fromisoformat(expires_str)
            if datetime.now() >= expires_at:
                self.logger.info("Saved token has expired")
                return None
            
            self.current_token = token
            self.token_expires_at = expires_at
            
            self.logger.info(f"✅ Loaded saved token: {token[:20]}...")
            return token
            
        except Exception as e:
            self.logger.warning(f"Could not load saved token: {e}")
            return None
    
    def get_valid_token(self) -> Optional[str]:
        """Get a valid token - use saved if available, otherwise get new one"""
        
        # Try to use current token if we have one and it's valid
        if self.current_token and self.token_expires_at:
            if datetime.now() < self.token_expires_at:
                return self.current_token
        
        # Try to load saved token
        token = self.load_saved_token()
        if token:
            return token
        
        # Get new token
        return self.get_new_token()
    
    def is_token_valid(self, token: Optional[str] = None) -> bool:
        """Check if token is still valid"""
        if not token:
            token = self.current_token
        
        if not token:
            return False
        
        # Simple validation - try to make a basic request
        try:
            test_url = f"{self.server_url}/library/?token={token}"
            response = requests.head(test_url, timeout=10, verify=False)
            return response.status_code != 403  # 403 means invalid token
            
        except Exception:
            return False
    
    def get_token_info(self) -> Dict[str, Any]:
        """Get information about current token"""
        return {
            'has_token': bool(self.current_token),
            'token_preview': self.current_token[:20] + '...' if self.current_token else None,
            'expires_at': self.token_expires_at.isoformat() if self.token_expires_at else None,
            'is_valid': self.is_token_valid(),
            'server_url': self.server_url,
            'username': self.username,
            'has_credentials': bool(self.username and self.password)
        }


def get_automatic_token(server_url: str) -> Optional[str]:
    """
    Convenience function to get token automatically.
    Uses config from token_config.json if available.
    """
    try:
        # Try to load config from the parent directory (original checker location)
        config_paths = [
            Path("../custom_paths_vod_checker/token_config.json"),
            Path("data/token_config.json"),
            Path("token_config.json")
        ]
        
        config = None
        for config_path in config_paths:
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                break
        
        if not config:
            logging.warning("No token config found")
            return None
        
        username = config.get('username', '')
        password = config.get('password', '')
        
        if not username or not password:
            logging.warning("Username or password not found in config")
            return None
        
        token_manager = TokenManager(server_url, username, password)
        return token_manager.get_valid_token()
        
    except Exception as e:
        logging.error(f"Failed to get automatic token: {e}")
        return None






