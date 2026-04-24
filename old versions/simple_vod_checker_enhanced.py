#!/usr/bin/env python3
"""
Simple Flussonic VOD Checker - Enhanced with Quick Improvements
Based on your original script with added features:
- Progress bar
- Better error handling
- JSON configuration
- Improved reporting
"""

import requests
import time
import json
import os
from datetime import datetime
from tqdm import tqdm

# =============================================================================
# QUICK CONFIGURATION SYSTEM
# =============================================================================

def load_or_create_config():
    """Load configuration or create default"""
    config_file = "simple_config.json"
    
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            return json.load(f)
    
    # Create default config
    default_config = {
        "server_url": "https://your-server.example.com",
        "username": "your_username",
        "password": "your_password",
        "series_path": "series/ramadan2024/al_atawla/al_atawla1",
        "token": "your_token_here",
        "max_episodes": 30,
        "episode_pattern": "al_atawla{}.mp4",
        "timeout": 10,
        "retry_count": 3
    }
    
    with open(config_file, 'w') as f:
        json.dump(default_config, f, indent=2)
    
    print(f"✅ Created default configuration: {config_file}")
    print("📝 Please edit the configuration file and run again.")
    return default_config

# Load configuration
CONFIG = load_or_create_config()

# =============================================================================
# ENHANCED CHECKING FUNCTIONS
# =============================================================================

def check_episode_with_retry(episode_number):
    """Check episode with retry logic and better error handling."""
    
    episode_name = f"{CONFIG['series_path']}/{CONFIG['episode_pattern'].format(episode_number)}"
    hls_url = f"{CONFIG['server_url']}/library/{episode_name}/tracks-a1/index.fmp4.m3u8?token={CONFIG['token']}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Referer': f"{CONFIG['server_url']}/admin/"
    }
    
    last_error = ""
    
    for attempt in range(CONFIG['retry_count']):
        try:
            start_time = time.time()
            response = requests.get(hls_url, headers=headers, timeout=CONFIG['timeout'])
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                if 'mpegurl' in content_type:
                    manifest_content = response.text
                    if '#EXTM3U' in manifest_content and '#EXTINF' in manifest_content:
                        return {
                            'success': True,
                            'message': "✅ Works (VLC Compatible)",
                            'response_time': response_time,
                            'attempt': attempt + 1
                        }
                    else:
                        last_error = "❌ Invalid manifest format"
                else:
                    last_error = f"❌ Wrong content type: {content_type}"
            else:
                last_error = f"❌ HTTP {response.status_code}"
                
        except requests.exceptions.Timeout:
            last_error = "❌ Timeout"
        except requests.exceptions.ConnectionError:
            last_error = "❌ Connection error"
        except Exception as e:
            last_error = f"❌ Error: {str(e)}"
        
        # Brief delay between retries
        if attempt < CONFIG['retry_count'] - 1:
            time.sleep(0.5)
    
    return {
        'success': False,
        'message': last_error,
        'response_time': 0,
        'attempt': CONFIG['retry_count']
    }

