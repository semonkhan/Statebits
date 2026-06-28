# statebits/v2_config.py
"""
Configuration models for Statebits v0.2.0 enhanced features.
"""

import os
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class RedisConfig(BaseModel):
    """Redis configuration for distributed state management"""
    url: str = Field(default="redis://localhost:6379", description="Redis connection URL")
    namespace: str = Field(default="statebits", description="Redis key namespace")
    ttl: Optional[int] = Field(default=None, description="Time-to-live for cached data in seconds")
    max_connections: int = Field(default=10, description="Maximum connection pool size")
    password: Optional[str] = Field(default=None, description="Redis password")
    db: int = Field(default=0, description="Redis database number")


class WebSocketConfig(BaseModel):
    """WebSocket server configuration for real-time streaming"""
    host: str = Field(default="localhost", description="Server host address")
    port: int = Field(default=8765, description="Server port")
    auth_enabled: bool = Field(default=False, description="Enable authentication")
    rate_limit: Optional[int] = Field(default=100, description="Messages per second per client")
    max_connections: int = Field(default=1000, description="Maximum concurrent connections")


class GraphQLConfig(BaseModel):
    """GraphQL API configuration"""
    enabled: bool = Field(default=True, description="Enable GraphQL API")
    path: str = Field(default="/graphql", description="GraphQL endpoint path")
    playground_enabled: bool = Field(default=True, description="Enable GraphQL playground")
    max_query_depth: int = Field(default=10, description="Maximum query depth")


class TimeSeriesConfig(BaseModel):
    """Time-series database configuration"""
    backend: str = Field(default="influxdb", description="Backend type: 'influxdb' or 'timescaledb'")
    connection_params: Dict[str, Any] = Field(default_factory=dict, description="Backend-specific connection parameters")
    batch_size: int = Field(default=100, description="Batch size for writes")
    flush_interval: float = Field(default=5.0, description="Flush interval in seconds")
    retention_days: Optional[int] = Field(default=None, description="Data retention period in days")


class EncryptionConfig(BaseModel):
    """Encryption configuration"""
    enabled: bool = Field(default=False, description="Enable encryption")
    algorithm: str = Field(default="AES-256-GCM", description="Encryption algorithm")
    key_source: str = Field(default="env", description="Key source: 'env', 'file', or 'kms'")
    key_env_var: str = Field(default="STATEBITS_ENCRYPTION_KEY", description="Environment variable for encryption key")
    key_file_path: Optional[str] = Field(default=None, description="Path to key file")


