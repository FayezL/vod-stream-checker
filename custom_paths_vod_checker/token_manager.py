#!/usr/bin/env python3
"""
Flussonic Token Manager - Automatic token acquisition and refresh
Uses the discovered API endpoint to get tokens automatically
"""

import requests
import base64
import json
import os
import sys
import time
import traceback
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
import logging
import ssl

class FlussonicTokenManager:
    """Manages Flussonic authentication tokens with auto-refresh"""
    
    def __init__(self, server_url: str, username: str, password: str, verify_ssl: bool = True):
        self.server_url = server_url.rstrip('/')
        self.username = username
        self.password = password
        self.verify_ssl = verify_ssl
        self.token_endpoint = f"{self.server_url}/streamer/api/v3/admin_view_token"
        self.token_file = "saved_token.json"
        self.logger = self.setup_logging()
        
        # Current token info
        self.current_token = None
        self.token_expires_at = None
        
    def setup_logging(self) -> logging.Logger:
        """Setup logging for token manager"""
        # Check if logging is already configured to avoid conflicts
        if not logging.root.handlers:
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                force=True
            )
        return logging.getLogger(__name__)
    
    def encode_credentials(self) -> str:
        """Encode username:password to Base64 for Bearer auth"""
        credentials = f"{self.username}:{self.password}"
        return base64.b64encode(credentials.encode()).decode()
    
    def validate_token_format(self, token: str) -> Tuple[bool, Optional[str]]:
        """Validate token format and expiry
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if not token:
            return False, "Token is empty"
        
        if not token.startswith('ADM1-'):
            return False, f"Token format invalid: should start with 'ADM1-'"
        
        token_parts = token.split('-')
        if len(token_parts) < 3:
            return False, f"Token format invalid: expected 'ADM1-{{timestamp}}-{{hash}}'"
        
        if not token_parts[1].isdigit():
            return False, f"Token timestamp invalid: '{token_parts[1]}' is not a number"
        
        try:
            timestamp = int(token_parts[1])
            expires_at = datetime.fromtimestamp(timestamp)
            now = datetime.now()
            
            if expires_at <= now:
                return False, f"Token expired at {expires_at}"
            
            return True, None
        except (ValueError, OSError) as e:
            return False, f"Token timestamp parsing error: {e}"
    
    def get_new_token(self) -> Optional[str]:
        """Get a fresh token from the API"""
        try:
            # Prepare request exactly like we discovered
            encoded_creds = self.encode_credentials()
            headers = {
                'Authorization': f'Bearer {encoded_creds}',
                'Accept': 'application/json, text/plain, */*',
                'Content-Type': 'application/json',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': f"{self.server_url}/admin/"
            }
            
            print(f"🔑 Requesting new token from {self.token_endpoint}")
            self.logger.info(f"🔑 Requesting new token from {self.token_endpoint}")
            
            # Make API call (POST with no body, just like we discovered)
            response = requests.post(
                self.token_endpoint,
                headers=headers,
                timeout=30,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                try:
                    data = response.json()
                except json.JSONDecodeError as e:
                    error_msg = f"❌ Invalid JSON response from server: {e}\nResponse text: {response.text[:200]}"
                    print(error_msg)
                    self.logger.error(error_msg)
                    return None
                
                token = data.get('token')
                
                if token:
                    # Validate token format
                    is_valid, error_msg = self.validate_token_format(token)
                    if not is_valid:
                        error_msg_full = f"❌ Token validation failed: {error_msg}"
                        print(error_msg_full)
                        self.logger.error(error_msg_full)
                        return None
                    
                    print(f"✅ Successfully obtained token: {token[:20]}...")
                    self.logger.info(f"✅ Successfully obtained token: {token[:20]}...")
                    
                    # Parse token expiry from format: ADM1-{timestamp}-{hash}
                    token_parts = token.split('-')
                    if len(token_parts) >= 2 and token_parts[1].isdigit():
                        # Convert timestamp to datetime
                        timestamp = int(token_parts[1])
                        expires_at = datetime.fromtimestamp(timestamp)
                        print(f"🕒 Token expires at: {expires_at}")
                        self.logger.info(f"🕒 Token expires at: {expires_at}")
                    else:
                        # Default to 24 hours from now if we can't parse
                        expires_at = datetime.now() + timedelta(hours=24)
                        warning_msg = "⚠️  Could not parse token expiry, assuming 24 hours"
                        print(warning_msg)
                        self.logger.warning(warning_msg)
                    
                    # Store token info
                    self.current_token = token
                    self.token_expires_at = expires_at
                    
                    # Save to file
                    self.save_token_to_file(token, expires_at)
                    
                    return token
                else:
                    error_msg = f"❌ No token found in API response. Response keys: {list(data.keys())}"
                    print(error_msg)
                    self.logger.error(error_msg)
                    return None
            elif response.status_code == 401:
                error_msg = f"❌ Authentication failed (401): Invalid username or password\nURL: {self.token_endpoint}"
                print(error_msg)
                self.logger.error(error_msg)
                return None
            elif response.status_code == 403:
                error_msg = f"❌ Access forbidden (403): Check user permissions\nURL: {self.token_endpoint}\nResponse: {response.text[:200]}"
                print(error_msg)
                self.logger.error(error_msg)
                return None
            elif response.status_code == 404:
                error_msg = f"❌ Endpoint not found (404): Check server URL\nURL: {self.token_endpoint}"
                print(error_msg)
                self.logger.error(error_msg)
                return None
            else:
                error_msg = f"❌ API request failed: HTTP {response.status_code}\nURL: {self.token_endpoint}\nResponse: {response.text[:500]}"
                print(error_msg)
                self.logger.error(error_msg)
                return None
                
        except requests.exceptions.SSLError as e:
            error_msg = f"❌ SSL Certificate error: {e}\nTip: If this is a self-signed certificate, you may need to disable SSL verification (not recommended for production)"
            print(error_msg)
            self.logger.error(error_msg)
            if hasattr(e, '__cause__') and e.__cause__:
                print(f"SSL Error details: {e.__cause__}")
            return None
        except requests.exceptions.Timeout as e:
            error_msg = f"❌ Request timeout: Server did not respond within 30 seconds\nURL: {self.token_endpoint}"
            print(error_msg)
            self.logger.error(error_msg)
            return None
        except requests.exceptions.ConnectionError as e:
            error_msg = f"❌ Connection error: Cannot reach server\nURL: {self.token_endpoint}\nError: {e}\nTip: Check your internet connection and server URL"
            print(error_msg)
            self.logger.error(error_msg)
            return None
        except requests.exceptions.RequestException as e:
            error_msg = f"❌ Network error getting token: {e}\nURL: {self.token_endpoint}"
            print(error_msg)
            self.logger.error(error_msg)
            return None
        except Exception as e:
            error_msg = f"❌ Unexpected error getting token: {e}\nURL: {self.token_endpoint}"
            print(error_msg)
            print(f"Traceback:\n{traceback.format_exc()}")
            self.logger.error(error_msg, exc_info=True)
            return None
    
    def save_token_to_file(self, token: str, expires_at: datetime):
        """Save token to file for persistence"""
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
            
            self.logger.info(f"💾 Token saved to {self.token_file}")
            
        except Exception as e:
            self.logger.warning(f"⚠️  Could not save token to file: {e}")
    
    def load_token_from_file(self) -> Optional[str]:
        """Load token from saved file if still valid"""
        try:
            if not os.path.exists(self.token_file):
                return None
            
            with open(self.token_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            token = data.get('token')
            expires_str = data.get('expires_at')
            
            if not token:
                self.logger.warning("⚠️  No token found in saved_token.json")
                return None
            
            # Validate token format first
            is_valid, error_msg = self.validate_token_format(token)
            if not is_valid:
                warning_msg = f"⚠️  Saved token is invalid: {error_msg}. Will get new token."
                print(warning_msg)
                self.logger.warning(warning_msg)
                # Clear invalid token file
                try:
                    os.remove(self.token_file)
                    print(f"🗑️  Removed invalid token file")
                except:
                    pass
                return None
            
            if expires_str:
                try:
                    # Check if token is still valid
                    expires_at = datetime.fromisoformat(expires_str)
                    now = datetime.now()
                    
                    # Add 5 minute buffer to avoid using tokens that expire very soon
                    if expires_at > now + timedelta(minutes=5):
                        self.current_token = token
                        self.token_expires_at = expires_at
                        
                        remaining_time = expires_at - now
                        print(f"✅ Loaded valid token from file: {token[:20]}...")
                        print(f"🕒 Token expires in: {remaining_time}")
                        self.logger.info(f"✅ Loaded valid token from file: {token[:20]}...")
                        self.logger.info(f"🕒 Token expires in: {remaining_time}")
                        
                        return token
                    else:
                        warning_msg = f"⏰ Saved token expired at {expires_at}, will get new one"
                        print(warning_msg)
                        self.logger.info(warning_msg)
                        return None
                except ValueError as e:
                    warning_msg = f"⚠️  Could not parse expiry date '{expires_str}': {e}. Token format validated, using token anyway."
                    print(warning_msg)
                    self.logger.warning(warning_msg)
                    # Token format is valid, use it even if expiry parsing fails
                    self.current_token = token
                    # Estimate expiry from token timestamp
                    token_parts = token.split('-')
                    if len(token_parts) >= 2 and token_parts[1].isdigit():
                        timestamp = int(token_parts[1])
                        self.token_expires_at = datetime.fromtimestamp(timestamp)
                    return token
            else:
                # No expiry info, but token format is valid
                warning_msg = "⚠️  No expiry info in saved token, but token format is valid. Using token."
                print(warning_msg)
                self.logger.warning(warning_msg)
                self.current_token = token
                # Estimate expiry from token timestamp
                token_parts = token.split('-')
                if len(token_parts) >= 2 and token_parts[1].isdigit():
                    timestamp = int(token_parts[1])
                    self.token_expires_at = datetime.fromtimestamp(timestamp)
                return token
                
        except json.JSONDecodeError as e:
            error_msg = f"⚠️  saved_token.json is corrupted (invalid JSON): {e}"
            print(error_msg)
            self.logger.warning(error_msg)
            # Try to backup corrupted file
            try:
                backup_file = f"{self.token_file}.corrupted"
                os.rename(self.token_file, backup_file)
                print(f"📦 Backed up corrupted file to {backup_file}")
            except:
                pass
            return None
        except FileNotFoundError:
            return None
        except PermissionError as e:
            error_msg = f"⚠️  Permission denied reading {self.token_file}: {e}"
            print(error_msg)
            self.logger.warning(error_msg)
            return None
        except Exception as e:
            error_msg = f"⚠️  Could not load token from file: {e}"
            print(error_msg)
            self.logger.warning(error_msg, exc_info=True)
            return None
    
    def is_token_valid(self) -> bool:
        """Check if current token is still valid"""
        if not self.current_token or not self.token_expires_at:
            return False
        
        # Add 5 minute buffer
        return datetime.now() + timedelta(minutes=5) < self.token_expires_at
    
    def get_valid_token(self) -> Optional[str]:
        """Get a valid token, refreshing if necessary"""
        
        # First try to use current token
        if self.is_token_valid():
            self.logger.info(f"✅ Using current valid token: {self.current_token[:20]}...")
            return self.current_token
        
        # Try to load from file
        token = self.load_token_from_file()
        if token:
            return token
        
        # Get new token from API
        self.logger.info("🔄 Getting fresh token from API...")
        return self.get_new_token()
    
    def test_token(self, token: str) -> bool:
        """Test if a token works by making a test request"""
        try:
            test_url = f"{self.server_url}/library/series/?token={token}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': '*/*',
                'Referer': f"{self.server_url}/admin/"
            }
            
            response = requests.get(test_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("✅ Token test successful")
                return True
            elif response.status_code == 403:
                self.logger.warning("❌ Token test failed - token invalid/expired")
                return False
            else:
                self.logger.warning(f"⚠️  Token test returned {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Error testing token: {e}")
            return False
    
    def refresh_token(self) -> Optional[str]:
        """Force refresh the token"""
        self.logger.info("🔄 Force refreshing token...")
        self.current_token = None
        self.token_expires_at = None
        return self.get_new_token()
    
    def clear_saved_token(self):
        """Clear saved token file"""
        try:
            if os.path.exists(self.token_file):
                os.remove(self.token_file)
                self.logger.info(f"🗑️  Cleared saved token file: {self.token_file}")
        except Exception as e:
            self.logger.warning(f"⚠️  Could not clear token file: {e}")
    
    def get_token_info(self) -> Dict[str, Any]:
        """Get information about current token"""
        info = {
            'has_token': bool(self.current_token),
            'token_preview': self.current_token[:20] + '...' if self.current_token else None,
            'expires_at': self.token_expires_at.isoformat() if self.token_expires_at else None,
            'is_valid': self.is_token_valid(),
            'server_url': self.server_url,
            'username': self.username
        }
        
        if self.token_expires_at:
            remaining = self.token_expires_at - datetime.now()
            info['expires_in_seconds'] = int(remaining.total_seconds())
            info['expires_in_human'] = str(remaining).split('.')[0]  # Remove microseconds
        
        return info

def main():
    """Test the token manager"""
    print("🔑 Flussonic Token Manager Test")
    print("=" * 50)
    
    # Load credentials from config
    config_file = "token_config.json"
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        server_url = config.get('server_url', 'https://your-server.example.com')
        username = config.get('username', 'your_username')
        password = config.get('password', 'your_password')
    else:
        # Use defaults
        server_url = 'https://your-server.example.com'
        username = 'your_username'
        password = 'your_password'
    
    print(f"🌐 Server: {server_url}")
    print(f"👤 Username: {username}")
    print()
    
    # Create token manager
    token_manager = FlussonicTokenManager(server_url, username, password)
    
    # Get token
    token = token_manager.get_valid_token()
    
    if token:
        print(f"✅ Successfully obtained token: {token[:30]}...")
        
        # Test the token
        print("\n🧪 Testing token...")
        if token_manager.test_token(token):
            print("✅ Token is working correctly!")
        else:
            print("❌ Token test failed!")
        
        # Show token info
        print("\n📊 Token Information:")
        info = token_manager.get_token_info()
        for key, value in info.items():
            print(f"   {key}: {value}")
    else:
        print("❌ Failed to obtain token!")

if __name__ == "__main__":
    main()