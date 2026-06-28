"""
Configuration management for Statebits framework
"""

import os
import json
from typing import Any, Dict, Optional
from pathlib import Path


class StatebitsConfig:
    """Configuration manager for Statebits"""
    
    DEFAULT_CONFIG = {
        'max_history_size': 1000,
        'auto_prune_history': True,
        'default_confidence': 0.8,
        'enable_integrity_checks': True,
        'timestamp_precision': 6,
        'enable_logging': True,
        'log_level': 'INFO',
        'log_file': None,
        'auto_save_interval': 60,
        'temporal_threshold': 0.1,
        'learning_rate': 0.1,
        'enable_observers': True,
        'thread_safe': True,
        'cache_enabled': True,
        'cache_size': 100,
    }
    
    def __init__(self):
        self.config: Dict[str, Any] = self.DEFAULT_CONFIG.copy()
        self._load_from_env()
        self._load_from_file()
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        env_prefix = 'STATEBITS_'
        for key in self.config.keys():
            env_key = env_prefix + key.upper()
            if env_key in os.environ:
                value = os.environ[env_key]
                # Try to parse as JSON, fallback to string
                try:
                    self.config[key] = json.loads(value)
                except json.JSONDecodeError:
                    self.config[key] = value
    
    def _load_from_file(self):
        """Load configuration from file"""
        config_paths = [
            Path.cwd() / '.statebitsrc',
            Path.cwd() / 'statebits.json',
            Path.home() / '.statebits' / 'config.json',
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    with open(config_path, 'r') as f:
                        file_config = json.load(f)
                        self.config.update(file_config)
                    break
                except Exception:
                    pass
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self.config[key] = value
    
    def update(self, config: Dict[str, Any]):
        """Update multiple configuration values"""
        self.config.update(config)
    
    def save_to_file(self, filepath: Optional[str] = None):
        """Save configuration to file"""
        if filepath is None:
            filepath = str(Path.cwd() / 'statebits.json')
        
        with open(filepath, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def reset(self):
        """Reset to default configuration"""
        self.config = self.DEFAULT_CONFIG.copy()
    
    def to_dict(self) -> Dict[str, Any]:
        """Get configuration as dictionary"""
        return self.config.copy()


# Global configuration instance
_config = StatebitsConfig()


def get_config() -> StatebitsConfig:
    """Get global configuration instance"""
    return _config


def configure(**kwargs):
    """Configure Statebits with keyword arguments"""
    _config.update(kwargs)


def get_setting(key: str, default: Any = None) -> Any:
    """Get a configuration setting"""
    return _config.get(key, default)


def set_setting(key: str, value: Any):
    """Set a configuration setting"""
    _config.set(key, value)
