# VOD Stream Checker & Dashboard

![Python](https://img.shields.io/badge/Python-3.7%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063)
![License](https://img.shields.io/badge/License-MIT-green)

A toolkit for monitoring and validating HLS/VOD streams on Flussonic media servers. It checks whether episodes in TV series are playable, generates professional HTML reports, and provides an interactive Streamlit dashboard for analytics.

## Key Features

- **Parallel VOD stream checking** via `ThreadPoolExecutor` for high throughput
- **Circuit breaker pattern** for resilience — tracks consecutive failures and backs off automatically
- **Token management** with auto-refresh and multiple fallback strategies
- **Professional HTML report generation** with responsive CSS layouts
- **Interactive Streamlit dashboard** with real-time monitoring
- **Analytics** — success rate trends, response time distribution, series health scores
- **CSV/PDF/Excel export** for sharing results
- **Folder discovery mode** — auto-finds series from a root path

## Architecture

```
hls-checking/
├── custom_paths_vod_checker/     # CLI checking tools
│   ├── custom_paths_checker.py   # Main VOD checker with circuit breaker
│   ├── folder_discovery_checker.py
│   ├── token_manager.py          # Auto-refresh token management
│   └── requirements.txt
├── vod_dashboard/                # Streamlit dashboard
│   ├── main.py                   # App entry point
│   ├── core/models/              # Pydantic data models
│   │   ├── episode.py            # EpisodeResult
│   │   ├── series.py             # SeriesMetrics
│   │   ├── dashboard.py          # DashboardState, JobStatus
│   │   └── config.py             # CheckConfig
│   ├── infrastructure/           # Data storage & VOD integration
│   │   ├── vod_checker.py        # VOD checker client
│   │   ├── token_manager.py      # Dashboard token handler
│   │   └── data_storage.py       # SQLite + JSON persistence
│   ├── presentation/             # UI pages & components
│   │   └── pages/                # Dashboard, Series Mgmt, Reports, Analytics, Status
│   └── shared/                   # Constants & color themes
├── .env.example
└── .gitignore
```

The `vod_dashboard/` package follows **clean architecture**:

| Layer | Responsibility |
|---|---|
| `core/models/` | Pydantic data models — validation and serialization |
| `infrastructure/` | External integrations — VOD checker, token manager, SQLite/JSON storage |
| `presentation/` | Streamlit UI — pages and reusable components |
| `shared/` | Cross-cutting constants and helpers |

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.7+ | Core language |
| Streamlit | Interactive dashboard |
| Plotly & Plotly Express | Charts and visualization |
| Pydantic | Data validation and settings |
| SQLite | Metrics storage |
| Pandas | Data manipulation |

## Getting Started

### Prerequisites

- Python 3.7+
- A Flussonic media server with admin access

### Setup

```bash
# Clone the repository
git clone https://github.com/your-username/hls-checking.git
cd hls-checking

# Install CLI dependencies
pip install -r custom_paths_vod_checker/requirements.txt

# Install dashboard dependencies
pip install -r vod_dashboard/requirements.txt
```

### Configuration

Copy `.env.example` to `.env` and fill in your server details:

```env
FLUSSONIC_SERVER=https://your-server.example.com
FLUSSONIC_USERNAME=your_username
FLUSSONIC_PASSWORD=your_password
```

## Usage

### CLI — Check a Series

```bash
python custom_paths_vod_checker/custom_paths_checker.py \
  --series "series/ramadan2024/al_hashasheen"
```

### CLI — Folder Discovery Mode

```bash
python custom_paths_vod_checker/folder_discovery_checker.py \
  --root-path "series/ramadan2024"
```

### Dashboard — Launch Streamlit

```bash
cd vod_dashboard
streamlit run main.py
```

The dashboard provides pages for:

- **Dashboard** — real-time overview of series health
- **Series Management** — add, remove, and organize series
- **Reports** — generate and download HTML reports
- **Analytics** — success rate trends, response time distributions
- **System Status** — infrastructure health monitoring

## License

This project is licensed under the MIT License.
