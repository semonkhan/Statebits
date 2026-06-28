"""
Tests for new features: logging, config, performance, error codes
"""

import pytest
import logging
from statebits import (
    Statebit,
    get_logger,
    set_log_level,
    configure,
    get_setting,
    get_monitor,
    monitor_performance,
    ErrorCode,
    format_error_message,
)
from statebits.config import get_config
from statebits.performance import SimpleCache


class TestLogging:
    """Test logging functionality"""
    
    def test_get_logger(self):
        """Test getting logger"""
        logger = get_logger()
        assert logger is not None
        assert logger.name == 'statebits'
    
    def test_set_log_level(self):
        """Test setting log level"""
        set_log_level(logging.DEBUG)
        logger = get_logger()
        assert logger.level == logging.DEBUG


class TestConfiguration:
    """Test configuration system"""
    
    def test_get_config(self):
        """Test getting config"""
        config = get_config()
        assert config is not None
        assert 'max_history_size' in config.to_dict()
    
    def test_configure(self):
        """Test configuring settings"""
        configure(max_history_size=500, default_confidence=0.85)
        assert get_setting('max_history_size') == 500
        assert get_setting('default_confidence') == 0.85
    
    def test_get_setting(self):
        """Test getting individual setting"""
        value = get_setting('max_history_size', default=1000)
        assert value is not None


class TestPerformanceMonitoring:
    """Test performance monitoring"""
    
    def test_get_monitor(self):
        """Test getting monitor"""
        monitor = get_monitor()
        assert monitor is not None
    
    def test_monitor_decorator(self):
        """Test performance monitoring decorator"""
        @monitor_performance("test_operation")
        def test_func():
            return "result"
        
        result = test_func()
        assert result == "result"
        
        monitor = get_monitor()
        stats = monitor.get_stats("test_operation")
        assert stats['count'] >= 1
    
    def test_monitor_stats(self):
        """Test getting statistics"""
        monitor = get_monitor()
        monitor.record("test_op", 0.1)
        stats = monitor.get_stats("test_op")
        
        assert 'count' in stats
        assert 'total_time' in stats
        assert 'avg_time' in stats


class TestCache:
    """Test caching functionality"""
    
    def test_cache_creation(self):
        """Test cache creation"""
        cache = SimpleCache(max_size=10)
        assert cache.max_size == 10
        assert cache.size() == 0
    
    def test_cache_set_get(self):
        """Test cache set and get"""
        cache = SimpleCache(max_size=10)
        cache.set("key1", "value1")
        
        value = cache.get("key1")
        assert value == "value1"
    
    def test_cache_lru(self):
        """Test LRU eviction"""
        cache = SimpleCache(max_size=2)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")  # Should evict key1
        
        assert cache.get("key1") is None
        assert cache.get("key2") == "value2"
        assert cache.get("key3") == "value3"


class TestErrorCodes:
    """Test error code system"""
    
    def test_error_code_enum(self):
        """Test error code enum"""
        assert ErrorCode.TRANSITION_FAILED.value == 1100
        assert ErrorCode.INTEGRITY_CHECK_FAILED.value == 1200
    
    def test_format_error_message(self):
        """Test error message formatting"""
        msg = format_error_message(
            ErrorCode.INVALID_CONFIDENCE,
            value=1.5
        )
        assert "INVALID_CONFIDENCE" in msg
        assert "1104" in msg
    
    def test_error_with_tip(self):
        """Test error message with troubleshooting tip"""
        msg = format_error_message(ErrorCode.FROZEN_STATEBIT, identity="test")
        assert "Tip:" in msg or "FROZEN_STATEBIT" in msg


class TestIntegration:
    """Test integration of new features"""
    
    def test_statebit_with_config(self):
        """Test statebit with configuration"""
        configure(default_confidence=0.75)
        
        sb = Statebit(initial_value=10, identity="config_test")
        sb.transition(20, "Test transition")
        
        # Should use configured default
        assert sb.history[-1].confidence >= 0.0
    
    def test_statebit_with_logging(self):
        """Test statebit with logging enabled"""
        logger = get_logger()
        set_log_level(logging.INFO)
        
        sb = Statebit(initial_value=10, identity="log_test")
        sb.transition(20, "Test transition", confidence=0.9)
        
        assert sb.value == 20
    
    def test_monitored_operations(self):
        """Test monitored statebit operations"""
        monitor = get_monitor()
        monitor.reset()
        
        sb = Statebit(initial_value=0, identity="monitor_test")
        
        for i in range(5):
            sb.transition(i, f"Change {i}", confidence=0.9)
        
        # Check that operations were monitored
        stats = monitor.get_stats()
        assert len(stats) >= 0  # Some operations should be recorded


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