def generate_enhanced_report(results, start_time, end_time):
    """Generate enhanced report with statistics."""
    
    duration = end_time - start_time
    working_count = sum(1 for r in results if r['success'])
    failed_count = len(results) - working_count
    success_rate = (working_count / len(results)) * 100 if results else 0
    
    # Calculate response time statistics
    response_times = [r['response_time'] for r in results if r['response_time'] > 0]
    avg_response_time = sum(response_times) / len(response_times) if response_times else 0
    min_response_time = min(response_times) if response_times else 0
    max_response_time = max(response_times) if response_times else 0
    
    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"enhanced_vod_check_{timestamp}.txt"
    
    with open(filename, 'w') as f:
        f.write(f"Enhanced Flussonic VOD Check Report\n")
        f.write(f"{'='*50}\n")
        f.write(f"Generated: {datetime.now()}\n")
        f.write(f"Server: {CONFIG['server_url']}\n")
        f.write(f"Series: {CONFIG['series_path']}\n")
        f.write(f"Token: {CONFIG['token'][:20]}...\n")
        f.write(f"Check Duration: {duration:.2f} seconds\n")
        f.write(f"{'='*50}\n\n")
        
        f.write(f"📊 SUMMARY STATISTICS\n")
        f.write(f"{'='*50}\n")
        f.write(f"Total episodes checked: {len(results)}\n")
        f.write(f"Working episodes: {working_count}\n")
        f.write(f"Failed episodes: {failed_count}\n")
        f.write(f"Success rate: {success_rate:.1f}%\n\n")
        
        f.write(f"⚡ PERFORMANCE STATISTICS\n")
        f.write(f"{'='*50}\n")
        f.write(f"Average response time: {avg_response_time:.2f}s\n")
        f.write(f"Fastest response: {min_response_time:.2f}s\n")
        f.write(f"Slowest response: {max_response_time:.2f}s\n")
        f.write(f"Total check time: {duration:.2f}s\n")
        f.write(f"Average time per episode: {duration/len(results):.2f}s\n\n")
        
        f.write(f"📋 DETAILED RESULTS\n")
        f.write(f"{'='*50}\n")
        f.write(f"{'Episode':<8} {'Status':<25} {'Response Time':<15} {'Attempts':<10}\n")
        f.write(f"{'-'*60}\n")
        
        for i, result in enumerate(results, 1):
            response_time = f"{result['response_time']:.2f}s" if result['response_time'] > 0 else "N/A"
            f.write(f"{i:<8} {result['message']:<25} {response_time:<15} {result['attempt']:<10}\n")
        
        if failed_count > 0:
            failed_episodes = [i+1 for i, r in enumerate(results) if not r['success']]
            f.write(f"\n❌ FAILED EPISODES\n")
            f.write(f"{'='*50}\n")
            f.write(f"Episodes: {', '.join(map(str, failed_episodes))}\n")
            f.write(f"These episodes need to be checked manually or re-uploaded.\n")
    
    return filename

def main():
    """Enhanced main function with progress bar and better UX."""
    
    print("🎬 Enhanced Flussonic VOD Checker")
    print("=" * 50)
    print(f"Server: {CONFIG['server_url']}")
    print(f"Series: {CONFIG['series_path']}")
    print(f"Episodes: 1-{CONFIG['max_episodes']}")
    print(f"Token: {CONFIG['token'][:20]}...")
    print("=" * 50)
    
    # Confirm before starting
    try:
        input("Press Enter to start checking, or Ctrl+C to cancel...")
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user.")
        return
    
    print(f"\n🚀 Starting enhanced check...")
    
    results = []
    start_time = time.time()
    
    # Use tqdm for progress bar
    with tqdm(total=CONFIG['max_episodes'], desc="Checking episodes", 
              bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]") as pbar:
        
        for episode_num in range(1, CONFIG['max_episodes'] + 1):
            pbar.set_description(f"Checking episode {episode_num}")
            
            result = check_episode_with_retry(episode_num)
            results.append(result)
            
            # Update progress bar with status
            status_emoji = "✅" if result['success'] else "❌"
            response_time = f"{result['response_time']:.2f}s" if result['response_time'] > 0 else "N/A"
            
            pbar.set_postfix({
                'Status': status_emoji,
                'Time': response_time,
                'Attempts': result['attempt']
            })
            pbar.update(1)
            
            # Small delay to be nice to the server
            time.sleep(0.5)
    
    end_time = time.time()
    
    # Generate report
    report_file = generate_enhanced_report(results, start_time, end_time)
    
    # Print summary
    working_count = sum(1 for r in results if r['success'])
    failed_count = len(results) - working_count
    success_rate = (working_count / len(results)) * 100 if results else 0
    duration = end_time - start_time
    
    print(f"\n{'='*50}")
    print(f"✅ CHECK COMPLETE!")
    print(f"{'='*50}")
    print(f"⏱️  Total time: {duration:.2f} seconds")
    print(f"📊 Episodes checked: {len(results)}")
    print(f"✅ Working: {working_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"📈 Success rate: {success_rate:.1f}%")
    print(f"📄 Report saved: {report_file}")
    
    if failed_count > 0:
        failed_episodes = [i+1 for i, r in enumerate(results) if not r['success']]
        print(f"❌ Failed episodes: {', '.join(map(str, failed_episodes))}")
    
    print(f"\n🎉 Done! Check the report file for detailed results.")

if __name__ == "__main__":
    main()

