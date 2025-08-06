#!/usr/bin/env python3
"""
Network Analyzer Pro - Main Entry Point

A comprehensive network monitoring and analysis tool providing real-time
network diagnostics, device discovery, traffic monitoring, and deep packet
inspection capabilities.

Author: Network Analyzer Pro Team
License: MIT
Version: 1.0.0
"""

import sys
import os
import logging
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from network_analyzer.app import NetworkAnalyzerApp
from network_analyzer.utils.logger import setup_logging
from network_analyzer.utils.config import load_config


def main():
    """Main entry point for Network Analyzer Pro."""
    try:
        # Setup logging
        setup_logging()
        logger = logging.getLogger(__name__)
        logger.info("Starting Network Analyzer Pro v1.0.0")
        
        # Load configuration
        config = load_config()
        logger.info("Configuration loaded successfully")
        
        # Create and run the application
        app = NetworkAnalyzerApp(config)
        app.run()
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()