# Network Analyzer Pro - User Guide

[← Back to README](../README.md) | [API Reference](API.md) | [Project Structure](PROJECT_STRUCTURE.md)

---

## Table of Contents
1. [Getting Started](#getting-started)
2. [Main Interface](#main-interface)
3. [Features Overview](#features-overview)
4. [Advanced Features](#advanced-features)
5. [Troubleshooting](#troubleshooting)
6. [Tips and Best Practices](#tips-and-best-practices)
7. [FAQ](#faq)
8. [Navigation](#navigation)

---

## Getting Started

### System Requirements
- **Operating System**: Windows 10/11, Linux (Ubuntu 18.04+), or macOS 10.14+
- **Python**: Version 3.8 or higher
- **RAM**: Minimum 512MB available memory
- **Network**: Active network connection
- **Permissions**: Administrator/root access for advanced features

### Installation
1. **Download and Extract**
   ```bash
   # Download the latest release
   # Extract to your preferred directory
   cd network-analyzer-pro
   ```
2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the Application**
   ```bash
   python src/main.py
   ```

### First Launch
- The application will automatically start scanning your network
- Allow a few seconds for initial data collection
- Grant any requested network permissions
- The main dashboard will populate with your network information

---

## Main Interface

### Dashboard Layout

> **Screenshot Placeholder:**
> ![Dashboard Screenshot](../assets/logos/dashboard_placeholder.png)

The main window is divided into several sections:

#### 1. Network Status Panel (Top)
- **SSID**: Your WiFi network name
- **IP Address**: Your device's IP address
- **Gateway**: Router IP address
- **Signal Strength**: WiFi signal in dBm
- **Channel**: WiFi channel number
- **Security**: Authentication type (WPA2, WPA3, etc.)

#### 2. Service Latency Panel (Left)
- Shows ping times to popular services (Google, Facebook, YouTube, etc.)

#### 3. Connected Devices Panel (Center)
- Lists all devices on your network (IP, MAC, device name)

#### 4. Network Tables Panel (Right)
- Interface, routing, and ARP tables

#### 5. Signal Strength Graph (Bottom)
- Real-time graph showing WiFi signal strength over time

### Menu Bar
- **Analysis Menu**: Channel Congestion, Traffic Logs, Generate PDF Report, Deep Packet Inspection

---

## Features Overview

### Real-Time Monitoring
- Signal strength, device discovery, latency, and traffic logging update in real-time

### Speed Testing
- Click the **Speed Test** button to measure your internet connection
- Results are displayed in the Network Status panel
- Requires `fast-cli` to be installed globally

### Device Identification
- Manufacturer detection, device type recognition, name resolution, and vendor info

---

## Advanced Features

### Deep Packet Inspection (DPI)
- Real-time packet capture and protocol filtering
- Source/destination tracking, packet size, and timing info
- Requires admin/root privileges

### Channel Congestion Analysis
- Analyze WiFi channel usage, detect hidden networks, and optimize performance

### Traffic Logging
- Historical data, bandwidth tracking, time-based analysis, CSV export

### PDF Report Generation
- Generate comprehensive network reports with one click

---

## Troubleshooting

| Problem                  | Solution                                                      |
|--------------------------|---------------------------------------------------------------|
| App won't start          | Check Python version (3.8+), install dependencies             |
| No network data          | Run as admin/sudo, check firewall, verify network connection  |
| Speed test fails         | Install `fast-cli` globally: `npm install -g fast-cli`        |
| DPI feature unavailable  | Install Scapy: `pip install scapy`, run as admin/sudo         |
| Permission errors        | Run as admin (Windows) or with `sudo` (Linux/macOS)           |

---

## Tips and Best Practices

- **Run with Appropriate Privileges**: Admin/sudo for full functionality
- **Network Positioning**: Test from different locations for coverage
- **Regular Monitoring**: Check channel congestion and device list periodically
- **Security Awareness**: Investigate unknown devices and monitor for anomalies
- **Performance Optimization**: Adjust scan intervals and disable unused features
- **Data Management**: Rotate logs, generate reports, and backup configuration

---

## FAQ

**Q: Why do I need admin/root privileges?**
- Some features (like packet capture) require low-level network access.

**Q: How do I export my traffic logs?**
- Use the Traffic Logs feature in the Analysis menu; logs are stored as CSV in `data/traffic_log.csv`.

**Q: Can I run this on Linux or macOS?**
- Yes, but some features may require additional permissions or dependencies.

**Q: Where are reports saved?**
- PDF reports are saved in the `data/reports/` directory by default.

**Q: How do I get help or report a bug?**
- See the Troubleshooting section, check logs in `logs/`, or open an issue on GitHub.

---

## 🔗 Navigation
- [← Back to README](../README.md)
- [API Reference](API.md)
- [Project Structure](PROJECT_STRUCTURE.md)