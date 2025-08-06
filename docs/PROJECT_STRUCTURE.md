# Network Analyzer Pro - Project Structure

## Overview

This document describes the formal project structure of Network Analyzer Pro, explaining the organization of files, modules, and their purposes.

## Directory Structure

```
Network-Analyzer-Pro/
├── README.md                     # Main project documentation
├── LICENSE                       # MIT License
├── CHANGELOG.md                  # Version history and changes
├── setup.py                      # Package installation script
├── requirements.txt              # Production dependencies
├── requirements-dev.txt          # Development dependencies
├── .gitignore                    # Git ignore rules
├── pyproject.toml               # Modern Python project configuration
│
├── src/                         # Source code directory
│   ├── main.py                  # Application entry point
│   └── network_analyzer/        # Main package
│       ├── __init__.py          # Package initialization
│       ├── app.py               # Main application class
│       ├── core/                # Core functionality modules
│       │   ├── __init__.py
│       │   ├── network_monitor.py    # Main monitoring orchestrator
│       │   ├── wifi_scanner.py       # WiFi scanning functionality
│       │   ├── device_scanner.py     # Device discovery
│       │   ├── latency_monitor.py    # Latency measurements
│       │   ├── traffic_logger.py     # Network traffic logging
│       │   ├── packet_analyzer.py    # Deep packet inspection
│       │   └── report_generator.py   # PDF report generation
│       ├── gui/                 # User interface modules
│       │   ├── __init__.py
│       │   ├── main_window.py        # Main application window
│       │   ├── widgets/              # Custom GUI widgets
│       │   │   ├── __init__.py
│       │   │   ├── network_status.py
│       │   │   ├── device_list.py
│       │   │   ├── latency_panel.py
│       │   │   └── signal_graph.py
│       │   └── dialogs/              # Dialog windows
│       │       ├── __init__.py
│       │       ├── dpi_window.py
│       │       ├── congestion_window.py
│       │       └── traffic_window.py
│       └── utils/               # Utility modules
│           ├── __init__.py
│           ├── config.py             # Configuration management
│           ├── logger.py             # Logging setup
│           ├── network_utils.py      # Network utility functions
│           └── file_utils.py         # File operations
│
├── assets/                      # Static assets
│   ├── logos/                   # Service logos
│   │   ├── google.png
│   │   ├── facebook.png
│   │   ├── youtube.png
│   │   ├── cloudflare.png
│   │   ├── instagram.png
│   │   ├── x.png
│   │   └── gateway.png
│   ├── icons/                   # Application icons
│   └── themes/                  # UI themes (future)
│
├── config/                      # Configuration files
│   ├── app_config.json          # Main application configuration
│   ├── network_config.json      # Network-specific settings
│   └── ui_config.json           # UI preferences
│
├── data/                        # Data storage
│   ├── traffic_log.csv          # Network traffic logs
│   ├── device_cache.json        # Cached device information
│   └── reports/                 # Generated reports
│
├── logs/                        # Log files
│   ├── application.log          # Main application log
│   ├── network.log              # Network-specific logs
│   └── error.log                # Error logs
│
├── tests/                       # Test suite
│   ├── __init__.py
│   ├── test_config.py           # Configuration tests
│   ├── test_network_monitor.py  # Network monitoring tests
│   ├── test_wifi_scanner.py     # WiFi scanner tests
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── gui/                     # GUI tests
│
├── docs/                        # Documentation
│   ├── API.md                   # API documentation
│   ├── USER_GUIDE.md            # User guide
│   ├── CONTRIBUTING.md          # Contribution guidelines
│   ├── INSTALLATION.md          # Installation instructions
│   ├── TROUBLESHOOTING.md       # Troubleshooting guide
│   ├── PROJECT_STRUCTURE.md     # This file
│   └── DEVELOPMENT.md           # Development guide
│
└── scripts/                     # Utility scripts
    ├── install.py               # Installation script
    ├── build.py                 # Build script
    ├── test.py                  # Test runner
    └── deploy.py                # Deployment script
```

## Module Descriptions

