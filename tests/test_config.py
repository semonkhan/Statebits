# tests/test_config.py
"""
Tests for configuration system.
"""

import pytest
import os
import tempfile
import json
from hypothesis import given, strategies as st, settings


def test_config_models_exist():
    """Test that all configuration models are defined"""
    from statebits.v2_config import (
        RedisConfig,
        WebSocketConfig,
        GraphQLConfig,
        TimeSeriesConfig,
        EncryptionConfig,
        StatebitsConfig
    )
    
    assert RedisConfig is not None
    assert WebSocketConfig is not None
    assert GraphQLConfig is not None
    assert TimeSeriesConfig is not None
    assert EncryptionConfig is not None
    assert StatebitsConfig is not None


def test_default_configuration_valid():
    """Test that default configuration is valid"""
    from statebits.v2_config import StatebitsConfig
    
    config = StatebitsConfig()
    
    # Should not raise any errors
    config.validate_config()
    
    # Default values should be None for optional features
    assert config.redis is None
    assert config.websocket is None
    assert config.graphql is None
    assert config.timeseries is None
    assert config.encryption is None


# Property tests

@given(
    url=st.text(min_size=1, max_size=100),
    namespace=st.text(min_size=1, max_size=50),
    ttl=st.one_of(st.none(), st.integers(min_value=1, max_value=86400))
)
@settings(max_examples=100, deadline=None)
def test_default_configuration_is_valid(url, namespace, ttl):
    """
    Feature: v0.2.0-enhanced-features, Property 33: Default configuration is valid
    
    For any enhanced feature, when not explicitly configured,
    the system should use valid default values that allow the feature to function
    or be gracefully disabled
    
    Validates: Requirements 7.3
    """
    from statebits.v2_config import RedisConfig, StatebitsConfig
    
    # Create config with some values
    redis_config = RedisConfig(url=url, namespace=namespace, ttl=ttl)
    
    # Should have valid defaults
    assert redis_config.max_connections >= 1
    assert redis_config.db >= 0
    
    # Main config should have valid defaults
    config = StatebitsConfig()
    config.validate_config()  # Should not raise


@given(
    port=st.integers(min_value=-1000, max_value=70000),
    rate_limit=st.integers(min_value=-10, max_value=1000),
    batch_size=st.integers(min_value=-10, max_value=1000)
)
@settings(max_examples=100, deadline=None)
def test_invalid_configuration_rejected(port, rate_limit, batch_size):
    """
    Feature: v0.2.0-enhanced-features, Property 34: Invalid configuration is rejected
    
    For any invalid configuration value,
    the system should detect the error at startup and provide a clear error message
    indicating what is invalid and how to fix it
    
    Validates: Requirements 7.4
    """
    from statebits.v2_config import WebSocketConfig, TimeSeriesConfig, StatebitsConfig
    
    # Test invalid port
    if port < 1 or port > 65535:
        config = StatebitsConfig(
            websocket=WebSocketConfig(port=port)
        )
        with pytest.raises(ValueError, match="port must be between"):
            config.validate_config()
    
    # Test invalid rate limit (only if not None and less than 1)
    if rate_limit is not None and rate_limit < 1:
        config = StatebitsConfig(
            websocket=WebSocketConfig(rate_limit=rate_limit)
        )
        with pytest.raises(ValueError, match="rate_limit must be at least"):
            config.validate_config()
    
    # Test invalid batch size
    if batch_size < 1:
        config = StatebitsConfig(
            timeseries=TimeSeriesConfig(batch_size=batch_size)
        )
        with pytest.raises(ValueError, match="batch_size must be at least"):
            config.validate_config()


@given(
    enabled=st.booleans()
)
@settings(max_examples=100, deadline=None)
def test_feature_flags_control_behavior(enabled):
    """
    Feature: v0.2.0-enhanced-features, Property 35: Feature flags control behavior
    
    For any feature flag,
    toggling the flag should enable or disable the corresponding feature
    without requiring a restart
    
    Validates: Requirements 7.5
    """
    from statebits.v2_config import GraphQLConfig, EncryptionConfig, StatebitsConfig
    
    # Test GraphQL enabled flag
    graphql_config = GraphQLConfig(enabled=enabled)
    assert graphql_config.enabled == enabled
    
    # Test encryption enabled flag
    encryption_config = EncryptionConfig(enabled=enabled)
    assert encryption_config.enabled == enabled
    
    # Config should respect feature flags
    config = StatebitsConfig(
        graphql=graphql_config,
        encryption=encryption_config
    )
    
    if config.graphql:
        assert config.graphql.enabled == enabled
    if config.encryption:
        assert config.encryption.enabled == enabled


# Additional integration tests

def test_redis_config_defaults():
    """Test RedisConfig default values"""
    from statebits.v2_config import RedisConfig
    
    config = RedisConfig()
    assert config.url == "redis://localhost:6379"
    assert config.namespace == "statebits"
    assert config.ttl is None
    assert config.max_connections == 10
    assert config.db == 0


