# Flussonic VOD Series Checker - Setup Guide

This guide will help you set up and use the Flussonic VOD Series Checker script to automate checking your VOD series/episodes.

## Prerequisites

- Python 3.7 or higher
- Internet connection to access your Flussonic server
- Admin credentials for your Flussonic server

## Installation

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install requests
```

### Step 2: Make the Script Executable (Optional)

On Linux/macOS:

```bash
chmod +x flussonic_vod_checker.py
```

## Usage

### Basic Usage

Check a specific series:

```bash
python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen"
```

### Advanced Usage

Check with custom server and credentials:

```bash
python flussonic_vod_checker.py \
  --series "series/ramadan2024/al_hashasheen" \
  --server "https://your-server.example.com" \
  --username "your_username" \
  --password "your_password"
```

Generate a CSV report:

```bash
python flussonic_vod_checker.py \
  --series "series/ramadan2024/al_hashasheen" \
  --output "vod_report.csv"
```

Enable verbose logging:

```bash
python flussonic_vod_checker.py \
  --series "series/ramadan2024/al_hashasheen" \
  --verbose
```

## Command Line Arguments

- `--series` (required): Series path (e.g., "series/ramadan2024/al_hashasheen")
- `--server`: Flussonic server URL (default: https://your-server.example.com)
- `--username`: Admin username (default: your_username)
- `--password`: Admin password (default: your_password)
- `--output`: Output CSV file path (optional)
- `--verbose`: Enable verbose logging

## How It Works

### 1. Authentication

The script uses HTTP Basic Authentication to connect to your Flussonic server using the provided admin credentials.

### 2. VOD File Discovery

The script attempts to discover VOD files using multiple methods:

- First, it tries to use Flussonic's REST API endpoints
- If API access is not available, it uses pattern-based discovery based on the URL structure you provided

### 3. Stream Playability Check

For each discovered episode, the script:

- Constructs the HLS manifest URL
- Attempts to fetch the manifest
- Validates the manifest content
- Reports whether the stream is playable

### 4. Reporting

The script provides:

- Real-time console output showing each episode's status
- A summary report with statistics
- Optional CSV export for detailed analysis

## Example Output

```
series/ramadan2024/al_hashasheen/al_hashasheen1.mp4 ✅ Works
series/ramadan2024/al_hashasheen/al_hashasheen2.mp4 ✅ Works
series/ramadan2024/al_hashasheen/al_hashasheen3.mp4 ❌ Failed
  Error: HTTP 404: Not Found

==================================================
SUMMARY
==================================================
Total episodes: 3
Working episodes: 2
Failed episodes: 1
Success rate: 66.7%
```

## CSV Report Format

The CSV report includes the following columns:

- `episode_number`: Sequential episode number
- `episode`: Episode name/path
- `status`: Visual status (✅ Works / ❌ Failed)
- `is_playable`: Boolean playability status
- `error_message`: Error details if failed
- `url`: Direct URL to the episode
- `hls_url`: HLS manifest URL
- `checked_at`: Timestamp of the check

## Troubleshooting

### Authentication Issues

- Verify your username and password are correct
- Ensure your admin account has API access permissions
- Check if your Flussonic server allows API access from your IP

### No Episodes Found

- Verify the series path is correct
- Check if the series exists on your server
- Try using the `--verbose` flag to see detailed logging

### Connection Errors

- Verify the server URL is correct and accessible
- Check your internet connection
- Ensure the Flussonic server is running

### Permission Errors

- Make sure you have write permissions for the output directory
- On Linux/macOS, you might need to use `sudo` for certain directories

## Automation

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., daily at 2 AM)
4. Set action to start program: `python`
5. Add arguments: `C:\path\to\flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen" --output "daily_report.csv"`

### Linux/macOS Cron

Add to crontab (`crontab -e`):

```bash
# Run daily at 2 AM
0 2 * * * /usr/bin/python3 /path/to/flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen" --output "/path/to/daily_report.csv"
```

## Customization

### Adding More Series

You can run the script multiple times for different series:

```bash
python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen" --output "al_hashasheen_report.csv"
python flussonic_vod_checker.py --series "series/ramadan2024/other_series" --output "other_series_report.csv"
```

### Batch Processing

Create a batch script to check multiple series:

```bash
#!/bin/bash
series_list=("series/ramadan2024/al_hashasheen" "series/ramadan2024/other_series" "series/ramadan2024/third_series")

for series in "${series_list[@]}"; do
    echo "Checking series: $series"
    python flussonic_vod_checker.py --series "$series" --output "${series//\//_}_report.csv"
done
```

## Security Notes

- Never commit your credentials to version control
- Consider using environment variables for sensitive information:
  ```bash
  export FLUSSONIC_USERNAME="your_username"
  export FLUSSONIC_PASSWORD="your_password"
  python flussonic_vod_checker.py --series "series/ramadan2024/al_hashasheen"
  ```
- Use HTTPS URLs for your Flussonic server when possible

## Support

If you encounter issues:

1. Run with `--verbose` flag to see detailed logs
2. Check your Flussonic server logs
3. Verify your network connectivity
4. Ensure your admin credentials are correct

The script is designed to be robust and handle common error conditions gracefully.