### Core Modules (`src/network_analyzer/core/`)

#### `network_monitor.py`
- **Purpose**: Main orchestrator for all network monitoring activities
- **Key Classes**: `NetworkMonitor`, `NetworkStatus`
- **Responsibilities**:
  - Coordinates all monitoring threads
  - Manages data collection and synchronization
  - Provides thread-safe access to network data
  - Handles start/stop lifecycle

#### `wifi_scanner.py`
- **Purpose**: WiFi network scanning and information gathering
- **Key Classes**: `WiFiScanner`
- **Responsibilities**:
  - Scans current WiFi network properties
  - Detects WiFi standards and capabilities
  - Retrieves location and ISP information
  - Cross-platform network interface handling

#### `device_scanner.py`
- **Purpose**: Network device discovery and identification
- **Key Classes**: `DeviceScanner`
- **Responsibilities**:
  - Discovers devices on the local network
  - Identifies device vendors from MAC addresses
  - Maintains device cache for performance
  - Handles device name resolution

#### `latency_monitor.py`
- **Purpose**: Network latency measurement and monitoring
- **Key Classes**: `LatencyMonitor`
- **Responsibilities**:
  - Measures ping times to various targets
  - Calculates jitter and packet loss
  - Monitors service-specific latencies
  - Provides statistical analysis

#### `traffic_logger.py`
- **Purpose**: Network traffic logging and analysis
- **Key Classes**: `TrafficLogger`
- **Responsibilities**:
  - Logs network traffic statistics
  - Maintains historical data
  - Provides data export capabilities
  - Handles log rotation and cleanup

#### `packet_analyzer.py`
- **Purpose**: Deep packet inspection and analysis
- **Key Classes**: `PacketAnalyzer`
- **Responsibilities**:
  - Real-time packet capture
  - Protocol analysis and filtering
  - Security analysis features
  - Packet statistics and reporting

#### `report_generator.py`
- **Purpose**: PDF report generation
- **Key Classes**: `ReportGenerator`
- **Responsibilities**:
  - Generates comprehensive network reports
  - Creates charts and visualizations
  - Formats data for presentation
  - Handles multiple export formats

### GUI Modules (`src/network_analyzer/gui/`)

#### `main_window.py`
- **Purpose**: Main application window and UI coordination
- **Key Classes**: `MainWindow`
- **Responsibilities**:
  - Creates and manages main window layout
  - Coordinates widget updates
  - Handles menu actions
  - Manages window lifecycle

#### `widgets/` Directory
Contains custom GUI widgets for specific functionality:
- `network_status.py`: Network status display panel
- `device_list.py`: Connected devices table
- `latency_panel.py`: Service latency display
- `signal_graph.py`: Real-time signal strength graph

#### `dialogs/` Directory
Contains dialog windows for specific features:
- `dpi_window.py`: Deep packet inspection interface
- `congestion_window.py`: Channel congestion analysis
- `traffic_window.py`: Traffic log viewer

### Utility Modules (`src/network_analyzer/utils/`)

#### `config.py`
- **Purpose**: Configuration management system
- **Key Classes**: `Config`, `NetworkConfig`, `UIConfig`, `LoggingConfig`
- **Responsibilities**:
  - Loads and saves configuration files
  - Provides type-safe configuration access
  - Handles configuration validation
  - Supports configuration migration

#### `logger.py`
- **Purpose**: Logging system setup and management
- **Key Functions**: `setup_logging()`, `get_logger()`
- **Responsibilities**:
  - Configures application logging
  - Sets up log rotation
  - Manages log levels
  - Provides module-specific loggers

#### `network_utils.py`
- **Purpose**: Network utility functions
- **Responsibilities**:
  - Common network operations
  - IP address validation and manipulation
  - Network interface utilities
  - Cross-platform network functions

#### `file_utils.py`
- **Purpose**: File operation utilities
- **Responsibilities**:
  - Safe file operations
  - Path management
  - Data serialization/deserialization
  - Backup and recovery functions

## Configuration System

### Configuration Files

