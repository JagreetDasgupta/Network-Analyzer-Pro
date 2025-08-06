"""Device Scanner Module - Network device discovery and identification."""

import logging
import time
import platform
from typing import List, Dict, Any

try:
    import who_is_on_my_wifi
    from mac_vendor_lookup import MacLookup
    mac_lookup = MacLookup()
except ImportError:
    who_is_on_my_wifi = None
    mac_lookup = None

if platform.system() == "Windows":
    try:
        import pythoncom
    except ImportError:
        pythoncom = None


class DeviceScanner:
    """Network device scanner and identifier."""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.devices_cache = []
    
    def scan_devices(self) -> List[Dict[str, Any]]:
        """Scan network for connected devices."""
        if platform.system() == "Windows" and pythoncom:
            pythoncom.CoInitialize()
        
        try:
            if who_is_on_my_wifi:
                devices = who_is_on_my_wifi.who(10)
                processed_devices = []
                
                for device in devices:
                    if len(device) >= 6:
                        processed_devices.append({
                            'ip': device[1],
                            'mac': device[3],
                            'name': self._identify_device(device[3], device[5])
                        })
                
                self.devices_cache = processed_devices
                return processed_devices
            else:
                self.logger.warning("who_is_on_my_wifi not available")
                return []
                
        except Exception as e:
            self.logger.error(f"Device scan error: {e}")
            return self.devices_cache
    
    def _identify_device(self, mac: str, device_name: str) -> str:
        """Identify device from MAC address and name."""
        if device_name and device_name.lower() != "unknown":
            return device_name
        
        if mac_lookup:
            try:
                return mac_lookup.lookup(mac)
            except Exception:
                pass
        
        return "Unknown Device"