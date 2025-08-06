"""
Configuration Management

This module handles loading and managing application configuration.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class NetworkConfig:
    """Network monitoring configuration."""
    scan_interval: int = 1
    device_scan_interval: int = 10
    traffic_log_interval: int = 10
    ping_timeout: int = 1
    ping_count: int = 5
    max_signal_history: int = 30


@dataclass
class UIConfig:
    """User interface configuration."""
    window_title: str = "Network Analyzer Pro"
    window_width: int = 1200
    window_height: int = 800
    update_interval: int = 200
    graph_update_interval: int = 1000


@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    file_path: str = "logs/application.log"
    max_file_size: int = 10485760  # 10MB
    backup_count: int = 5
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


@dataclass
class Config:
    """Main application configuration."""
    network: NetworkConfig
    ui: UIConfig
    logging: LoggingConfig
    data_dir: str = "data"
    assets_dir: str = "assets"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Config':
        """Create Config instance from dictionary."""
        return cls(
            network=NetworkConfig(**data.get('network', {})),
            ui=UIConfig(**data.get('ui', {})),
            logging=LoggingConfig(**data.get('logging', {})),
            data_dir=data.get('data_dir', 'data'),
            assets_dir=data.get('assets_dir', 'assets')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Config instance to dictionary."""
        return asdict(self)


def load_config(config_path: Optional[Path] = None) -> Config:
    """
    Load application configuration from file.
    
    Args:
        config_path: Path to configuration file. If None, uses default location.
        
    Returns:
        Config: Application configuration object
    """
    logger = logging.getLogger(__name__)
    
    if config_path is None:
        # Try to find config file relative to this module
        current_dir = Path(__file__).parent.parent.parent.parent
        config_path = current_dir / "config" / "app_config.json"
    
    try:
        if config_path.exists():
            with open(config_path, 'r') as f:
                config_data = json.load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return Config.from_dict(config_data)
        else:
            logger.warning(f"Configuration file not found at {config_path}, using defaults")
            return Config(
                network=NetworkConfig(),
                ui=UIConfig(),
                logging=LoggingConfig()
            )
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        logger.info("Using default configuration")
        return Config(
            network=NetworkConfig(),
            ui=UIConfig(),
            logging=LoggingConfig()
        )


def save_config(config: Config, config_path: Optional[Path] = None) -> bool:
    """
    Save application configuration to file.
    
    Args:
        config: Configuration object to save
        config_path: Path to save configuration file
        
    Returns:
        bool: True if successful, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    if config_path is None:
        current_dir = Path(__file__).parent.parent.parent.parent
        config_path = current_dir / "config" / "app_config.json"
    
    try:
        # Ensure config directory exists
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w') as f:
            json.dump(config.to_dict(), f, indent=2)
        
        logger.info(f"Configuration saved to {config_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving configuration: {e}")
        return False