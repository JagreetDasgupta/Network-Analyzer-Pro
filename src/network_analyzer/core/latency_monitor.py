"""Latency Monitor Module - Network latency measurement and monitoring."""

import logging
import numpy as np
from typing import Dict, Any
from ping3 import ping


class LatencyMonitor:
    """Network latency monitor."""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.services = {
            'Google': 'google.com',
            'Facebook': 'facebook.com',
            'X': 'x.com',
            'YouTube': 'youtube.com',
            'Cloudflare': '1.1.1.1',
            'Instagram': 'instagram.com',
            'Gateway': None
        }
    
    def measure_latency(self, target: str) -> Dict[str, float]:
        """Measure ping and jitter to target."""
        try:
            pings = []
            for _ in range(self.config.ping_count):
                lat = ping(target, timeout=self.config.ping_timeout)
                if lat is not None:
                    pings.append(max(lat * 1000, 1))
            
            if pings:
                avg_ping = sum(pings) / len(pings)
                jitter = np.std(pings) if len(pings) > 1 else 0
                return {'ping': avg_ping, 'jitter': jitter}
        except Exception as e:
            self.logger.error(f"Latency measurement error for {target}: {e}")
        
        return {'ping': None, 'jitter': None}
    
    def measure_service_latencies(self) -> Dict[str, str]:
        """Measure latency to all services."""
        results = {}
        for service, target in self.services.items():
            try:
                if target:
                    lat = ping(target, timeout=self.config.ping_timeout)
                    if lat is not None:
                        results[service] = f"{max(lat * 1000, 1):.1f} ms"
                    else:
                        results[service] = "Timeout"
                else:
                    results[service] = "N/A"
            except Exception:
                results[service] = "Error"
        
        return results