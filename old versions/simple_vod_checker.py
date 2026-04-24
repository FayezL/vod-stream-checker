#!/usr/bin/env python3
"""
Simple Flussonic VOD Checker - Comprehensive Version

This script checks your Flussonic VOD series with multiple options:
1. Comprehensive check all episodes (default) - Tests every episode with multiple URL patterns
2. Detailed diagnosis of specific episode
3. Compare two episodes

Features:
- VLC compatibility testing for every episode
- Multiple URL pattern testing (6 different access methods)
- Detailed error reporting and diagnosis
- Episode comparison
- Comprehensive report generation
- Works with any series/episodes
- Finds alternative working URLs for problematic episodes

Just update the TOKEN and SERIES_PATH at the top of the file.
"""

import requests
import time
from datetime import datetime

# =============================================================================
# CONFIGURATION - CHANGE THESE VALUES FOR DIFFERENT SERIES
# =============================================================================

# Your Flussonic server details
SERVER_URL = "https://your-server.example.com"
USERNAME = "your_username"
PASSWORD = "your_password"

# Series to check - CHANGE THIS FOR DIFFERENT SERIES
# Examples:
# SERIES_PATH = "series/ramadan2024/al_hashasheen"
# SERIES_PATH = "series/2024/new_series"
# SERIES_PATH = "movies/action_movies"
SERIES_PATH = "series/ramadan2024/al_hashasheen"

# Token from your browser - GET THIS FROM BROWSER DEV TOOLS
# 1. Open Flussonic admin panel
# 2. Play any episode
# 3. Open Developer Tools (F12) → Network tab
# 4. Look for the HLS request and copy the token value
# Note: Tokens expire, get a fresh one when needed
TOKEN = "your_token_here"

# Number of episodes to check (adjust as needed)
# Set to the number of episodes in your series
MAX_EPISODES = 30

# =============================================================================
# MAIN CODE - NO NEED TO MODIFY BELOW THIS LINE
# =============================================================================

