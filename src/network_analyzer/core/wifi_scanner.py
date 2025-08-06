"""
WiFi Scanner Module

This module handles WiFi network scanning and information gathering.
"""

import logging
import subprocess
import re
import platform
import requests
import netifaces
from typing import Dict, List, Any, Optional


class WiFiScanner:
    """WiFi network scanner and information gatherer."""
    
    def __init__(self, config):
        """
        Initialize WiFi scanner.
        
        Args:
            config: Network configuration object
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.system = platform.system()
    
    def scan_current_network(self) -> Dict[str, Any]:
        """
        Scan current WiFi network and return information.
        
        Returns:
            Dict containing network information
        """
        try:
            if self.system == "Windows":
                return self._scan_windows()
            else:
                return self._scan_unix()
        except Exception as e:
            self.logger.error(f"WiFi scan error: {e}", exc_info=True)
            return {}
    
    def _scan_windows(self) -> Dict[str, Any]:
        """Scan WiFi on Windows systems."""
        try:
            result = subprocess.check_output(
                "netsh wlan show interfaces", 
                shell=True,
                stderr=subprocess.STDOUT, 
                universal_newlines=True
            )
            
            # Extract information using regex
            ssid_match = re.search(r"SSID\\s*:\\s*(.+?)\\s*\\r?\\n", result)
            signal_match = re.search(r"Signal\\s*:\\s*(\\d+)%", result)
            channel_match = re.search(r"Channel\\s*:\\s*(\\d+)", result)
            radio_match = re.search(r"Radio type\\s*:\\s*(.+?)\\s*\\r?\\n", result)
            auth_match = re.search(r"Authentication\\s*:\\s*(.+?)\\s*\\r?\\n", result)
            mac_match = re.search(r"Physical address\\s*:\\s*(.+?)\\s*\\r?\\n", result)
            
            if not all([ssid_match, signal_match, channel_match]):
                return {}
            
            ssid = ssid_match.group(1).strip()
            percent_signal = int(signal_match.group(1))
            channel = int(channel_match.group(1))
            radio_type = radio_match.group(1) if radio_match else "Unknown"
            auth = auth_match.group(1) if auth_match else "Unknown"
            host_mac = mac_match.group(1) if mac_match else "Unknown"
            
            # Get network information
            gateways = netifaces.gateways()
            default_gateway = gateways.get('default', {}).get(netifaces.AF_INET)
            
            if not default_gateway:
                return {}
            
            gateway_ip = default_gateway[0]
            interface = default_gateway[1]
            
            # Get IP and netmask
            try:
                interface_info = netifaces.ifaddresses(interface)[netifaces.AF_INET][0]
                ip_address = interface_info['addr']
                netmask = interface_info['netmask']
            except (KeyError, IndexError):
                ip_address = "Unknown"
                netmask = "Unknown"
            
            # Convert signal percentage to dBm (approximate)
            signal_dbm = (percent_signal * 0.5) - 100
            
            # Determine band and WiFi standard
            band = "5 GHz" if channel > 14 else "2.4 GHz"
            wifi_standard = self._detect_wifi_standard(radio_type)
            
            # Get router MAC
            router_mac = self._get_router_mac(gateway_ip)
            
            return {
                'ssid': ssid,
                'signal': signal_dbm,
                'channel': channel,
                'ip': ip_address,
                'gateway': gateway_ip,
                'netmask': netmask,
                'wifi_version': radio_type,
                'wifi_standard': wifi_standard,
                'security': auth,
                'band': band,
                'host_name': platform.node(),
                'host_mac': host_mac,
                'router_mac': router_mac
            }
            
        except Exception as e:
            self.logger.error(f"Windows WiFi scan error: {e}")
            return {}
    
    def _scan_unix(self) -> Dict[str, Any]:
        """Scan WiFi on Unix-like systems."""
        # Placeholder for Unix implementation
        self.logger.warning("Unix WiFi scanning not fully implemented")
        return {}
    
    def _detect_wifi_standard(self, radio_type: str) -> str:
        """
        Detect WiFi standard from radio type.
        
        Args:
            radio_type: Radio type string from system
            
        Returns:
            WiFi standard name
        """
        wifi_standards = {
            '802.11ax 6ghz': 'Wi-Fi 6E',
            '802.11ax': 'Wi-Fi 6',
            '802.11ac': 'Wi-Fi 5',
            '802.11n': 'Wi-Fi 4',
            '802.11g': 'Wi-Fi 3',
            '802.11b': 'Wi-Fi 1',
            '802.11a': 'Wi-Fi 2',
            '802.11be': 'Wi-Fi 7'
        }
        
        radio_lower = radio_type.lower()
        for protocol in sorted(wifi_standards.keys(), key=len, reverse=True):
            if radio_lower.startswith(protocol):
                return wifi_standards[protocol]
        
        return "Unknown"
    
    def _get_router_mac(self, gateway_ip: str) -> str:
        """
        Get router MAC address from ARP table.
        
        Args:
            gateway_ip: Gateway IP address
            
        Returns:
            Router MAC address
        """
        try:
            if self.system == "Windows":
                arp_result = subprocess.check_output(
                    f"arp -a {gateway_ip}", 
                    shell=True,
                    stderr=subprocess.STDOUT, 
                    universal_newlines=True
                )
                mac_match = re.search(r"([0-9A-Fa-f]{2}(?:-[0-9A-Fa-f]{2}){5})", arp_result)
                return mac_match.group(0) if mac_match else "Unknown"
            else:
                # Unix implementation
                arp_result = subprocess.check_output(
                    f"arp -n {gateway_ip}", 
                    shell=True,
                    stderr=subprocess.STDOUT, 
                    universal_newlines=True
                )
                # Parse Unix ARP output
                parts = arp_result.split()
                if len(parts) >= 3:
                    return parts[2]
                return "Unknown"
        except Exception:
            return "Unknown"
    
    def get_location(self) -> str:
        """
        Get geographic location based on IP address.
        
        Returns:
            Location string
        """
        try:
            response = requests.get("http://ip-api.com/json", timeout=5)
            data = response.json()
            
            if data.get("status") == "success":
                city = data.get("city", "Unknown")
                region = data.get("regionName", "Unknown")
                country = data.get("country", "Unknown")
                return f"{city}, {region}, {country}"
            else:
                return "Unknown, Unknown, Unknown"
                
        except Exception as e:
            self.logger.error(f"Location lookup error: {e}")
            return f"Location Error: {e}"
    
    def get_isp(self) -> str:
        """
        Get Internet Service Provider information.
        
        Returns:
            ISP name
        """
        try:
            response = requests.get("http://ip-api.com/json", timeout=5)
            data = response.json()
            
            if data.get("status") == "success":
                return data.get("isp", "Unknown ISP")
            else:
                return "Unknown ISP"
                
        except Exception as e:
            self.logger.error(f"ISP lookup error: {e}")
            return f"ISP Error: {e}"
    
    def get_dns_servers(self) -> List[str]:
        """
        Get configured DNS servers.
        
        Returns:
            List of DNS server addresses
        """
        try:
            if self.system == 'Windows':
                output = subprocess.check_output("ipconfig /all", universal_newlines=True)
                return re.findall(r"DNS Servers[^:]*:\\s*(\\d+\\.\\d+\\.\\d+\\.\\d+)", output)
            else:
                with open('/etc/resolv.conf') as f:
                    return re.findall(r'nameserver\\s+(\\S+)', f.read())
        except Exception as e:
            self.logger.error(f"DNS lookup error: {e}")
            return []