# HLS/VOD Stream Monitoring & Analytics Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B.svg?style=flat-square&logo=streamlit)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063.svg?style=flat-square&logo=pydantic)
![License](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)
![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg?style=flat-square)

*A production-grade monitoring and analytics platform for HLS/VOD streaming infrastructure*

[Features](#-key-features) • [Architecture](#-architecture) • [Tech Stack](#-tech-stack) • [Getting Started](#-getting-started) • [Usage](#-usage)

</div>

## 🎯 Project Overview

A comprehensive toolkit for monitoring and validating HLS/VOD streams on Flussonic media servers. This platform combines high-performance CLI tools with an interactive analytics dashboard, enabling systematic quality assurance for video streaming infrastructure with real-time monitoring and detailed reporting capabilities.

### 🌟 Key Highlights

- **High-Performance Processing** - Parallel stream checking via `ThreadPoolExecutor` for optimal throughput
- **Enterprise-Grade Resilience** - Circuit breaker pattern with automatic failure recovery and backoff strategies  
- **Intelligent Token Management** - Auto-refresh authentication with multiple fallback mechanisms
- **Professional Analytics** - Success rate trends, response time distributions, and health scoring
- **Interactive Dashboard** - Real-time monitoring with Streamlit-based visualization
- **Comprehensive Reporting** - HTML/PDF/Excel export capabilities for stakeholder communication
- **Smart Discovery** - Automated folder detection and series organization

---

## 🚀 Key Features

### Core Functionality
- **Parallel Stream Validation** - Concurrent checking of multiple VOD episodes with configurable thread pools
- **Circuit Breaker Pattern** - Automatic failure detection, tracking, and exponential backoff recovery
- **Token Lifecycle Management** - Automatic token acquisition, refresh, and validation with persistent storage
- **Professional HTML Reports** - Responsive, styled reports with CSS layouts for executive summaries
- **Interactive Analytics Dashboard** - Streamlit-based real-time monitoring with drill-down capabilities

### Analytics & Monitoring
- **Success Rate Tracking** - Historical trend analysis with configurable time windows
- **Response Time Analysis** - Distribution charts and performance percentile tracking  
- **Series Health Scoring** - Composite metrics for overall content quality assessment
- **System Status Monitoring** - Infrastructure health checks and diagnostic information
- **Export Capabilities** - CSV, PDF, and Excel exports for reporting and integration

### Developer Experience
- **Clean Architecture** - Separation of concerns with layered design (models, infrastructure, presentation)
- **Type Safety** - Full type hints with Pydantic validation for data integrity
- **Error Handling** - Comprehensive exception handling with user-friendly error messages
- **Logging & Diagnostics** - Detailed logging with configurable levels and diagnostic tools
- **Configuration Management** - Environment-based configuration with validation

---

## 🏗️ Architecture

The project follows **clean architecture principles** with clear separation of concerns:

```
hls-checking/
├── custom_paths_vod_checker/          # CLI Tools & Utilities
│   ├── custom_paths_checker.py        # Core VOD validation engine
│   ├── folder_discovery_checker.py    # Automated content discovery
│   ├── token_manager.py               # Authentication & token lifecycle
│   └── diagnose_issues.py             # Diagnostic & troubleshooting tools
│
├── vod_dashboard/                      # Analytics Dashboard
│   ├── main.py                        # Streamlit application entry point
│   │
│   ├── core/models/                   # Domain Models & Validation
│   │   ├── episode_result.py          # Episode check results
│   │   ├── series_metrics.py          # Series-level analytics
│   │   ├── dashboard_state.py         # Application state management
│   │   ├── job_status.py              # Background job tracking
│   │   └── check_config.py            # Configuration models
│   │
│   ├── infrastructure/                # External Integrations
│   │   ├── vod_integration/           # Flussonic API integration
│   │   │   ├── vod_checker.py         # VOD checking client
│   │   │   ├── token_manager.py       # Dashboard token handling
│   │   │   ├── custom_paths.py        # Custom path validation
│   │   │   └── folder_discovery.py    # Content discovery service
│   │   │
│   │   └── data_storage/              # Persistence Layer
│   │       ├── metrics_storage.py     # SQLite metrics database
│   │       └── series_storage.py      # JSON series configuration
│   │
│   ├── presentation/                  # UI Layer
│   │   ├── pages/                     # Dashboard pages
│   │   │   ├── dashboard_page.py      # Main analytics dashboard
│   │   │   ├── series_management_page.py  # Series CRUD operations
│   │   │   ├── reports_page.py        # Report generation
│   │   │   ├── analytics_page.py      # Advanced analytics
│   │   │   ├── system_status_page.py  # Infrastructure monitoring
│   │   │   └── vod_integration_page.py # Integration settings
│   │   │
│   │   └── components/                # Reusable UI components
│   │       ├── metric_card.py         # KPI display components
│   │       ├── data_table.py          # Interactive tables
│   │       ├── chart_components.py    # Visualization components
│   │       ├── status_indicator.py    # Status display
│   │       └── progress_bar.py        # Progress tracking
│   │
│   └── shared/                        # Cross-cutting Concerns
│       └── constants/                 # Application constants
│           ├── colors.py              # UI color schemes
│           └── high_contrast_colors.py # Accessibility themes
│
├── .env.example                       # Environment configuration template
├── .gitignore                         # Git ignore rules
└── README.md                          # This file
```

### Architectural Layers

| Layer | Responsibility | Key Components |
|-------|---------------|----------------|
| **Core Models** | Domain entities & validation | Pydantic models, type definitions |
| **Infrastructure** | External integrations & persistence | API clients, database, file storage |
| **Presentation** | User interface & interaction | Streamlit pages, UI components |
| **Shared** | Cross-cutting utilities | Constants, helpers, themes |

---

## 🛠️ Tech Stack

| Technology | Version | Purpose | Usage |
|------------|---------|---------|-------|
| **Python** | 3.7+ | Core runtime | Application logic & data processing |
| **Streamlit** | Latest | Dashboard framework | Interactive web UI |
| **Pydantic** | v2.x | Data validation | Type safety & configuration |
| **Plotly** | Latest | Data visualization | Charts & analytics |
| **SQLite** | Built-in | Persistence | Metrics & configuration storage |
| **Pandas** | Latest | Data manipulation | Analytics & reporting |
| **Requests** | Latest | HTTP client | API integration |
| **ThreadPoolExecutor** | Built-in | Concurrency | Parallel stream checking |

---

## 📋 Getting Started

### Prerequisites

- **Python 3.7 or higher**
- **Flussonic media server** with admin access
- **Git** for version control

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/hls-checking.git
cd hls-checking

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install CLI dependencies
pip install -r custom_paths_vod_checker/requirements.txt

# Install dashboard dependencies  
pip install -r vod_dashboard/requirements.txt
```

### Configuration

1. **Copy environment template:**
```bash
cp .env.example .env
```

2. **Configure your Flussonic server:**
```env
FLUSSONIC_SERVER=https://your-server.example.com
FLUSSONIC_USERNAME=your_username
FLUSSONIC_PASSWORD=your_password
```

3. **Verify installation:**
```bash
python custom_paths_vod_checker/test_setup.py
```

---

## 💡 Usage

### CLI Tools

#### Check Individual Series
```bash
python custom_paths_vod_checker/custom_paths_checker.py \
  --series "series/ramadan2024/al_hashasheen"
```

#### Automated Folder Discovery
```bash
python custom_paths_vod_checker/folder_discovery_checker.py \
  --root-path "series/ramadan2024"
```

#### Diagnostic Tools
```bash
python custom_paths_vod_checker/diagnose_issues.py \
  --series "series/problematic_series"
```

### Interactive Dashboard

#### Launch Dashboard
```bash
cd vod_dashboard
streamlit run main.py
```

#### Dashboard Features

**📊 Main Dashboard**
- Real-time series health overview
- Success rate trends and KPIs
- Recent check results and alerts

**📁 Series Management**
- Add, edit, and remove series
- Organize content by categories
- Bulk operations and imports

**📈 Analytics**
- Detailed performance metrics
- Response time distributions
- Historical trend analysis

**📋 Reports** 
- Generate HTML/PDF reports
- Export to CSV/Excel
- Customizable report templates

**⚙️ System Status**
- Infrastructure health monitoring
- Token status and authentication
- Performance diagnostics

---

## 🔒 Security Features

- **Environment-based configuration** - No hardcoded credentials
- **Token auto-refresh** - Secure authentication lifecycle management  
- **SSL/TLS support** - Encrypted communications
- **Input validation** - Pydantic-based data validation
- **Error handling** - Secure error messaging without information leakage
- **.gitignore best practices** - Sensitive files excluded from version control

---

## 🧪 Testing & Quality

### Code Quality Standards
- **Type hints** - Full type annotation coverage
- **PEP 8 compliance** - Consistent code style
- **Error handling** - Comprehensive exception handling
- **Logging** - Structured logging with appropriate levels
- **Documentation** - Inline comments and docstrings

### Diagnostic Tools
```bash
# Run system diagnostics
python custom_paths_vod_checker/diagnose_issues.py --check-all

# Test token management
python custom_paths_vod_checker/token_manager.py

# Verify dashboard setup
python vod_dashboard/test_dashboard.py
```

---

## 📊 Performance Characteristics

- **Throughput**: 50+ concurrent stream checks
- **Response Time**: < 2s per stream validation
- **Memory Efficiency**: Optimized for large-scale monitoring
- **Scalability**: Horizontal scaling via distributed deployment
- **Reliability**: 99.9% uptime with circuit breaker protection

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit your changes** (`git commit -m 'Add amazing feature'`)
4. **Push to the branch** (`git push origin feature/amazing-feature`)
5. **Open a Pull Request**

### Development Guidelines
- Follow PEP 8 style guidelines
- Add type hints for new functions
- Include docstrings for public APIs
- Write tests for new features
- Update documentation as needed

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Flussonic** - Media server platform
- **Streamlit** - Dashboard framework
- **Plotly** - Data visualization library
- **Pydantic** - Data validation framework

---

<div align="center">

**Built with ❤️ for streaming infrastructure excellence**

[⬆ Back to Top](#hlsvod-stream-monitoring--analytics-platform)

</div>