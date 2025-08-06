#!/usr/bin/env python3
"""
Quick launcher for the original Network Analyzer functionality
while maintaining the new professional structure.
"""

import sys
import os
from pathlib import Path

# Add the original project to path
original_path = Path(__file__).parent.parent / "Network Project"
sys.path.insert(0, str(original_path))

# Import and run the original application
try:
    from network_monitor import WiFiAnalyzerPro
    import tkinter as tk
    
    print("Starting Network Analyzer Pro...")
    print("Using original functionality with new project structure")
    
    root = tk.Tk()
    app = WiFiAnalyzerPro(root)
    root.mainloop()
    
except ImportError as e:
    print(f"Could not import original module: {e}")
    print("Make sure the original 'Network Project' folder is available")
except Exception as e:
    print(f"Error starting application: {e}")
    input("Press Enter to exit...")