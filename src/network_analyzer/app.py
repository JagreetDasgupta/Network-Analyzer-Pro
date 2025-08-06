"""
Main Application Class

This module contains the main application class that orchestrates all
components of the Network Analyzer Pro.
"""

import tkinter as tk
import logging
from typing import Dict, Any

from .gui.main_window import MainWindow
from .core.network_monitor import NetworkMonitor
from .utils.config import Config


class NetworkAnalyzerApp:
    """Main application class for Network Analyzer Pro."""
    
    def __init__(self, config: Config):
        """
        Initialize the Network Analyzer Pro application.
        
        Args:
            config: Application configuration object
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize core components
        self.network_monitor = NetworkMonitor(config)
        
        # Initialize GUI
        self.root = tk.Tk()
        self.main_window = MainWindow(self.root, self.network_monitor, config)
        
        self.logger.info("Network Analyzer Pro initialized successfully")
    
    def run(self):
        """Start the application main loop."""
        try:
            self.logger.info("Starting application main loop")
            self.main_window.show()
            self.root.mainloop()
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}", exc_info=True)
            raise
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources before application exit."""
        self.logger.info("Cleaning up application resources")
        try:
            if hasattr(self, 'network_monitor'):
                self.network_monitor.stop()
            if hasattr(self, 'root'):
                self.root.quit()
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}", exc_info=True)