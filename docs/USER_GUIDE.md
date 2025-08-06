# Network Analyzer Pro - User Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [Main Interface](#main-interface)
3. [Features Overview](#features-overview)
4. [Advanced Features](#advanced-features)
5. [Troubleshooting](#troubleshooting)
6. [Tips and Best Practices](#tips-and-best-practices)

## Getting Started

### System Requirements

Before installing Network Analyzer Pro, ensure your system meets the following requirements:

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

When you first launch Network Analyzer Pro:

1. The application will automatically start scanning your network
2. Allow a few seconds for initial data collection
3. Grant any requested network permissions
4. The main dashboard will populate with your network information

## Main Interface

### Dashboard Layout

The main window is divided into several sections:

#### 1. Network Status Panel (Top)
Displays current network connection details:
- **SSID**: Your WiFi network name
- **IP Address**: Your device's IP address
- **Gateway**: Router IP address
- **Signal Strength**: WiFi signal in dBm
- **Channel**: WiFi channel number
- **Security**: Authentication type (WPA2, WPA3, etc.)

#### 2. Service Latency Panel (Left)
Shows ping times to popular services:
- Google (google.com)
- Facebook (facebook.com)
- YouTube (youtube.com)
- Cloudflare DNS (1.1.1.1)
- Instagram (instagram.com)
- X/Twitter (x.com)
- Your local gateway

#### 3. Connected Devices Panel (Center)
Lists all devices on your network:
- **IP Address**: Device network address
- **MAC Address**: Hardware identifier
- **Device Name**: Identified device name or manufacturer

#### 4. Network Tables Panel (Right)
Technical network information:
- **Interface Table**: Network interface details
- **Routing Table**: System routing information
- **ARP Table**: Address resolution entries

#### 5. Signal Strength Graph (Bottom)
Real-time graph showing WiFi signal strength over time.

### Menu Bar

#### Analysis Menu
- **Channel Congestion**: Analyze WiFi channel usage
- **Traffic Logs**: View network traffic history
- **Generate PDF Report**: Create comprehensive network report
- **Deep Packet Inspection**: Real-time packet analysis

## Features Overview

### Real-Time Monitoring

Network Analyzer Pro continuously monitors your network and updates information in real-time:

- **Signal Strength**: Updates every second
- **Device Discovery**: Scans every 10 seconds
- **Latency Measurements**: Continuous ping monitoring
- **Traffic Logging**: Records data every 10 seconds

### Speed Testing

Click the **Speed Test** button to measure your internet connection:

1. The test measures both download and upload speeds
2. Results are displayed in the Network Status panel
3. Testing typically takes 30-60 seconds
4. Requires `fast-cli` to be installed globally

### Device Identification

The application automatically identifies devices on your network:

- **Manufacturer Detection**: Uses MAC address lookup
- **Device Type Recognition**: Identifies common device types
- **Name Resolution**: Attempts to resolve device hostnames
- **Vendor Information**: Shows manufacturer details when available

## Advanced Features

### Deep Packet Inspection (DPI)

Access via `Analysis > Deep Packet Inspection`:

#### Features:
- **Real-time packet capture**
- **Protocol filtering** (TCP, UDP, ICMP, ARP, etc.)
- **Source/destination tracking**
- **Packet size and timing information**
- **Protocol analysis**

#### Usage:
1. Select `Analysis > Deep Packet Inspection` from the menu
2. Choose a protocol filter from the dropdown (or select "All")
3. View real-time packet information in the table
4. Close the window to stop packet capture

#### Security Note:
DPI requires administrative privileges and may trigger antivirus warnings due to its packet capture capabilities.

### Channel Congestion Analysis

Access via `Analysis > Channel Congestion`:

#### Purpose:
- Identify crowded WiFi channels
- Optimize your network performance
- Detect hidden networks
- Plan channel changes

#### Information Provided:
- **Channel Usage**: Number of networks per channel
- **Hidden Networks**: Count of networks without visible SSIDs
- **Congestion Levels**: Visual representation of channel usage

### Traffic Logging

Access via `Analysis > Traffic Logs`:

#### Features:
- **Historical Data**: View past network usage
- **Bandwidth Tracking**: Monitor data sent/received
- **Time-based Analysis**: Identify usage patterns
- **CSV Export**: Data stored in standard format

#### Data Includes:
- Timestamp of measurement
- Bytes sent since system boot
- Bytes received since system boot
- Calculated transfer rates

### PDF Report Generation

Access via `Analysis > Generate PDF Report`:

#### Report Contents:
- **Network Status Summary**
- **Connected Devices List**
- **Service Latency Measurements**
- **Channel Congestion Analysis**
- **Traffic Statistics**
- **System Information**

#### Usage:
1. Select `Analysis > Generate PDF Report`
2. Choose save location and filename
3. Wait for report generation (5-10 seconds)
4. Open the generated PDF file

## Troubleshooting

### Common Issues

#### Application Won't Start
**Symptoms**: Error messages on startup, missing modules
**Solutions**:
1. Verify Python version: `python --version` (should be 3.8+)
2. Install missing dependencies: `pip install -r requirements.txt`
3. Check file permissions in installation directory

#### No Network Data Displayed
**Symptoms**: Empty device list, no signal strength
**Solutions**:
1. Ensure you're connected to a WiFi network
2. Run as administrator (Windows) or with sudo (Linux/macOS)
3. Check firewall settings
4. Verify network adapter is working

#### Speed Test Fails
**Symptoms**: "Speed Test Error" message
**Solutions**:
1. Install fast-cli globally: `npm install -g fast-cli`
2. Check internet connectivity
3. Verify firewall allows outbound connections
4. Try running speed test manually: `fast --upload`

#### DPI Feature Unavailable
**Symptoms**: "Scapy is not installed" error
**Solutions**:
1. Install Scapy: `pip install scapy`
2. Run with administrator privileges
3. On Windows, may need to install Npcap or WinPcap
4. Check antivirus software isn't blocking packet capture

#### Permission Errors
**Symptoms**: "Permission denied" or "Access denied" errors
**Solutions**:
1. **Windows**: Right-click and "Run as administrator"
2. **Linux/macOS**: Use `sudo python src/main.py`
3. Add user to appropriate network groups
4. Check UAC settings on Windows

### Performance Issues

#### High CPU Usage
**Causes**: Too frequent scanning, many devices on network
**Solutions**:
1. Increase scan intervals in configuration
2. Close unnecessary features (DPI, etc.)
3. Reduce signal history length
4. Check for background processes

#### Memory Usage Growing
**Causes**: Long-running sessions, large traffic logs
**Solutions**:
1. Restart application periodically
2. Clear traffic logs: delete `data/traffic_log.csv`
3. Reduce signal history retention
4. Close unused analysis windows

### Network-Specific Issues

#### Can't See All Devices
**Causes**: Network segmentation, device privacy settings
**Solutions**:
1. Ensure you're on the same network segment
2. Some devices hide from network scans
3. Check router settings for device isolation
4. Modern devices may use MAC randomization

#### Inaccurate Signal Readings
**Causes**: Driver issues, hardware limitations
**Solutions**:
1. Update WiFi drivers
2. Check antenna connections
3. Compare with other tools
4. Consider hardware limitations

## Tips and Best Practices

### Optimal Usage

1. **Run with Appropriate Privileges**
   - Windows: Run as administrator for full functionality
   - Linux/macOS: Use sudo for packet capture features

2. **Network Positioning**
   - Use from different locations to test coverage
   - Monitor signal strength while moving around
   - Identify dead zones and interference sources

3. **Regular Monitoring**
   - Check channel congestion periodically
   - Monitor for new devices on your network
   - Review traffic patterns for anomalies

4. **Security Awareness**
   - Regularly check connected devices
   - Investigate unknown devices immediately
   - Monitor for unusual traffic patterns
   - Keep the application updated

### Performance Optimization

1. **Configuration Tuning**
   - Adjust scan intervals based on your needs
   - Reduce history retention for better performance
   - Disable unused features

2. **System Resources**
   - Close other network-intensive applications
   - Ensure adequate system memory
   - Use wired connection for the monitoring device when possible

3. **Network Health**
   - Use channel congestion analysis to optimize WiFi
   - Monitor latency trends over time
   - Identify and resolve interference sources

### Data Management

1. **Log Rotation**
   - Traffic logs grow over time
   - Periodically archive or delete old logs
   - Consider automated cleanup scripts

2. **Report Generation**
   - Generate reports during network issues for documentation
   - Keep reports for trend analysis
   - Share reports with network administrators

3. **Backup Configuration**
   - Save custom configurations
   - Document network changes
   - Keep baseline measurements for comparison

### Advanced Usage

1. **Scripting Integration**
   - Use the API for automated monitoring
   - Create custom alerts based on thresholds
   - Integrate with other network tools

2. **Multi-Location Monitoring**
   - Run on multiple devices for comprehensive coverage
   - Compare measurements from different locations
   - Identify network infrastructure issues

3. **Troubleshooting Workflows**
   - Establish baseline measurements
   - Document network changes
   - Use historical data for problem diagnosis

## Getting Help

If you encounter issues not covered in this guide:

1. **Check the Logs**
   - Application logs: `logs/application.log`
   - Look for error messages and stack traces

2. **Community Support**
   - GitHub Issues: Report bugs and request features
   - GitHub Discussions: Ask questions and share tips

3. **Documentation**
   - API Documentation: For developers and advanced users
   - Configuration Guide: For customizing behavior

4. **Contact Support**
   - Email: support@networkanalyzerpro.com
   - Include log files and system information

Remember to always use Network Analyzer Pro responsibly and in compliance with your local laws and network policies.