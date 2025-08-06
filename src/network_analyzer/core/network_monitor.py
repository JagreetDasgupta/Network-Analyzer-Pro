"""
Network Monitor Core Module

This module provides the core network monitoring functionality including
WiFi scanning, device discovery, and network analysis.
"""

import logging
import threading
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime

from .wifi_scanner import WiFiScanner
from .device_scanner import DeviceScanner
from .latency_monitor import LatencyMonitor
from .traffic_logger import TrafficLogger
from ..utils.config import Config


@dataclass
class NetworkStatus:
    """Network status information."""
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
    
    def __post_init__(self):
        if self.dns_servers is None:
            self.dns_servers = []


class NetworkMonitor:
    """Main network monitoring class that coordinates all monitoring activities."""
    
    def __init__(self, config: Config):
        """
        Initialize the network monitor.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.wifi_scanner = WiFiScanner(config.network)
        self.device_scanner = DeviceScanner(config.network)
        self.latency_monitor = LatencyMonitor(config.network)
        self.traffic_logger = TrafficLogger(config)
        
        # Current network status
        self.current_status = NetworkStatus()
        self.connected_devices: List[Dict[str, Any]] = []
        self.service_latencies: Dict[str, str] = {}
        self.signal_history: List[float] = []
        self.timestamps: List[float] = []
        
        # Threading
        self._running = False
        self._threads: List[threading.Thread] = []
        self._lock = threading.Lock()
        
        self.logger.info("Network monitor initialized")
    
    def start(self):
        """Start all monitoring threads."""
        if self._running:
            self.logger.warning("Network monitor is already running")
            return
        
        self._running = True
        self.logger.info("Starting network monitor")
        
        # Start monitoring threads
        threads = [
            threading.Thread(target=self._wifi_monitoring_loop, daemon=True),
            threading.Thread(target=self._device_monitoring_loop, daemon=True),
            threading.Thread(target=self._latency_monitoring_loop, daemon=True),
            threading.Thread(target=self._external_info_loop, daemon=True)
        ]
        
        for thread in threads:
            thread.start()
            self._threads.append(thread)
        
        # Start traffic logger
        self.traffic_logger.start()
        
        self.logger.info("All monitoring threads started")
    
    def stop(self):
        """Stop all monitoring threads."""
        if not self._running:
            return
        
        self.logger.info("Stopping network monitor")
        self._running = False
        
        # Stop traffic logger
        self.traffic_logger.stop()
        
        # Wait for threads to finish
        for thread in self._threads:
            if thread.is_alive():
                thread.join(timeout=2.0)
        
        self._threads.clear()
        self.logger.info("Network monitor stopped")
    
    def get_current_status(self) -> NetworkStatus:
        """Get current network status."""
        with self._lock:
            return self.current_status
    
    def get_connected_devices(self) -> List[Dict[str, Any]]:
        """Get list of connected devices."""
        with self._lock:
            return self.connected_devices.copy()
    
    def get_service_latencies(self) -> Dict[str, str]:
        """Get service latency measurements."""
        with self._lock:
            return self.service_latencies.copy()
    
    def get_signal_history(self) -> tuple[List[float], List[float]]:
        """Get signal strength history and timestamps."""
        with self._lock:
            return self.signal_history.copy(), self.timestamps.copy()
    
    def _wifi_monitoring_loop(self):
        """Main WiFi monitoring loop."""
        self.logger.debug("WiFi monitoring loop started")
        
        while self._running:
            try:
                # Scan WiFi information
                wifi_info = self.wifi_scanner.scan_current_network()
                
                if wifi_info:
                    with self._lock:
                        # Update network status
                        self.current_status.ssid = wifi_info.get('ssid', '')
                        self.current_status.signal_strength = wifi_info.get('signal', 0.0)
                        self.current_status.channel = wifi_info.get('channel', 0)
                        self.current_status.ip_address = wifi_info.get('ip', '')
                        self.current_status.gateway = wifi_info.get('gateway', '')
                        self.current_status.netmask = wifi_info.get('netmask', '')
                        self.current_status.security = wifi_info.get('security', '')
                        self.current_status.wifi_standard = wifi_info.get('wifi_standard', '')
                        self.current_status.band = wifi_info.get('band', '')
                        self.current_status.host_name = wifi_info.get('host_name', '')
                        self.current_status.host_mac = wifi_info.get('host_mac', '')
                        self.current_status.router_mac = wifi_info.get('router_mac', '')
                        
                        # Update signal history
                        current_time = time.time()
                        if wifi_info.get('signal') is not None:
                            self.signal_history.append(wifi_info['signal'])
                            self.timestamps.append(current_time)
                            
                            # Keep only recent history
                            max_history = self.config.network.max_signal_history
                            if len(self.signal_history) > max_history:
                                self.signal_history = self.signal_history[-max_history:]
                                self.timestamps = self.timestamps[-max_history:]
                
                time.sleep(self.config.network.scan_interval)
                
            except Exception as e:
                self.logger.error(f"Error in WiFi monitoring loop: {e}", exc_info=True)
                time.sleep(5)  # Wait longer on error
    
    def _device_monitoring_loop(self):
        """Device discovery monitoring loop."""
        self.logger.debug("Device monitoring loop started")
        
        while self._running:
            try:
                devices = self.device_scanner.scan_devices()
                
                with self._lock:
                    self.connected_devices = devices
                
                time.sleep(self.config.network.device_scan_interval)
                
            except Exception as e:
                self.logger.error(f"Error in device monitoring loop: {e}", exc_info=True)
                time.sleep(10)  # Wait longer on error
    
    def _latency_monitoring_loop(self):
        """Latency monitoring loop."""
        self.logger.debug("Latency monitoring loop started")
        
        while self._running:
            try:
                # Measure gateway latency
                gateway = self.current_status.gateway
                if gateway:
                    gateway_latency = self.latency_monitor.measure_latency(gateway)
                    
                    with self._lock:
                        if gateway_latency:
                            self.current_status.ping = gateway_latency.get('ping', 0.0)
                            self.current_status.jitter = gateway_latency.get('jitter', 0.0)
                
                # Measure service latencies
                service_latencies = self.latency_monitor.measure_service_latencies()
                
                with self._lock:
                    self.service_latencies = service_latencies
                
                time.sleep(self.config.network.scan_interval)
                
            except Exception as e:
                self.logger.error(f"Error in latency monitoring loop: {e}", exc_info=True)
                time.sleep(5)  # Wait longer on error
    
    def _external_info_loop(self):
        """External information gathering loop (location, ISP, DNS)."""
        self.logger.debug("External info loop started")
        
        while self._running:
            try:
                # Get location information
                location = self.wifi_scanner.get_location()
                isp = self.wifi_scanner.get_isp()
                dns_servers = self.wifi_scanner.get_dns_servers()
                
                with self._lock:
                    self.current_status.location = location
                    self.current_status.isp = isp
                    self.current_status.dns_servers = dns_servers
                
                # Update less frequently for external info
                time.sleep(30)
                
            except Exception as e:
                self.logger.error(f"Error in external info loop: {e}", exc_info=True)
                time.sleep(60)  # Wait longer on error