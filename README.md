# Network Analyzer Pro

A comprehensive network monitoring and analysis tool built with Python and Tkinter, providing real-time network diagnostics, device discovery, traffic monitoring, and deep packet inspection capabilities.

## 🚀 Features

### Core Network Analysis
- **Real-time WiFi monitoring** with signal strength tracking
- **Network device discovery** and identification
- **Latency measurement** for multiple services (Google, Facebook, YouTube, etc.)
- **Channel congestion analysis** for WiFi optimization
- **Deep Packet Inspection (DPI)** with protocol filtering
- **Network traffic logging** and analysis

### Advanced Diagnostics
- **Routing table visualization**
- **ARP table monitoring**
- **Interface information display**
- **Speed testing integration**
- **Geographic location detection**
- **ISP identification**

### Reporting & Export
- **PDF report generation** with comprehensive network statistics
- **CSV traffic logs** for historical analysis
- **Real-time graphical displays** of signal strength
- **Service latency monitoring** with visual indicators

## 📋 Requirements

### System Requirements
- **Operating System**: Windows 10/11 (primary), Linux/macOS (limited support)
- **Python**: 3.8 or higher
- **Memory**: 512MB RAM minimum
- **Network**: Active network connection for full functionality

### Python Dependencies
```
scapy>=2.4.5
psutil>=5.8.0
pywifi>=1.1.12
pysnmp>=4.4.12
pycryptodome>=3.15.0
pyshark>=0.4.5
reportlab>=3.6.0
requests>=2.28.0
matplotlib>=3.5.0
pillow>=9.0.0
netifaces>=0.11.0
ping3>=4.0.0
numpy>=1.21.0
who-is-on-my-wifi>=1.0.0
mac-vendor-lookup>=0.1.12
```

## 🛠️ Installation

### Method 1: Clone and Install
```bash
git clone https://github.com/yourusername/network-analyzer-pro.git
cd network-analyzer-pro
pip install -r requirements.txt
python src/main.py
```

### Method 2: Direct Download
1. Download the latest release from the [Releases](https://github.com/yourusername/network-analyzer-pro/releases) page
2. Extract the archive
3. Run the installation script:
   ```bash
   cd network-analyzer-pro
   python scripts/install.py
   ```

### Method 3: Development Setup
```bash
git clone https://github.com/yourusername/network-analyzer-pro.git
cd network-analyzer-pro
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/macOS
pip install -r requirements-dev.txt
python src/main.py
```

## 🎯 Quick Start

1. **Launch the application**:
   ```bash
   python src/main.py
   ```

2. **Basic Network Scan**:
   - The application automatically starts scanning your network
   - View real-time network information in the main dashboard
   - Monitor connected devices in the device list

3. **Run Speed Test**:
   - Click the "Speed Test" button in the main interface
   - Wait for download/upload speed measurements

4. **Generate Reports**:
   - Go to `Analysis > Generate PDF Report`
   - Choose save location for comprehensive network report

## 📖 User Guide

### Main Interface

#### Network Status Panel
- **SSID**: Current WiFi network name
- **Signal Strength**: Real-time signal measurement in dBm
- **Channel**: WiFi channel information
- **IP/Gateway**: Network addressing details
- **Security**: Authentication method (WPA2, WPA3, etc.)

#### Service Latency Monitor
Real-time ping measurements to popular services:
- Google (google.com)
- Facebook (facebook.com)
- YouTube (youtube.com)
- Cloudflare DNS (1.1.1.1)
- Instagram (instagram.com)
- X/Twitter (x.com)
- Local Gateway

#### Connected Devices
- **IP Address**: Device network address
- **MAC Address**: Hardware identifier
- **Device Name**: Identified device name or vendor

#### Network Tables
- **Routing Table**: System routing information
- **ARP Table**: Address Resolution Protocol entries
- **Interface Table**: Network interface details

### Advanced Features

#### Deep Packet Inspection
Access via `Analysis > Deep Packet Inspection`:
- Real-time packet capture and analysis
- Protocol filtering (TCP, UDP, ICMP, ARP)
- Source/destination tracking
- Packet size and timing information

#### Channel Congestion Analysis
Access via `Analysis > Channel Congestion`:
- WiFi channel usage statistics
- Hidden network detection
- Optimization recommendations

#### Traffic Logging
Access via `Analysis > Traffic Logs`:
- Historical network usage data
- Bytes sent/received tracking
- Timestamp-based analysis

## 🔧 Configuration

### Application Settings
Configuration files are located in the `config/` directory:

- `config/app_config.json`: Main application settings
- `config/network_config.json`: Network scanning parameters
- `config/ui_config.json`: User interface preferences

### Logging Configuration
Logs are stored in the `logs/` directory:
- `logs/application.log`: General application logs
- `logs/network.log`: Network-specific events
- `logs/error.log`: Error and exception logs

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Run specific test categories:
```bash
# Unit tests
python -m pytest tests/unit/

# Integration tests
python -m pytest tests/integration/

# GUI tests
python -m pytest tests/gui/
```

## 📊 Data Storage

### Traffic Logs
- **Location**: `data/traffic_log.csv`
- **Format**: CSV with timestamp, bytes_sent, bytes_recv
- **Retention**: Configurable (default: 30 days)

### Application Data
- **Configuration**: `config/` directory
- **Logs**: `logs/` directory
- **Temporary files**: System temp directory

## 🔒 Security Considerations

### Permissions Required
- **Network Access**: Required for scanning and monitoring
- **Administrative Rights**: May be needed for packet capture
- **Firewall**: Ensure application is allowed through firewall

### Privacy
- **Local Processing**: All analysis performed locally
- **No Data Transmission**: No personal data sent to external servers
- **Secure Storage**: Configuration and logs stored locally

## 🐛 Troubleshooting

### Common Issues

#### "Permission Denied" Errors
- Run as administrator on Windows
- Use `sudo` on Linux/macOS for packet capture features

#### Missing Dependencies
```bash
pip install --upgrade -r requirements.txt
```

#### Speed Test Not Working
- Ensure `fast-cli` is installed globally:
  ```bash
  npm install -g fast-cli
  ```

#### DPI Feature Unavailable
- Install Scapy with proper permissions:
  ```bash
  pip install scapy
  ```

### Debug Mode
Enable debug logging by setting environment variable:
```bash
set DEBUG=1  # Windows
export DEBUG=1  # Linux/macOS
python src/main.py
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings for all functions and classes
- Maintain test coverage above 80%

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Scapy**: For packet capture and analysis
- **Matplotlib**: For real-time graphing
- **ReportLab**: For PDF report generation
- **Tkinter**: For the GUI framework
- **Community Contributors**: For bug reports and feature requests

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/network-analyzer-pro/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/network-analyzer-pro/discussions)
- **Email**: support@networkanalyzerpro.com

## 🗺️ Roadmap

### Version 2.0 (Planned)
- [ ] Web-based dashboard
- [ ] Mobile app companion
- [ ] Advanced threat detection
- [ ] Network topology mapping
- [ ] Multi-language support

### Version 1.5 (In Progress)
- [ ] Enhanced DPI capabilities
- [ ] Custom alert system
- [ ] Export to multiple formats
- [ ] Improved device identification

---

**Made with ❤️ by the Network Analyzer Pro Team**