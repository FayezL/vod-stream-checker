#!/usr/bin/env python3
"""
Test the exact URLs from the diagnostic tool vs our script
"""

import requests

SERVER_URL = "https://edge66.magictvbox.com"
TOKEN = "ADM1-1757628235-9c21b9a497b5aeb80ef6cef244ce0b9b67cf35de"

def test_urls():
    """Test different URL patterns for episode 26."""
    
    episode_name = "series/ramadan2024/al_hashasheen/al_hashasheen26.mp4"
    
    # URLs to test
    test_urls = [
        # Our script's primary URL
        f"{SERVER_URL}/library/{episode_name}/tracks-a1/index.fmp4.m3u8?token={TOKEN}",
        
        # Diagnostic tool's URL (with typo)
        "http://edge66.magictvbox.com/video/series/ramadan2024/al_hashasheen/al_hashaseen26.mp4/index.m3u8",
        
        # Corrected diagnostic tool URL
        "http://edge66.magictvbox.com/video/series/ramadan2024/al_hashasheen/al_hashasheen26.mp4/index.m3u8",
        
        # Our script's alternative URL
        f"{SERVER_URL}/video/{episode_name}/index.m3u8?token={TOKEN}",
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Referer': f"{SERVER_URL}/admin/"
    }
    
    print("Testing Episode 26 URLs:")
    print("=" * 80)
    
    for i, url in enumerate(test_urls, 1):
        print(f"\nTest {i}: {url}")
        print("-" * 80)
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            print(f"Status Code: {response.status_code}")
            print(f"Content Type: {response.headers.get('content-type', 'Unknown')}")
            print(f"Content Length: {len(response.content)} bytes")
            print(f"Response Time: {response.elapsed.total_seconds():.2f}s")
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                if 'mpegurl' in content_type:
                    manifest = response.text
                    if '#EXTINF' in manifest:
                        print("✅ Contains video segments - VLC Compatible")
                    else:
                        print("❌ No video segments found")
                elif 'video' in content_type:
                    print("✅ Direct video file accessible")
                else:
                    print(f"⚠️  Unexpected content type: {content_type}")
            else:
                print(f"❌ HTTP Error: {response.status_code} - {response.reason}")
                
        except requests.exceptions.Timeout:
            print("❌ Request timeout (10s)")
        except requests.exceptions.ConnectionError:
            print("❌ Connection error")
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_urls()






