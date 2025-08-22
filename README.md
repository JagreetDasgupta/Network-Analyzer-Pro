# Network Analyzer Pro

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com/yourusername/network-analyzer-pro/actions)

---

> **A professional, modular, and extensible network monitoring and analysis suite for Windows, Linux, and macOS.**

Network Analyzer Pro provides real-time diagnostics, device discovery, traffic monitoring, deep packet inspection, and advanced reporting—all in a modern, user-friendly interface.

---

## 📦 Project Structure

```text
Network-Analyzer-Pro/
├── assets/              # Logos and images
├── config/              # App configuration files
├── data/                # Traffic logs and data
├── docs/                # Documentation
├── logs/                # Application logs
├── scripts/             # Utility scripts
├── src/                 # Source code
│   └── network_analyzer/
│       ├── core/        # Core monitoring modules
│       ├── gui/         # GUI components
│       └── utils/       # Utility modules
├── tests/               # Test suite
├── README.md            # Project overview
├── requirements.txt     # Production dependencies
├── requirements-dev.txt # Dev dependencies
├── setup.py             # Package setup
└── ...
```

---

## 🏗️ Architecture

```mermaid
graph TD;
  MainApp["Main Application (Tkinter GUI)"] --> Core["Core Modules"]
  Core --> DeviceScanner["Device Scanner"]
  Core --> LatencyMonitor["Latency Monitor"]
  Core --> NetworkMonitor["Network Monitor"]
  Core --> TrafficLogger["Traffic Logger"]
  Core --> WiFiScanner["WiFi Scanner"]
  MainApp --> GUI["GUI Components"]
  MainApp --> Utils["Utility Modules"]
  MainApp --> Config["Configuration"]
  MainApp --> Logger["Logging"]
  MainApp --> Reports["PDF/CSV Reports"]
```

---

## 🚀 Features

### Core Network Analysis
- **Real-time WiFi monitoring** (signal, channel, security)
- **Device discovery** (IP, MAC, vendor, hostname)
- **Latency measurement** (Google, Facebook, YouTube, etc.)
- **Channel congestion analysis** (WiFi optimization)
- **Deep Packet Inspection (DPI)** (protocol filtering, source/destination, packet size)
- **Traffic logging** (CSV, historical analysis)

### Advanced Diagnostics
- **Routing/ARP/interface tables**
- **Speed testing** (download/upload)
- **Geolocation & ISP detection**
- **PDF report generation**
- **Real-time graphs** (signal, latency, traffic)

### Security & Privacy
- **Local-only processing** (no data leaves your device)
- **Configurable permissions** (admin rights for packet capture)
- **Secure log and config storage**

---

## 🖥️ Screenshots

> _Add screenshots or GIFs of the main dashboard, device list, and reports here._

---

## 📋 Requirements

- **OS**: Windows 10/11 (primary), Linux/macOS (limited)
- **Python**: 3.8+
- **RAM**: 512MB+
- **Network**: Active connection

### Python Dependencies
See `requirements.txt` and `requirements-dev.txt` for full details.

---

## 🛠️ Installation

### 1. Clone and Install
```bash
git clone https://github.com/yourusername/network-analyzer-pro.git
cd network-analyzer-pro
pip install -r requirements.txt
python src/main.py
```

### 2. Direct Download
1. Download the latest release from [Releases](https://github.com/yourusername/network-analyzer-pro/releases)
2. Extract the archive
3. Run:
   ```bash
   python scripts/install.py
   ```

### 3. Development Setup
```bash
git clone https://github.com/yourusername/network-analyzer-pro.git
cd network-analyzer-pro
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/macOS
pip install -r requirements-dev.txt
python src/main.py
```

---

## 🎯 Quick Start

1. **Launch the application**:
   ```bash
   python src/main.py
   ```
2. **Network scan**: View real-time info in the dashboard
3. **Speed test**: Click "Speed Test" in the GUI
4. **Generate reports**: `Analysis > Generate PDF Report`

---

## 📖 User Guide

See [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) for a full walkthrough.

### Main Interface
- **Network Status**: SSID, signal, channel, IP, security
- **Latency Monitor**: Real-time ping to major services
- **Connected Devices**: IP, MAC, vendor, hostname
- **Network Tables**: Routing, ARP, interfaces

### Advanced Features
- **DPI**: `Analysis > Deep Packet Inspection`
- **Channel Congestion**: `Analysis > Channel Congestion`
- **Traffic Logs**: `Analysis > Traffic Logs`

---

## 🔧 Configuration

- All config files in `config/` (see `app_config.json`, `network_config.json`, `ui_config.json`)
- Logs in `logs/` (application, network, error)

---

## 🧪 Testing

- Run all tests:
  ```bash
  python -m pytest tests/
  ```
- Add new tests in `tests/` (unit, integration, GUI)

---

## 📊 Data Storage

- **Traffic logs**: `data/traffic_log.csv` (timestamp, bytes sent/recv)
- **Retention**: Configurable (default: 30 days)
- **Config**: `config/`
- **Logs**: `logs/`

---

## 🔒 Security Considerations

- **Permissions**: Admin rights may be needed for packet capture
- **Firewall**: Allow app through firewall
- **Privacy**: No data leaves your device

---

## 🐛 Troubleshooting

- **Permission Denied**: Run as admin (Windows) or with `sudo` (Linux/macOS)
- **Missing dependencies**:
  ```bash
  pip install --upgrade -r requirements.txt
  ```
- **Speed test not working**: Install `fast-cli` globally
  ```bash
  npm install -g fast-cli
  ```
- **DPI unavailable**: Install Scapy
  ```bash
  pip install scapy
  ```
- **Debug mode**:
  ```bash
  set DEBUG=1  # Windows
  export DEBUG=1  # Linux/macOS
  python src/main.py
  ```

---

## 🤝 Contributing

We welcome contributions! See [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md).

### Development Workflow
1. Fork the repo
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request

### Code Style
- PEP 8, type hints, docstrings
- >80% test coverage

---

## 📄 License

MIT License. See [`LICENSE`](LICENSE).

---

## 🙏 Acknowledgments

- **Scapy**: Packet capture/analysis
- **Matplotlib**: Graphing
- **ReportLab**: PDF reports
- **Tkinter**: GUI
- **Community contributors**

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/network-analyzer-pro/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/network-analyzer-pro/discussions)
- **Email**: support@networkanalyzerpro.com

---

## 🗺️ Roadmap

### Version 2.0 (Planned)
- Web dashboard
- Mobile app
- Threat detection
- Topology mapping
- Multi-language support

### Version 1.5 (In Progress)
- Enhanced DPI
- Custom alerts
- Multi-format export
- Improved device ID

---

**Made with ❤️ by the Network Analyzer Pro Team**