#### `config/app_config.json`
Main application configuration containing:
- Network scanning parameters
- UI preferences
- Logging configuration
- Data storage settings

#### `config/network_config.json`
Network-specific settings:
- Scan intervals
- Timeout values
- Service endpoints
- Protocol preferences

#### `config/ui_config.json`
User interface preferences:
- Window dimensions
- Theme settings
- Update intervals
- Display options

### Configuration Classes

The configuration system uses dataclasses for type safety:

```python
@dataclass
class NetworkConfig:
    scan_interval: int = 1
    device_scan_interval: int = 10
    # ... other settings

@dataclass
class Config:
    network: NetworkConfig
    ui: UIConfig
    logging: LoggingConfig
```

## Data Management

### Data Storage

#### `data/traffic_log.csv`
Network traffic statistics in CSV format:
- Timestamp
- Bytes sent
- Bytes received
- Transfer rates

#### `data/device_cache.json`
Cached device information:
- MAC to vendor mappings
- Device names and types
- Last seen timestamps

#### `data/reports/`
Generated reports directory:
- PDF reports
- Export files
- Historical data

### Data Flow

1. **Collection**: Core modules collect network data
2. **Processing**: Data is processed and analyzed
3. **Storage**: Results stored in appropriate formats
4. **Display**: GUI modules display processed data
5. **Export**: Reports and exports generated on demand

## Threading Architecture

### Main Threads

1. **GUI Thread**: Handles user interface updates
2. **Network Monitor Thread**: Coordinates data collection
3. **WiFi Scanner Thread**: Scans WiFi information
4. **Device Scanner Thread**: Discovers network devices
5. **Latency Monitor Thread**: Measures network latency
6. **Traffic Logger Thread**: Logs network traffic

### Thread Safety

- All shared data protected by locks
- Thread-safe data structures used
- Proper cleanup on application exit
- Exception handling in all threads

## Error Handling

### Logging Strategy

- **DEBUG**: Detailed diagnostic information
- **INFO**: General operational messages
- **WARNING**: Potential issues that don't stop operation
- **ERROR**: Errors that affect functionality
- **CRITICAL**: Serious errors that may cause shutdown

### Exception Handling

- All modules include comprehensive exception handling
- Errors logged with full stack traces
- Graceful degradation when features unavailable
- User-friendly error messages in GUI

## Testing Strategy

### Test Categories

1. **Unit Tests**: Test individual functions and classes
2. **Integration Tests**: Test module interactions
3. **GUI Tests**: Test user interface components
4. **Performance Tests**: Test system performance
5. **Security Tests**: Test security features

### Test Coverage

- Aim for >80% code coverage
- Critical paths have 100% coverage
- All public APIs tested
- Error conditions tested

## Build and Deployment

### Build Process

1. **Dependency Installation**: Install required packages
2. **Code Validation**: Run linters and type checkers
3. **Testing**: Execute full test suite
4. **Documentation**: Generate API documentation
5. **Packaging**: Create distribution packages

### Deployment Options

1. **Source Distribution**: Python package installation
2. **Binary Distribution**: Compiled executables
3. **Container**: Docker container deployment
4. **Installer**: Platform-specific installers

## Development Workflow

### Code Organization

- Follow PEP 8 style guidelines
- Use type hints throughout
- Comprehensive docstrings
- Modular design principles

### Version Control

- Git-based version control
- Feature branch workflow
- Semantic versioning
- Automated testing on commits

### Documentation

- API documentation generated from docstrings
- User documentation in Markdown
- Code comments for complex logic
- Architecture decision records

## Future Enhancements

### Planned Improvements

1. **Web Interface**: Browser-based dashboard
2. **Mobile App**: Companion mobile application
3. **Cloud Integration**: Cloud-based analytics
4. **Advanced Analytics**: Machine learning features
5. **Multi-language**: Internationalization support

### Extensibility

- Plugin architecture for custom features
- API for third-party integrations
- Configurable monitoring modules
- Custom report templates

This project structure provides a solid foundation for a professional network monitoring application with room for future growth and enhancement.