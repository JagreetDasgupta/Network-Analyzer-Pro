"""
Tests for configuration management module.
"""

import pytest
import json
import tempfile
from pathlib import Path

from network_analyzer.utils.config import (
    Config, NetworkConfig, UIConfig, LoggingConfig,
    load_config, save_config
)


class TestNetworkConfig:
    """Test NetworkConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = NetworkConfig()
        assert config.scan_interval == 1
        assert config.device_scan_interval == 10
        assert config.traffic_log_interval == 10
        assert config.ping_timeout == 1
        assert config.ping_count == 5
        assert config.max_signal_history == 30
    
    def test_custom_values(self):
        """Test custom configuration values."""
        config = NetworkConfig(
            scan_interval=2,
            device_scan_interval=15,
            ping_timeout=2
        )
        assert config.scan_interval == 2
        assert config.device_scan_interval == 15
        assert config.ping_timeout == 2
        # Defaults should still apply
        assert config.traffic_log_interval == 10


class TestUIConfig:
    """Test UIConfig dataclass."""
    
    def test_default_values(self):
        """Test default UI configuration values."""
        config = UIConfig()
        assert config.window_title == "Network Analyzer Pro"
        assert config.window_width == 1200
        assert config.window_height == 800
        assert config.update_interval == 200
        assert config.graph_update_interval == 1000


class TestLoggingConfig:
    """Test LoggingConfig dataclass."""
    
    def test_default_values(self):
        """Test default logging configuration values."""
        config = LoggingConfig()
        assert config.level == "INFO"
        assert config.file_path == "logs/application.log"
        assert config.max_file_size == 10485760
        assert config.backup_count == 5
        assert "%(asctime)s" in config.format


class TestConfig:
    """Test main Config class."""
    
    def test_default_config(self):
        """Test default configuration creation."""
        config = Config(
            network=NetworkConfig(),
            ui=UIConfig(),
            logging=LoggingConfig()
        )
        assert isinstance(config.network, NetworkConfig)
        assert isinstance(config.ui, UIConfig)
        assert isinstance(config.logging, LoggingConfig)
        assert config.data_dir == "data"
        assert config.assets_dir == "assets"
    
    def test_from_dict(self):
        """Test creating Config from dictionary."""
        data = {
            "network": {
                "scan_interval": 2,
                "device_scan_interval": 15
            },
            "ui": {
                "window_width": 1400,
                "window_height": 900
            },
            "logging": {
                "level": "DEBUG"
            },
            "data_dir": "custom_data",
            "assets_dir": "custom_assets"
        }
        
        config = Config.from_dict(data)
        assert config.network.scan_interval == 2
        assert config.network.device_scan_interval == 15
        assert config.ui.window_width == 1400
        assert config.ui.window_height == 900
        assert config.logging.level == "DEBUG"
        assert config.data_dir == "custom_data"
        assert config.assets_dir == "custom_assets"
    
    def test_to_dict(self):
        """Test converting Config to dictionary."""
        config = Config(
            network=NetworkConfig(scan_interval=2),
            ui=UIConfig(window_width=1400),
            logging=LoggingConfig(level="DEBUG"),
            data_dir="custom_data"
        )
        
        data = config.to_dict()
        assert data["network"]["scan_interval"] == 2
        assert data["ui"]["window_width"] == 1400
        assert data["logging"]["level"] == "DEBUG"
        assert data["data_dir"] == "custom_data"


class TestConfigFileOperations:
    """Test configuration file loading and saving."""
    
    def test_load_config_file_exists(self):
        """Test loading configuration from existing file."""
        config_data = {
            "network": {"scan_interval": 3},
            "ui": {"window_width": 1600},
            "logging": {"level": "WARNING"}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = Path(f.name)
        
        try:
            config = load_config(config_path)
            assert config.network.scan_interval == 3
            assert config.ui.window_width == 1600
            assert config.logging.level == "WARNING"
        finally:
            config_path.unlink()
    
    def test_load_config_file_not_exists(self):
        """Test loading configuration when file doesn't exist."""
        non_existent_path = Path("non_existent_config.json")
        config = load_config(non_existent_path)
        
        # Should return default configuration
        assert isinstance(config, Config)
        assert config.network.scan_interval == 1  # Default value
    
    def test_save_config(self):
        """Test saving configuration to file."""
        config = Config(
            network=NetworkConfig(scan_interval=5),
            ui=UIConfig(window_width=1800),
            logging=LoggingConfig(level="ERROR")
        )
        
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            config_path = Path(f.name)
        
        try:
            # Save configuration
            result = save_config(config, config_path)
            assert result is True
            
            # Verify file was created and contains correct data
            assert config_path.exists()
            
            with open(config_path, 'r') as f:
                saved_data = json.load(f)
            
            assert saved_data["network"]["scan_interval"] == 5
            assert saved_data["ui"]["window_width"] == 1800
            assert saved_data["logging"]["level"] == "ERROR"
            
        finally:
            if config_path.exists():
                config_path.unlink()
    
    def test_load_invalid_json(self):
        """Test loading configuration from invalid JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("invalid json content")
            config_path = Path(f.name)
        
        try:
            config = load_config(config_path)
            # Should return default configuration on error
            assert isinstance(config, Config)
            assert config.network.scan_interval == 1  # Default value
        finally:
            config_path.unlink()


if __name__ == "__main__":
    pytest.main([__file__])