"""Traffic Logger Module - Network traffic logging and analysis."""

import logging
import threading
import time
import os
import psutil
from datetime import datetime
from pathlib import Path


class TrafficLogger:
    """Network traffic logger."""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        self.thread = None
        
        # Setup traffic log file
        data_dir = Path(config.data_dir)
        data_dir.mkdir(exist_ok=True)
        self.log_file = data_dir / "traffic_log.csv"
        self._init_log_file()
    
    def _init_log_file(self):
        """Initialize traffic log file with headers."""
        if not self.log_file.exists():
            with open(self.log_file, "w") as f:
                f.write("timestamp,bytes_sent,bytes_recv\n")
    
    def start(self):
        """Start traffic logging."""
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._logging_loop, daemon=True)
        self.thread.start()
        self.logger.info("Traffic logging started")
    
    def stop(self):
        """Stop traffic logging."""
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        self.logger.info("Traffic logging stopped")
    
    def _logging_loop(self):
        """Main traffic logging loop."""
        while self.running:
            try:
                counters = psutil.net_io_counters()
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                line = f"{timestamp},{counters.bytes_sent},{counters.bytes_recv}\n"
                
                with open(self.log_file, "a") as f:
                    f.write(line)
                
                time.sleep(self.config.network.traffic_log_interval)
                
            except Exception as e:
                self.logger.error(f"Traffic logging error: {e}")
                time.sleep(10)
    
    def get_traffic_data(self):
        """Get recent traffic data."""
        try:
            if self.log_file.exists():
                with open(self.log_file, "r") as f:
                    return f.read()
            return "No traffic data available"
        except Exception as e:
            self.logger.error(f"Error reading traffic data: {e}")
            return f"Error reading traffic data: {e}"