def check_episode(episode_number):
    """Check if a single episode is playable with detailed diagnostics."""
    
    # Build the episode URL
    episode_name = f"{SERIES_PATH}/al_hashasheen{episode_number}.mp4"
    hls_url = f"{SERVER_URL}/library/{episode_name}/tracks-a1/index.fmp4.m3u8?token={TOKEN}"
    
    # Headers to mimic browser request
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Referer': f"{SERVER_URL}/admin/"
    }
    
    try:
        # Try to get the HLS manifest
        response = requests.get(hls_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            # Check if it's a valid HLS manifest
            content_type = response.headers.get('content-type', '')
            if 'mpegurl' in content_type:
                manifest_content = response.text
                if '#EXTM3U' in manifest_content:
                    # Additional checks for VLC compatibility
                    if '#EXTINF' in manifest_content:
                        return True, "Works (VLC Compatible)"
                    else:
                        return False, "Manifest exists but no video segments"
                else:
                    return False, "Invalid manifest format"
            else:
                return False, f"Wrong content type: {content_type}"
        else:
            return False, f"HTTP {response.status_code}"
            
    except requests.exceptions.Timeout:
        return False, "Timeout"
    except requests.exceptions.ConnectionError:
        return False, "Connection error"
    except Exception as e:
        return False, f"Error: {str(e)}"

def diagnose_episode(episode_number):
    """Detailed diagnosis of a specific episode."""
    
    print(f"\n{'='*60}")
    print(f"DETAILED DIAGNOSIS - EPISODE {episode_number}")
    print(f"{'='*60}")
    
    episode_name = f"{SERIES_PATH}/al_hashasheen{episode_number}.mp4"
    
    # Test different URL patterns
    test_urls = [
        # Primary HLS manifest
        f"{SERVER_URL}/library/{episode_name}/tracks-a1/index.fmp4.m3u8?token={TOKEN}",
        
        # Alternative HLS patterns
        f"{SERVER_URL}/library/{episode_name}/index.m3u8?token={TOKEN}",
        f"{SERVER_URL}/library/{episode_name}/tracks-v1/index.m3u8?token={TOKEN}",
        
        # Direct video file
        f"{SERVER_URL}/library/{episode_name}?token={TOKEN}",
        
        # Alternative server paths
        f"{SERVER_URL}/video/{episode_name}/index.m3u8?token={TOKEN}",
        f"{SERVER_URL}/video/{episode_name}?token={TOKEN}",
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Referer': f"{SERVER_URL}/admin/"
    }
    
    working_urls = []
    
    for i, url in enumerate(test_urls, 1):
        print(f"\nTest {i}: {url}")
        print("-" * 80)
        
        try:
            response = requests.get(url, headers=headers, timeout=15)
            
            print(f"Status Code: {response.status_code}")
            print(f"Content Type: {response.headers.get('content-type', 'Unknown')}")
            print(f"Content Length: {len(response.content)} bytes")
            print(f"Response Time: {response.elapsed.total_seconds():.2f}s")
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                
                if 'mpegurl' in content_type:
                    # It's an HLS manifest
                    manifest = response.text
                    print(f"Manifest Preview: {manifest[:200]}...")
                    
                    # Check for segments
                    if '#EXTINF' in manifest:
                        print("✅ Contains video segments - VLC Compatible")
                        working_urls.append(url)
                    else:
                        print("❌ No video segments found")
                        
                    # Check for errors in manifest
                    if 'ERROR' in manifest.upper():
                        print("❌ Contains ERROR in manifest")
                    
                elif 'video' in content_type:
                    # It's a direct video file
                    print("✅ Direct video file accessible")
                    working_urls.append(url)
                    
                else:
                    print(f"⚠️  Unexpected content type: {content_type}")
                    print(f"Content preview: {response.text[:200]}...")
            else:
                print(f"❌ HTTP Error: {response.status_code} - {response.reason}")
                
        except requests.exceptions.Timeout:
            print("❌ Request timeout (15s)")
        except requests.exceptions.ConnectionError:
            print("❌ Connection error")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    # VLC compatibility report
    print(f"\n{'='*60}")
    print("VLC COMPATIBILITY REPORT")
    print(f"{'='*60}")
    
    if working_urls:
        print("✅ Working URLs for VLC:")
        for i, url in enumerate(working_urls, 1):
            print(f"{i}. {url}")
        
        print(f"\nTo test in VLC:")
        print(f"1. Open VLC")
        print(f"2. Media → Open Network Stream")
        print(f"3. Paste the first URL above")
        print(f"4. Click Play")
    else:
        print("❌ No working URLs found for VLC")
        print("This episode has a server-side issue and needs to be re-uploaded")
    
    return len(working_urls) > 0

def diagnose_episode_silent(episode_number):
    """Silent detailed diagnosis - returns working URLs without printing details."""
    
    episode_name = f"{SERIES_PATH}/al_hashasheen{episode_number}.mp4"
    
    # Test different URL patterns
    test_urls = [
        # Primary HLS manifest
        f"{SERVER_URL}/library/{episode_name}/tracks-a1/index.fmp4.m3u8?token={TOKEN}",
        
        # Alternative HLS patterns
        f"{SERVER_URL}/library/{episode_name}/index.m3u8?token={TOKEN}",
        f"{SERVER_URL}/library/{episode_name}/tracks-v1/index.m3u8?token={TOKEN}",
        
        # Direct video file
        f"{SERVER_URL}/library/{episode_name}?token={TOKEN}",
        
        # Alternative server paths
        f"{SERVER_URL}/video/{episode_name}/index.m3u8?token={TOKEN}",
        f"{SERVER_URL}/video/{episode_name}?token={TOKEN}",
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Referer': f"{SERVER_URL}/admin/"
    }
    
    working_urls = []
    
    for url in test_urls:
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                
                if 'mpegurl' in content_type:
                    # It's an HLS manifest
                    manifest = response.text
                    
                    # Check for segments
                    if '#EXTINF' in manifest:
                        working_urls.append(url)
                    
                elif 'video' in content_type:
                    # It's a direct video file
                    working_urls.append(url)
                    
        except Exception:
            # Silent fail - just continue to next URL
            continue
    
    return working_urls

def compare_episodes(episode1, episode2):
    """Compare two episodes to find differences."""
    
    print(f"\n{'='*60}")
    print(f"COMPARISON: EPISODE {episode1} vs EPISODE {episode2}")
    print(f"{'='*60}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Referer': f"{SERVER_URL}/admin/"
    }
    
    # Test both episodes
    episodes = [episode1, episode2]
    results = []
    
    for ep in episodes:
        episode_name = f"{SERIES_PATH}/al_hashasheen{ep}.mp4"
        url = f"{SERVER_URL}/library/{episode_name}/tracks-a1/index.fmp4.m3u8?token={TOKEN}"
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            results.append({
                'episode': ep,
                'status': response.status_code,
                'content_type': response.headers.get('content-type', 'Unknown'),
                'size': len(response.content),
                'content': response.text if response.status_code == 200 else None
            })
        except Exception as e:
            results.append({
                'episode': ep,
                'status': 'Error',
                'content_type': 'Unknown',
                'size': 0,
                'content': None,
                'error': str(e)
            })
    
    # Display comparison
    for result in results:
        print(f"\nEpisode {result['episode']}:")
        print(f"  Status: {result['status']}")
        print(f"  Content-Type: {result['content_type']}")
        print(f"  Size: {result['size']} bytes")
        if result.get('error'):
            print(f"  Error: {result['error']}")
    
    # Compare manifests if both are HLS
    if (len(results) == 2 and 
        results[0]['status'] == 200 and results[1]['status'] == 200 and
        'mpegurl' in results[0]['content_type'] and 'mpegurl' in results[1]['content_type']):
        
        print(f"\nManifest Comparison:")
        print(f"Episode {episode1} manifest length: {len(results[0]['content'])} chars")
        print(f"Episode {episode2} manifest length: {len(results[1]['content'])} chars")
        
        if len(results[0]['content']) != len(results[1]['content']):
            print("❌ Different manifest lengths - possible corruption")
        
        # Check for specific differences
        if '#EXTINF' in results[0]['content'] and '#EXTINF' not in results[1]['content']:
            print(f"❌ Episode {episode2} manifest missing video segments")
        elif '#EXTINF' in results[1]['content']:
            print(f"✅ Episode {episode2} manifest has video segments")

def main():
    """Main function with enhanced checking options."""
    
    print("=" * 60)
    print("FLUSSONIC VOD SERIES CHECKER - ENHANCED")
    print("=" * 60)
    print(f"Server: {SERVER_URL}")
    print(f"Series: {SERIES_PATH}")
    print(f"Token: {TOKEN[:20]}...")
    print("=" * 60)
    
    # Check if user wants detailed diagnosis
    print("\nChoose checking mode:")
    print("1. Comprehensive check all episodes (default) - Tests every episode with multiple URL patterns")
    print("2. Detailed diagnosis of specific episode")
    print("3. Compare two episodes")
    
    try:
        choice = input("\nEnter choice (1-3) or press Enter for comprehensive check: ").strip()
    except KeyboardInterrupt:
        print("\nExiting...")
        return
    
    if choice == "2":
        # Detailed diagnosis
        try:
            episode = int(input("Enter episode number to diagnose: "))
            if 1 <= episode <= MAX_EPISODES:
                diagnose_episode(episode)
            else:
                print(f"Episode number must be between 1 and {MAX_EPISODES}")
        except ValueError:
            print("Invalid episode number")
        return
    
    elif choice == "3":
        # Compare episodes
        try:
            ep1 = int(input("Enter first episode number: "))
            ep2 = int(input("Enter second episode number: "))
            if 1 <= ep1 <= MAX_EPISODES and 1 <= ep2 <= MAX_EPISODES:
                compare_episodes(ep1, ep2)
            else:
                print(f"Episode numbers must be between 1 and {MAX_EPISODES}")
        except ValueError:
            print("Invalid episode numbers")
        return
    
    # Default: Comprehensive check all episodes with detailed diagnosis
    print(f"\nComprehensive checking episodes 1-{MAX_EPISODES}")
    print("This will test each episode with multiple URL patterns and VLC compatibility")
    print("=" * 60)
    
    working_count = 0
    failed_count = 0
    failed_episodes = []
    episode_details = []
    
    # Check each episode with detailed diagnosis
    for episode_num in range(1, MAX_EPISODES + 1):
        print(f"\n{'='*60}")
        print(f"CHECKING EPISODE {episode_num}")
        print(f"{'='*60}")
        
        # Quick check first
        is_working, error_msg = check_episode(episode_num)
        
        if is_working:
            print(f"✅ Episode {episode_num} - Works (VLC Compatible)")
            working_count += 1
            episode_details.append({
                'episode': episode_num,
                'status': 'Working',
                'vlc_compatible': True,
                'working_urls': 1,
                'error': None
            })
        else:
            print(f"❌ Episode {episode_num} - Failed ({error_msg})")
            print(f"Running detailed diagnosis...")
            
            # Run detailed diagnosis for failed episodes
            detailed_working = diagnose_episode_silent(episode_num)
            
            if detailed_working:
                print(f"✅ Episode {episode_num} - Found working alternative URLs")
                working_count += 1
                episode_details.append({
                    'episode': episode_num,
                    'status': 'Working (Alternative)',
                    'vlc_compatible': True,
                    'working_urls': len(detailed_working),
                    'error': None
                })
            else:
                print(f"❌ Episode {episode_num} - No working URLs found")
                failed_count += 1
                failed_episodes.append(episode_num)
                episode_details.append({
                    'episode': episode_num,
                    'status': 'Failed',
                    'vlc_compatible': False,
                    'working_urls': 0,
                    'error': error_msg
                })
        
        # Small delay to avoid overwhelming the server
        time.sleep(1)
    
    # Print comprehensive summary
    print("\n" + "=" * 60)
    print("COMPREHENSIVE SUMMARY")
    print("=" * 60)
    print(f"Total episodes checked: {MAX_EPISODES}")
    print(f"Working episodes: {working_count}")
    print(f"Failed episodes: {failed_count}")
    print(f"Success rate: {(working_count/MAX_EPISODES)*100:.1f}%")
    
    # Show detailed breakdown
    working_normal = sum(1 for ep in episode_details if ep['status'] == 'Working')
    working_alternative = sum(1 for ep in episode_details if ep['status'] == 'Working (Alternative)')
    
    print(f"\nBreakdown:")
    print(f"  - Working (Primary URL): {working_normal}")
    print(f"  - Working (Alternative URLs): {working_alternative}")
    print(f"  - Failed: {failed_count}")
    
    if failed_episodes:
        print(f"\n❌ Failed episodes: {', '.join(map(str, failed_episodes))}")
        print(f"These episodes need to be re-uploaded or fixed on the server")
    
    # Show episodes with alternative URLs
    alternative_episodes = [ep['episode'] for ep in episode_details if ep['status'] == 'Working (Alternative)']
    if alternative_episodes:
        print(f"\n⚠️  Episodes with alternative URLs: {', '.join(map(str, alternative_episodes))}")
        print(f"These work but may have issues with the primary URL")
    
    print("=" * 60)
    
    # Save comprehensive results to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"vod_check_{SERIES_PATH.replace('/', '_')}_{timestamp}.txt"
    
    with open(filename, 'w') as f:
        f.write(f"Flussonic VOD Comprehensive Check Report\n")
        f.write(f"Generated: {datetime.now()}\n")
        f.write(f"Server: {SERVER_URL}\n")
        f.write(f"Series: {SERIES_PATH}\n")
        f.write(f"Token: {TOKEN}\n")
        f.write(f"Total episodes: {MAX_EPISODES}\n")
        f.write(f"Working episodes: {working_count}\n")
        f.write(f"Failed episodes: {failed_count}\n")
        f.write(f"Success rate: {(working_count/MAX_EPISODES)*100:.1f}%\n\n")
        
        f.write(f"Breakdown:\n")
        f.write(f"  - Working (Primary URL): {working_normal}\n")
        f.write(f"  - Working (Alternative URLs): {working_alternative}\n")
        f.write(f"  - Failed: {failed_count}\n\n")
        
        if failed_episodes:
            f.write(f"Failed episodes: {', '.join(map(str, failed_episodes))}\n")
            f.write(f"These episodes need to be re-uploaded or fixed on the server\n\n")
        
        if alternative_episodes:
            f.write(f"Episodes with alternative URLs: {', '.join(map(str, alternative_episodes))}\n")
            f.write(f"These work but may have issues with the primary URL\n\n")
        
        f.write(f"Detailed Episode Status:\n")
        f.write(f"{'Episode':<8} {'Status':<20} {'VLC Compatible':<15} {'Working URLs':<15}\n")
        f.write(f"{'-'*60}\n")
        
        for ep in episode_details:
            vlc_status = "Yes" if ep['vlc_compatible'] else "No"
            f.write(f"{ep['episode']:<8} {ep['status']:<20} {vlc_status:<15} {ep['working_urls']:<15}\n")
    
    print(f"Comprehensive report saved to: {filename}")

if __name__ == "__main__":
    main()
