# Network Analyzer Pro API Documentation

[← Back to README](../README.md) | [User Guide](USER_GUIDE.md) | [Project Structure](PROJECT_STRUCTURE.md)

---

## 📑 Table of Contents
1. [Overview](#overview)
2. [Core Modules](#core-modules)
3. [GUI Modules](#gui-modules)
4. [Utility Modules](#utility-modules)
5. [Usage Examples](#usage-examples)
6. [Error Handling](#error-handling)
7. [Thread Safety](#thread-safety)
8. [Performance Considerations](#performance-considerations)
9. [Platform Compatibility](#platform-compatibility)
10. [Extending the API](#extending-the-api)
11. [Dependencies](#dependencies)
12. [Navigation](#navigation)

---

## Overview

This document provides detailed API documentation for the Network Analyzer Pro application, including all classes, methods, and their usage. For a high-level overview, see the [User Guide](USER_GUIDE.md).

---

## Core Modules

### NetworkMonitor

The main orchestrator class that coordinates all network monitoring activities.

#### Class: `NetworkMonitor`
```python
class NetworkMonitor:
    def __init__(self, config: Config)
    def start(self) -> None
    def stop(self) -> None
    def get_current_status(self) -> NetworkStatus
    def get_connected_devices(self) -> List[Dict[str, Any]]
    def get_service_latencies(self) -> Dict[str, str]
    def get_signal_history(self) -> tuple[List[float], List[float]]
```

**Methods:**
- `start()`: Starts all monitoring threads
- `stop()`: Stops all monitoring threads and cleans up resources
- `get_current_status()`: Returns current network status information
- `get_connected_devices()`: Returns list of discovered network devices
- `get_service_latencies()`: Returns latency measurements for various services
- `get_signal_history()`: Returns signal strength history and timestamps

#### Class: `NetworkStatus`
```python
@dataclass
class NetworkStatus:
    ssid: str = ""
    signal_strength: float = 0.0
    channel: int = 0
    ip_address: str = ""
    gateway: str = ""
    netmask: str = ""
    security: str = ""
    wifi_standard: str = ""
    band: str = ""
    host_name: str = ""
    host_mac: str = ""
    router_mac: str = ""
    location: str = ""
    isp: str = ""
    dns_servers: List[str] = None
```

---

### WiFiScanner
Handles WiFi network scanning and information gathering.

#### Class: `WiFiScanner`
```python
class WiFiScanner:
    def __init__(self, config: NetworkConfig)
    def scan_current_network(self) -> Dict[str, Any]
    def get_location(self) -> str
    def get_isp(self) -> str
    def get_dns_servers(self) -> List[str]
    def detect_wifi_standard(self, radio_type: str) -> str
```

**Methods:**
- `scan_current_network()`: Scans and returns current WiFi network information
- `get_location()`: Gets geographic location based on IP address
- `get_isp()`: Gets Internet Service Provider information
- `get_dns_servers()`: Gets configured DNS servers
- `detect_wifi_standard()`: Determines WiFi standard from radio type

---

### DeviceScanner
Discovers and identifies devices on the network.

#### Class: `DeviceScanner`
```python
class DeviceScanner:
    def __init__(self, config: NetworkConfig)
    def scan_devices(self) -> List[Dict[str, Any]]
    def identify_device(self, mac_address: str) -> str
```

**Methods:**
- `scan_devices()`: Scans network for connected devices
- `identify_device()`: Identifies device vendor from MAC address

---

### LatencyMonitor
Measures network latency to various targets.

#### Class: `LatencyMonitor`
```python
class LatencyMonitor:
    def __init__(self, config: NetworkConfig)
    def measure_latency(self, target: str) -> Dict[str, float]
    def measure_service_latencies(self) -> Dict[str, str]
```

**Methods:**
- `measure_latency()`: Measures ping and jitter to a specific target
- `measure_service_latencies()`: Measures latency to predefined services

---

### TrafficLogger
Logs network traffic statistics.

#### Class: `TrafficLogger`
```python
class TrafficLogger:
    def __init__(self, config: Config)
    def start(self) -> None
    def stop(self) -> None
    def get_traffic_data(self) -> List[Dict[str, Any]]
```

**Methods:**
- `start()`: Starts traffic logging
- `stop()`: Stops traffic logging
- `get_traffic_data()`: Returns historical traffic data

---

## GUI Modules

### MainWindow
The main application window and user interface.

#### Class: `MainWindow`
```python
class MainWindow:
    def __init__(self, root: tk.Tk, network_monitor: NetworkMonitor, config: Config)
    def show(self) -> None
    def update_display(self) -> None
    def create_menu(self) -> None
    def create_widgets(self) -> None
```

**Methods:**
- `show()`: Displays the main window
- `update_display()`: Updates all display elements with current data
- `create_menu()`: Creates the application menu bar
- `create_widgets()`: Creates and arranges GUI widgets

---

## Utility Modules

### Config
Configuration management for the application.

#### Class: `Config`
```python
@dataclass
class Config:
    network: NetworkConfig
    ui: UIConfig
    logging: LoggingConfig
    data_dir: str = "data"
    assets_dir: str = "assets"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Config'
    def to_dict(self) -> Dict[str, Any]
```

**Functions:**
```python
def load_config(config_path: Optional[Path] = None) -> Config
def save_config(config: Config, config_path: Optional[Path] = None) -> bool
```

### Logger
Logging configuration and management.

**Functions:**
```python
def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    max_file_size: int = 10485760,
    backup_count: int = 5
) -> None

def get_logger(name: str) -> logging.Logger
```

---

## Usage Examples

### Basic Usage
```python
from network_analyzer.app import NetworkAnalyzerApp
from network_analyzer.utils.config import load_config

# Load configuration
config = load_config()

# Create and run application
app = NetworkAnalyzerApp(config)
app.run()
```

### Programmatic Network Monitoring
```python
from network_analyzer.core.network_monitor import NetworkMonitor
from network_analyzer.utils.config import load_config

# Load configuration
config = load_config()

# Create network monitor
monitor = NetworkMonitor(config)

# Start monitoring
monitor.start()

try:
    # Get current status
    status = monitor.get_current_status()
    print(f"SSID: {status.ssid}")
    print(f"Signal: {status.signal_strength} dBm")
    
    # Get connected devices
    devices = monitor.get_connected_devices()
    print(f"Found {len(devices)} devices")
    
finally:
    # Stop monitoring
    monitor.stop()
```

### Custom Configuration
```python
from network_analyzer.utils.config import Config, NetworkConfig, UIConfig, LoggingConfig

# Create custom configuration
config = Config(
    network=NetworkConfig(
        scan_interval=2,
        device_scan_interval=15
    ),
    ui=UIConfig(
        window_width=1400,
        window_height=900
    ),
    logging=LoggingConfig(
        level="DEBUG"
    )
)

# Use custom configuration
app = NetworkAnalyzerApp(config)
app.run()
```

---

## Error Handling

All methods include proper error handling and logging. Exceptions are logged with full stack traces for debugging purposes.

### Common Exceptions
- `NetworkScanError`: Raised when network scanning fails
- `DeviceDiscoveryError`: Raised when device discovery fails
- `ConfigurationError`: Raised when configuration is invalid
- `PermissionError`: Raised when insufficient permissions for network operations

---

## Thread Safety

The NetworkMonitor class is thread-safe and uses locks to protect shared data structures. All getter methods return copies of data to prevent race conditions.

---

## Performance Considerations
- Network scanning operations are performed in separate threads to avoid blocking the UI
- Signal history is limited to prevent memory growth
- Device scanning intervals can be adjusted based on network size
- Logging levels can be adjusted to reduce I/O overhead

---

## Platform Compatibility

### Windows
- Full functionality supported
- Requires administrative privileges for packet capture
- Uses Windows-specific network commands

### Linux/macOS
- Core functionality supported
- Some features may require root privileges
- Uses standard Unix network tools

---

## Extending the API

- Add new modules in `src/network_analyzer/core/` or `utils/`.
- Follow the modular design and use type hints and docstrings.
- Register new features in the main application class.
- Add tests in `tests/` for new modules.
- Document new APIs in this file.

---

## Dependencies

See `requirements.txt` for a complete list of dependencies. Key dependencies include:
- `scapy`: Packet capture and analysis
- `psutil`: System and network information
- `matplotlib`: Real-time graphing
- `tkinter`: GUI framework
- `requests`: HTTP requests for external services

---

## 🔗 Navigation
- [← Back to README](../README.md)
- [User Guide](USER_GUIDE.md)
- [Project Structure](PROJECT_STRUCTURE.md)