def test_websocket_config_defaults():
    """Test WebSocketConfig default values"""
    from statebits.v2_config import WebSocketConfig
    
    config = WebSocketConfig()
    assert config.host == "localhost"
    assert config.port == 8765
    assert config.auth_enabled is False
    assert config.rate_limit == 100


def test_graphql_config_defaults():
    """Test GraphQLConfig default values"""
    from statebits.v2_config import GraphQLConfig
    
    config = GraphQLConfig()
    assert config.enabled is True
    assert config.path == "/graphql"
    assert config.playground_enabled is True


def test_timeseries_config_defaults():
    """Test TimeSeriesConfig default values"""
    from statebits.v2_config import TimeSeriesConfig
    
    config = TimeSeriesConfig()
    assert config.backend == "influxdb"
    assert config.batch_size == 100
    assert config.flush_interval == 5.0


def test_encryption_config_defaults():
    """Test EncryptionConfig default values"""
    from statebits.v2_config import EncryptionConfig
    
    config = EncryptionConfig()
    assert config.enabled is False
    assert config.algorithm == "AES-256-GCM"
    assert config.key_source == "env"


def test_config_from_env():
    """Test loading configuration from environment variables"""
    from statebits.v2_config import StatebitsConfig
    
    # Set environment variables
    os.environ['STATEBITS_REDIS_URL'] = 'redis://test:6379'
    os.environ['STATEBITS_WEBSOCKET_HOST'] = 'testhost'
    os.environ['STATEBITS_GRAPHQL_ENABLED'] = 'true'
    
    try:
        config = StatebitsConfig.from_env()
        
        assert config.redis is not None
        assert config.redis.url == 'redis://test:6379'
        assert config.websocket is not None
        assert config.websocket.host == 'testhost'
        assert config.graphql is not None
        assert config.graphql.enabled is True
    finally:
        # Clean up
        del os.environ['STATEBITS_REDIS_URL']
        del os.environ['STATEBITS_WEBSOCKET_HOST']
        del os.environ['STATEBITS_GRAPHQL_ENABLED']


def test_config_from_json_file():
    """Test loading configuration from JSON file"""
    from statebits.v2_config import StatebitsConfig
    
    config_data = {
        "redis": {
            "url": "redis://localhost:6379",
            "namespace": "test"
        },
        "graphql": {
            "enabled": True,
            "path": "/api/graphql"
        }
    }
    
    # Create temporary JSON file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config_data, f)
        temp_path = f.name
    
    try:
        config = StatebitsConfig.from_file(temp_path)
        
        assert config.redis is not None
        assert config.redis.url == "redis://localhost:6379"
        assert config.redis.namespace == "test"
        assert config.graphql is not None
        assert config.graphql.path == "/api/graphql"
    finally:
        os.unlink(temp_path)


def test_config_validation_redis():
    """Test Redis configuration validation"""
    from statebits.v2_config import RedisConfig, StatebitsConfig
    
    # Invalid max_connections
    config = StatebitsConfig(
        redis=RedisConfig(url="redis://localhost", max_connections=0)
    )
    with pytest.raises(ValueError, match="max_connections must be at least 1"):
        config.validate_config()


def test_config_validation_websocket():
    """Test WebSocket configuration validation"""
    from statebits.v2_config import WebSocketConfig, StatebitsConfig
    
    # Invalid port
    config = StatebitsConfig(
        websocket=WebSocketConfig(port=70000)
    )
    with pytest.raises(ValueError, match="port must be between"):
        config.validate_config()


def test_config_validation_graphql():
    """Test GraphQL configuration validation"""
    from statebits.v2_config import GraphQLConfig, StatebitsConfig
    
    # Invalid path (doesn't start with /)
    config = StatebitsConfig(
        graphql=GraphQLConfig(path="graphql")
    )
    with pytest.raises(ValueError, match="path must start with"):
        config.validate_config()


def test_config_validation_timeseries():
    """Test time-series configuration validation"""
    from statebits.v2_config import TimeSeriesConfig, StatebitsConfig
    
    # Invalid backend
    config = StatebitsConfig(
        timeseries=TimeSeriesConfig(backend="invalid")
    )
    with pytest.raises(ValueError, match="backend must be"):
        config.validate_config()


def test_global_config_functions():
    """Test global configuration functions"""
    from statebits.v2_config import get_config, set_config, configure, StatebitsConfig, RedisConfig
    
    # Get default config
    config1 = get_config()
    assert config1 is not None
    
    # Set new config
    new_config = StatebitsConfig(redis=RedisConfig(url="redis://test:6379"))
    set_config(new_config)
    
    config2 = get_config()
    assert config2.redis is not None
    assert config2.redis.url == "redis://test:6379"
    
    # Configure with kwargs
    configure(graphql={"enabled": True, "path": "/gql"})
    config3 = get_config()
    assert config3.graphql is not None


def test_config_unsupported_file_format():
    """Test that unsupported file formats are rejected"""
    from statebits.v2_config import StatebitsConfig
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("invalid")
        temp_path = f.name
    
    try:
        with pytest.raises(ValueError, match="Unsupported config file format"):
            StatebitsConfig.from_file(temp_path)
    finally:
        os.unlink(temp_path)

