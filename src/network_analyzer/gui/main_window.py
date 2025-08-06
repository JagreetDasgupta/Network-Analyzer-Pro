"""Main Window Module - Primary GUI interface."""

import tkinter as tk
from tkinter import ttk
import logging
from pathlib import Path


class MainWindow:
    """Main application window."""
    
    def __init__(self, root, network_monitor, config):
        self.root = root
        self.network_monitor = network_monitor
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        self._setup_window()
        self._create_widgets()
        self._start_updates()
    
    def _setup_window(self):
        """Setup main window properties."""
        self.root.title(self.config.ui.window_title)
        self.root.geometry(f"{self.config.ui.window_width}x{self.config.ui.window_height}")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_widgets(self):
        """Create main window widgets."""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Status label
        self.status_label = ttk.Label(
            main_frame, 
            text="Network Analyzer Pro - Starting...",
            font=('Arial', 12, 'bold')
        )
        self.status_label.pack(pady=20)
        
        # Info text
        info_text = tk.Text(main_frame, height=20, width=80)
        info_text.pack(fill='both', expand=True)
        info_text.insert('1.0', """
Network Analyzer Pro

This is the modularized version of your network monitoring application.

Features:
- Real-time WiFi monitoring
- Device discovery
- Latency measurements
- Traffic logging
- Professional architecture

The application has been restructured into a professional format with:
- Modular code organization
- Comprehensive documentation
- Configuration management
- Logging system
- Test framework

To see the full functionality, the original GUI components need to be 
integrated with this new modular structure.
        """)
        info_text.config(state='disabled')
    
    def _start_updates(self):
        """Start periodic updates."""
        self.network_monitor.start()
        self._update_display()
    
    def _update_display(self):
        """Update display with current data."""
        try:
            status = self.network_monitor.get_current_status()
            self.status_label.config(
                text=f"Connected to: {status.ssid or 'Unknown Network'}"
            )
        except Exception as e:
            self.logger.error(f"Display update error: {e}")
        
        # Schedule next update
        self.root.after(self.config.ui.update_interval, self._update_display)
    
    def show(self):
        """Show the main window."""
        self.root.deiconify()
    
    def _on_close(self):
        """Handle window close event."""
        self.network_monitor.stop()
        self.root.quit()