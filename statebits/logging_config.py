"""
Logging configuration for Statebits framework
"""

import logging
import sys
from typing import Optional


class StatebitsLogger:
    """Centralized logging for Statebits"""
    
    _instance: Optional['StatebitsLogger'] = None
    _initialized: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.logger = logging.getLogger('statebits')
            self.logger.setLevel(logging.INFO)
            
            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            
            # Formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            
            # Add handler if not already added
            if not self.logger.handlers:
                self.logger.addHandler(console_handler)
            
            self._initialized = True
    
    def set_level(self, level: int):
        """Set logging level"""
        self.logger.setLevel(level)
        for handler in self.logger.handlers:
            handler.setLevel(level)
    
    def add_file_handler(self, filepath: str, level: int = logging.DEBUG):
        """Add file handler for logging to file"""
        file_handler = logging.FileHandler(filepath)
        file_handler.setLevel(level)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def get_logger(self) -> logging.Logger:
        """Get the logger instance"""
        return self.logger


# Global logger instance
_logger_instance = StatebitsLogger()


def get_logger() -> logging.Logger:
    """Get the global Statebits logger"""
    return _logger_instance.get_logger()


def set_log_level(level: int):
    """Set global log level"""
    _logger_instance.set_level(level)


def add_file_logging(filepath: str, level: int = logging.DEBUG):
    """Enable logging to file"""
    _logger_instance.add_file_handler(filepath, level)
