# Network Analyzer Pro - Project Structure

[← Back to README](../README.md) | [User Guide](USER_GUIDE.md) | [API Reference](API.md)

---

## 📑 Table of Contents
1. [Overview](#overview)
2. [Directory Structure](#directory-structure)
3. [Module Descriptions](#module-descriptions)
4. [Configuration System](#configuration-system)
5. [Data Management](#data-management)
6. [Threading Architecture](#threading-architecture)
7. [Error Handling](#error-handling)
8. [Testing Strategy](#testing-strategy)
9. [Build and Deployment](#build-and-deployment)
10. [Development Workflow](#development-workflow)
11. [For Contributors](#for-contributors)
12. [Navigation](#navigation)

---

## Overview

This document describes the formal project structure of Network Analyzer Pro, explaining the organization of files, modules, and their purposes. For a high-level summary, see the [Project Summary](../PROJECT_SUMMARY.md).

---

## Directory Structure

```mermaid
graph TD;
  A[Network-Analyzer-Pro] --> B[README.md]
  A --> C[LICENSE]
  A --> D[CHANGELOG.md]
  A --> E[setup.py]
  A --> F[requirements.txt]
  A --> G[requirements-dev.txt]
  A --> H[pyproject.toml]
  A --> I[src/]
  I --> I1[main.py]
  I --> I2[network_analyzer/]
  I2 --> I2a[core/]
  I2a --> I2a1[network_monitor.py]
  I2a --> I2a2[wifi_scanner.py]
  I2a --> I2a3[device_scanner.py]
  I2a --> I2a4[latency_monitor.py]
  I2a --> I2a5[traffic_logger.py]
  I2a --> I2a6[packet_analyzer.py]
  I2a --> I2a7[report_generator.py]
  I2 --> I2b[gui/]
  I2b --> I2b1[main_window.py]
  I2b --> I2b2[widgets/]
  I2b --> I2b3[dialogs/]
  I2 --> I2c[utils/]
  I2c --> I2c1[config.py]
  I2c --> I2c2[logger.py]
  I2c --> I2c3[network_utils.py]
  I2c --> I2c4[file_utils.py]
  A --> J[assets/]
  J --> J1[logos/]
  A --> K[config/]
  K --> K1[app_config.json]
  K --> K2[network_config.json]
  K --> K3[ui_config.json]
  A --> L[data/]
  L --> L1[traffic_log.csv]
  L --> L2[device_cache.json]
  L --> L3[reports/]
  A --> M[logs/]
  M --> M1[application.log]
  M --> M2[network.log]
  M --> M3[error.log]
  A --> N[tests/]
  N --> N1[test_config.py]
  N --> N2[unit/]
  N --> N3[integration/]
  N --> N4[gui/]
  A --> O[docs/]
  O --> O1[API.md]
  O --> O2[USER_GUIDE.md]
  O --> O3[PROJECT_STRUCTURE.md]
  O --> O4[CONTRIBUTING.md]
  O --> O5[INSTALLATION.md]
  O --> O6[TROUBLESHOOTING.md]
  O --> O7[DEVELOPMENT.md]
  A --> P[scripts/]
  P --> P1[install.py]
  P --> P2[build.py]
  P --> P3[test.py]
  P --> P4[deploy.py]
```

---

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

---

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

---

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

---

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

---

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

---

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

---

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

---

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

---

## For Contributors

- Follow the modular structure: add new features in the appropriate `core/`, `gui/`, or `utils/` subdirectory.
- Use type hints and docstrings for all new code.
- Add tests for new features in `tests/`.
- Update documentation in `docs/` as needed.
- See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## 🔗 Navigation
- [← Back to README](../README.md)
- [User Guide](USER_GUIDE.md)
- [API Reference](API.md)