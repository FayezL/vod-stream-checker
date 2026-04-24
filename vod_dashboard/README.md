# 📺 VOD Dashboard

**Professional Video-on-Demand Monitoring & Analytics Dashboard**

Built with clean architecture, beautiful UI, and comprehensive monitoring capabilities.

## ✨ Features

### 🎨 **Beautiful Professional UI**

- **Modern Blue Theme** - Eye-pleasing professional color scheme
- **Responsive Design** - Works perfectly on desktop and tablets
- **Interactive Components** - Smooth animations and hover effects
- **Clean Typography** - Easy-to-read fonts and spacing

### 📊 **Comprehensive Monitoring**

- **Real-time Metrics** - Live monitoring of VOD checks
- **Performance Analytics** - Response times, success rates, trends
- **Series Management** - Easy series configuration and batch operations
- **System Health** - Complete system status monitoring

### 🏗️ **Clean Architecture**

- **SOLID Principles** - Maintainable and extensible code
- **Type Safety** - Full type hints throughout
- **Modular Design** - Clean separation of concerns
- **Error Handling** - Comprehensive error management

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Dashboard

```bash
# Windows - Easy launcher
run_dashboard.bat

# Command line
streamlit run main.py

# Custom port
streamlit run main.py --server.port 8502
```

### 3. Access Dashboard

Open your browser and navigate to:

- **Local:** http://localhost:8501
- **Network:** http://your-ip:8501

## 📁 Project Structure

```
vod_dashboard/
├── 📁 core/                    # Core business logic
│   ├── models/                 # Data models & interfaces
│   ├── services/              # Business services
│   └── interfaces/            # Abstract interfaces
├── 📁 infrastructure/         # External integrations
│   ├── vod_client/           # VOD checker integration
│   ├── data_storage/         # Data persistence
│   └── config/               # Configuration management
├── 📁 presentation/          # UI layer
│   ├── pages/                # Streamlit pages
│   ├── components/           # Reusable UI components
│   └── utils/                # UI utilities
├── 📁 shared/                # Shared utilities
│   ├── constants/            # Application constants
│   └── helpers/              # Common helpers
└── 📁 tests/                 # Test suite
    ├── unit/                 # Unit tests
    └── integration/          # Integration tests
```

## 🎯 Dashboard Pages

### 📊 **Main Dashboard**

- **Key Metrics Cards** - Episodes checked, success rates, response times
- **Real-time Charts** - Performance trends and analytics
- **System Status** - Health monitoring and alerts
- **Active Jobs** - Current checking operations

### 📺 **Series Management**

- **Folder Discovery** - Automatic server scanning
- **Custom Paths** - Manual series configuration
- **Batch Operations** - Multiple series management
- **Configuration** - Check parameters and settings

### 📈 **Analytics & Reports**

- **Performance Analytics** - Detailed metrics and trends
- **Series Analysis** - Individual series performance
- **Report Generation** - Custom reports and exports
- **Data Export** - Multiple format support

### 🔧 **System Status**

- **System Health** - Component status monitoring
- **Token Management** - Authentication handling
- **Logs Viewer** - Real-time log streaming
- **Settings** - System configuration

## 🎨 UI Components

### **Metric Cards**

Beautiful cards displaying key statistics with:

- Professional styling and animations
- Delta indicators (positive/negative changes)
- Icon support and color themes
- Responsive grid layouts

### **Status Indicators**

Clean status displays with:

- Color-coded status levels
- Animated pulse effects for active states
- Consistent styling across components
- Size variants (small, normal, large)

### **Progress Bars**

Smooth progress indicators featuring:

- Linear and circular variants
- Multi-segment progress bars
- Color themes and animations
- Percentage and label display

### **Charts & Visualizations**

Interactive charts using Plotly with:

- Professional blue color scheme
- Responsive design
- Hover effects and tooltips
- Multiple chart types

## 🔧 Configuration

### **Color Theme**

The dashboard uses a professional blue color scheme:

- **Primary Blue:** `#1E3A8A` - Main elements
- **Secondary Blue:** `#0EA5E9` - Accents and highlights
- **Success Green:** `#10B981` - Success indicators
- **Warning Yellow:** `#F59E0B` - Warning states
- **Error Red:** `#EF4444` - Error states

### **Customization**

Easy customization through:

- `shared/constants/colors.py` - Color scheme
- `presentation/components/` - UI components
- CSS styling in `UITheme.get_custom_css()`

## 📊 Data Models

### **Core Models**

- `EpisodeResult` - Individual episode check results
- `SeriesMetrics` - Aggregated series statistics
- `DashboardState` - Real-time dashboard state
- `CheckConfig` - Configuration for VOD checks
- `JobProgress` - Job tracking and progress

### **Type Safety**

Full type hints throughout:

- Pydantic models for validation
- Enum types for status values
- Generic types for collections
- Optional types for nullable fields

## 🧪 Testing

### **Test Structure**

```
tests/
├── unit/                 # Unit tests
│   ├── test_models.py   # Data model tests
│   ├── test_components.py # UI component tests
│   └── test_services.py # Service layer tests
└── integration/         # Integration tests
    ├── test_dashboard.py # Dashboard integration
    └── test_api.py      # API integration
```

### **Running Tests**

```bash
# All tests
pytest

# Unit tests only
pytest tests/unit/

# With coverage
pytest --cov=vod_dashboard
```

## 🔄 Integration

### **VOD Checker Integration**

The dashboard integrates with existing VOD checkers:

- `custom_paths_checker.py` - Custom series paths
- `folder_discovery_checker.py` - Automatic discovery
- `token_manager.py` - Authentication handling

### **Data Flow**

1. **Configuration** - Set up check parameters
2. **Execution** - Start VOD checking jobs
3. **Monitoring** - Real-time progress tracking
4. **Results** - Display and analyze results
5. **Reporting** - Generate comprehensive reports

## 📞 Support & Development

### **Development Setup**

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run tests: `pytest`
4. Start dashboard: `streamlit run main.py`

### **Code Quality**

- **Black** - Code formatting
- **MyPy** - Type checking
- **Ruff** - Linting
- **Pytest** - Testing

### **Contributing**

1. Follow clean architecture principles
2. Maintain type safety
3. Write comprehensive tests
4. Use consistent styling

---

**Built with ❤️ using Streamlit and Clean Architecture**

_Professional VOD monitoring made beautiful and easy._






