#!/usr/bin/env python3
"""
Network Analyzer Pro Launcher

This launcher runs your original network monitoring application
within the new professional project structure.
"""

import sys
import os
import tkinter as tk
from pathlib import Path

# Update the logo path in the original code to use the new assets directory
def update_logo_path():
    """Update logo path to use the new assets directory."""
    assets_dir = Path(__file__).parent / "assets" / "logos"
    return str(assets_dir)

# Patch the logo directory path
original_logo_dir = r'C:\Users\jagre\OneDrive\Desktop\Network Project\logos'
new_logo_dir = update_logo_path()

print("=" * 60)
print("    Network Analyzer Pro")
print("    Professional Network Monitoring Tool")
print("=" * 60)
print()
print("Features:")
print("✓ Real-time WiFi monitoring")
print("✓ Connected device discovery") 
print("✓ Service latency measurements")
print("✓ Deep packet inspection")
print("✓ Channel congestion analysis")
print("✓ Network traffic logging")
print("✓ PDF report generation")
print("✓ Professional project structure")
print("✓ Comprehensive documentation")
print()
print("Starting application...")
print()

# Import and modify the original code
try:
    # Read the original file
    original_file = Path(__file__).parent / "network_monitor_original.py"
    
    with open(original_file, 'r') as f:
        code = f.read()
    
    # Update the logo directory path
    code = code.replace(original_logo_dir, new_logo_dir)
    
    # Execute the modified code
    exec(code)
    
except FileNotFoundError:
    print("❌ Original network monitor file not found!")
    print("   Please ensure network_monitor_original.py exists")
    input("Press Enter to exit...")
except Exception as e:
    print(f"❌ Error starting application: {e}")
    print("\nTroubleshooting:")
    print("1. Ensure all dependencies are installed: pip install -r requirements.txt")
    print("2. Run as administrator for full functionality")
    print("3. Check that all logo files are in assets/logos/")
    input("Press Enter to exit...")