class StatebitsConfig(BaseModel):
    """Main configuration for Statebits v0.2.0"""
    redis: Optional[RedisConfig] = Field(default=None, description="Redis configuration")
    websocket: Optional[WebSocketConfig] = Field(default=None, description="WebSocket configuration")
    graphql: Optional[GraphQLConfig] = Field(default=None, description="GraphQL configuration")
    timeseries: Optional[TimeSeriesConfig] = Field(default=None, description="Time-series configuration")
    encryption: Optional[EncryptionConfig] = Field(default=None, description="Encryption configuration")
    
    @classmethod
    def from_env(cls) -> 'StatebitsConfig':
        """
        Load configuration from environment variables.
        
        Environment variables:
            STATEBITS_REDIS_URL: Redis connection URL
            STATEBITS_WEBSOCKET_HOST: WebSocket host
            STATEBITS_WEBSOCKET_PORT: WebSocket port
            STATEBITS_GRAPHQL_ENABLED: Enable GraphQL (true/false)
            STATEBITS_TIMESERIES_BACKEND: Time-series backend
            STATEBITS_ENCRYPTION_ENABLED: Enable encryption (true/false)
        """
        config = cls()
        
        # Redis configuration
        if os.getenv('STATEBITS_REDIS_URL'):
            config.redis = RedisConfig(
                url=os.getenv('STATEBITS_REDIS_URL', 'redis://localhost:6379'),
                namespace=os.getenv('STATEBITS_REDIS_NAMESPACE', 'statebits'),
                ttl=int(os.getenv('STATEBITS_REDIS_TTL', '0')) or None,
                password=os.getenv('STATEBITS_REDIS_PASSWORD')
            )
        
        # WebSocket configuration
        if os.getenv('STATEBITS_WEBSOCKET_HOST'):
            config.websocket = WebSocketConfig(
                host=os.getenv('STATEBITS_WEBSOCKET_HOST', 'localhost'),
                port=int(os.getenv('STATEBITS_WEBSOCKET_PORT', '8765')),
                auth_enabled=os.getenv('STATEBITS_WEBSOCKET_AUTH', 'false').lower() == 'true'
            )
        
        # GraphQL configuration
        if os.getenv('STATEBITS_GRAPHQL_ENABLED'):
            config.graphql = GraphQLConfig(
                enabled=os.getenv('STATEBITS_GRAPHQL_ENABLED', 'true').lower() == 'true',
                path=os.getenv('STATEBITS_GRAPHQL_PATH', '/graphql')
            )
        
        # Time-series configuration
        if os.getenv('STATEBITS_TIMESERIES_BACKEND'):
            config.timeseries = TimeSeriesConfig(
                backend=os.getenv('STATEBITS_TIMESERIES_BACKEND', 'influxdb'),
                connection_params={}  # Backend-specific params should be set programmatically
            )
        
        # Encryption configuration
        if os.getenv('STATEBITS_ENCRYPTION_ENABLED', 'false').lower() == 'true':
            config.encryption = EncryptionConfig(
                enabled=True,
                key_env_var=os.getenv('STATEBITS_ENCRYPTION_KEY_VAR', 'STATEBITS_ENCRYPTION_KEY')
            )
        
        return config
    
    @classmethod
    def from_file(cls, path: str) -> 'StatebitsConfig':
        """
        Load configuration from YAML or JSON file.
        
        Args:
            path: Path to configuration file
            
        Returns:
            StatebitsConfig instance
        """
        import json
        
        with open(path, 'r') as f:
            if path.endswith('.json'):
                data = json.load(f)
            elif path.endswith(('.yaml', '.yml')):
                try:
                    import yaml
                    data = yaml.safe_load(f)
                except ImportError:
                    raise ImportError("PyYAML is required for YAML config files. Install with: pip install pyyaml")
            else:
                raise ValueError(f"Unsupported config file format: {path}")
        
        return cls(**data)
    
    def validate_config(self) -> None:
        """
        Validate configuration and raise descriptive errors for invalid settings.
        
        Raises:
            ValueError: If configuration is invalid
        """
        # Validate Redis config
        if self.redis:
            if not self.redis.url:
                raise ValueError("Redis URL cannot be empty")
            if self.redis.max_connections < 1:
                raise ValueError("Redis max_connections must be at least 1")
        
        # Validate WebSocket config
        if self.websocket:
            if self.websocket.port < 1 or self.websocket.port > 65535:
                raise ValueError("WebSocket port must be between 1 and 65535")
            if self.websocket.rate_limit is not None and self.websocket.rate_limit < 1:
                raise ValueError("WebSocket rate_limit must be at least 1")
        
        # Validate GraphQL config
        if self.graphql:
            if not self.graphql.path.startswith('/'):
                raise ValueError("GraphQL path must start with '/'")
        
        # Validate time-series config
        if self.timeseries:
            if self.timeseries.backend not in ['influxdb', 'timescaledb']:
                raise ValueError("Time-series backend must be 'influxdb' or 'timescaledb'")
            if self.timeseries.batch_size < 1:
                raise ValueError("Time-series batch_size must be at least 1")
        
        # Validate encryption config
        if self.encryption and self.encryption.enabled:
            if self.encryption.key_source == 'env':
                if not os.getenv(self.encryption.key_env_var):
                    raise ValueError(f"Encryption key not found in environment variable: {self.encryption.key_env_var}")
            elif self.encryption.key_source == 'file':
                if not self.encryption.key_file_path:
                    raise ValueError("Encryption key_file_path must be specified when key_source is 'file'")
                if not os.path.exists(self.encryption.key_file_path):
                    raise ValueError(f"Encryption key file not found: {self.encryption.key_file_path}")


# Global configuration instance
_global_config: Optional[StatebitsConfig] = None


def get_config() -> StatebitsConfig:
    """Get the global configuration instance"""
    global _global_config
    if _global_config is None:
        _global_config = StatebitsConfig()
    return _global_config


def set_config(config: StatebitsConfig) -> None:
    """Set the global configuration instance"""
    global _global_config
    config.validate_config()
    _global_config = config


def configure(**kwargs) -> None:
    """
    Configure Statebits with keyword arguments.
    
    Example:
        configure(
            redis=RedisConfig(url="redis://localhost:6379"),
            encryption=EncryptionConfig(enabled=True)
        )
    """
    config = StatebitsConfig(**kwargs)
    set_config(config)


__all__ = [
    'RedisConfig',
    'WebSocketConfig',
    'GraphQLConfig',
    'TimeSeriesConfig',
    'EncryptionConfig',
    'StatebitsConfig',
    'get_config',
    'set_config',
    'configure',
]
