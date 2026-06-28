# src/statebits/__init__.py
"""
Statebits: A Causal Computing Framework

This library provides transparent and explainable state management through
causal tracking of state transitions with full reasoning context.
"""

from .core import (
    Statebit,
    StateTransition,
    ConfidenceLevel,
    StatebitsCollection,
    LearningStatebit,
    TemporalStatebit,
    PersistentStatebit,
    StatebitType,
    StatebitValidator,
)
from .exceptions import (
    StatebitError,
    TransitionError,
    IntegrityError,
    MergeError,
    SerializationError,
    ValidationError,
)
from .utils import (
    StatebitsSerializer,
    StatebitsAnalyzer,
    StatebitsValidator,
    StatebitsComparator,
)
from .advanced import (
    StatebitsNetwork,
    StatebitsScheduler,
    StatebitsML,
)
from .config import (
    get_config,
    configure,
    get_setting,
    set_setting,
)
from .logging_config import (
    get_logger,
    set_log_level,
    add_file_logging,
)
from .error_codes import (
    ErrorCode,
    format_error_message,
)
from .performance import (
    get_monitor,
    monitor_performance,
)

# v0.2.0 Enhanced Features
try:
    from .async_support import AsyncStatebit
    _has_async = True
except ImportError:
    _has_async = False

try:
    from .v2_config import (
        RedisConfig,
        WebSocketConfig,
        GraphQLConfig,
        TimeSeriesConfig,
        EncryptionConfig,
        StatebitsConfig,
        get_config as get_v2_config,
        set_config as set_v2_config,
        configure as configure_v2,
    )
    _has_v2_config = True
except ImportError:
    _has_v2_config = False

try:
    from .distributed import DistributedStatebit, RedisBackend
    _has_distributed = True
except ImportError:
    _has_distributed = False

try:
    from .streaming import StatebitsWebSocketServer
    _has_streaming = True
except ImportError:
    _has_streaming = False

try:
    from .graphql_api import create_graphql_router
    _has_graphql = True
except ImportError:
    _has_graphql = False

try:
    from .timeseries import TimeSeriesBackend, InfluxDBBackend, TimescaleDBBackend
    _has_timeseries = True
except ImportError:
    _has_timeseries = False

try:
    from .encryption import EncryptionManager, EncryptedStatebit
    _has_encryption = True
except ImportError:
    _has_encryption = False

try:
    from .ml_integration import (
        MLPrediction,
        AnomalyResult,
        SequencePredictor,
        AnomalyDetector,
        StateClusterer,
        AutoMLPredictor,
        ExplainableAI,
        RLAgent,
        NLExplainer,
    )
    _has_ml_integration = True
except ImportError:
    _has_ml_integration = False

try:
    from .enterprise import (
        # Multi-tenancy
        TenantIsolationLevel,
        Tenant,
        TenantContext,
        MultiTenantManager,
        TenantAwareStatebit,
        # Access Control
        Permission,
        Role,
        User,
        AccessControlManager,
        SecureStatebit,
        # Audit Logging
        AuditEventType,
        AuditEvent,
        AuditLogger,
        AuditedStatebit,
        # Backup/Restore
        BackupFormat,
        BackupMetadata,
        BackupManager,
        # Monitoring
        MetricPoint,
        MonitoringDashboard,
        # Alerting
        AlertSeverity,
        AlertCondition,
        Alert,
        AlertEvent,
        AlertingSystem,
        # Data Retention
        RetentionPolicy,
        RetentionRule,
        DataRetentionManager,
    )
    _has_enterprise = True
except ImportError:
    _has_enterprise = False

__version__ = "0.2.1"
__author__ = "Semon Khan"
__email__ = "semon.2444@gmail.com"

__all__ = [
    # Core classes
    "Statebit",
    "StateTransition", 
    "ConfidenceLevel",
    "StatebitsCollection",
    "LearningStatebit",
    "TemporalStatebit",
    "PersistentStatebit",
    "StatebitType",
    "StatebitValidator",
    # Exceptions
    "StatebitError",
    "TransitionError",
    "IntegrityError",
    "MergeError",
    "SerializationError",
    "ValidationError",
    # Utilities
    "StatebitsSerializer",
    "StatebitsAnalyzer",
    "StatebitsValidator",
    "StatebitsComparator",
    # Advanced
    "StatebitsNetwork",
    "StatebitsScheduler",
    "StatebitsML",
    # Configuration
    "get_config",
    "configure",
    "get_setting",
    "set_setting",
    # Logging
    "get_logger",
    "set_log_level",
    "add_file_logging",
    # Error codes
    "ErrorCode",
    "format_error_message",
    # Performance
    "get_monitor",
    "monitor_performance",
    # Convenience functions
    "create_statebit",
    "create_collection",
    "load_from_json",
    "save_to_json",
]

# Add v0.2.0 exports if available
if _has_async:
    __all__.extend(["AsyncStatebit"])

if _has_v2_config:
    __all__.extend([
        "RedisConfig",
        "WebSocketConfig",
        "GraphQLConfig",
        "TimeSeriesConfig",
        "EncryptionConfig",
        "StatebitsConfig",
        "get_v2_config",
        "set_v2_config",
        "configure_v2",
    ])

if _has_distributed:
    __all__.extend(["DistributedStatebit", "RedisBackend"])

if _has_streaming:
    __all__.extend(["StatebitsWebSocketServer"])

if _has_graphql:
    __all__.extend(["create_graphql_router"])

if _has_timeseries:
    __all__.extend(["TimeSeriesBackend", "InfluxDBBackend", "TimescaleDBBackend"])

if _has_encryption:
    __all__.extend(["EncryptionManager", "EncryptedStatebit"])

if _has_ml_integration:
    __all__.extend([
        "MLPrediction",
        "AnomalyResult",
        "SequencePredictor",
        "AnomalyDetector",
        "StateClusterer",
        "AutoMLPredictor",
        "ExplainableAI",
        "RLAgent",
        "NLExplainer",
    ])

if _has_enterprise:
    __all__.extend([
        # Multi-tenancy
        "TenantIsolationLevel",
        "Tenant",
        "TenantContext",
        "MultiTenantManager",
        "TenantAwareStatebit",
        # Access Control
        "Permission",
        "Role",
        "User",
        "AccessControlManager",
        "SecureStatebit",
        # Audit Logging
        "AuditEventType",
        "AuditEvent",
        "AuditLogger",
        "AuditedStatebit",
        # Backup/Restore
        "BackupFormat",
        "BackupMetadata",
        "BackupManager",
        # Monitoring
        "MetricPoint",
        "MonitoringDashboard",
        # Alerting
        "AlertSeverity",
        "AlertCondition",
        "Alert",
        "AlertEvent",
        "AlertingSystem",
        # Data Retention
        "RetentionPolicy",
        "RetentionRule",
        "DataRetentionManager",
    ])

# Convenience functions
def create_statebit(identity: str, initial_value=None) -> Statebit:
    """Create a new Statebit with optional initial value"""
    sb = Statebit(identity=identity, initial_value=initial_value)
    return sb

def create_collection(*statebits: Statebit) -> StatebitsCollection:
    """Create a collection from multiple Statebits"""
    collection = StatebitsCollection()
    for sb in statebits:
        collection.add(sb)
    return collection

def load_from_json(json_str: str) -> Statebit:
    """Load Statebit from JSON string"""
    return StatebitsSerializer.from_json(json_str)

def save_to_json(obj) -> str:
    """Save Statebit or Collection to JSON string"""
    return StatebitsSerializer.to_json(obj)

# Configuration
DEFAULT_CONFIG = {
    'max_history_size': 1000,
    'auto_prune_history': True,
    'default_confidence': 0.8,
    'enable_integrity_checks': True,
    'timestamp_precision': 6
}

def configure(**kwargs):
    """Configure Statebits with keyword arguments"""
    from .config import get_config
    get_config().update(kwargs)

def get_config():
    """Get current configuration"""
    return DEFAULT_CONFIG.copy()

# Example usage and quick start
def quick_start_example():
    """Quick start example for Statebits"""
    print("Statebits Quick Start Example")
    print("=" * 40)

    # Create a simple Statebit
    mood = create_statebit("user_mood", "neutral")

    # Make some transitions
    mood.transition("happy", "User received good news", confidence=0.9)
    mood.transition("excited", "User won a prize", confidence=0.95)
    mood.transition("calm", "User took a break", confidence=0.7)

    # Analyze the Statebit
    print(f"Current mood: {mood.value}")
    print(f"Total transitions: {len(mood.history)}")

    # Show history
    print("\nMood History:")
    for i, transition in enumerate(mood.history):
        print(f"  {i+1}. {transition.from_value} → {transition.to_value} "
              f"({transition.reason})")

    # Analyze patterns
    analyzer = StatebitsAnalyzer()
    analysis = analyzer.analyze_transitions(mood)
    print(f"\nAverage confidence: {analysis['average_confidence']:.2f}")

    # Predict next state
    ml = StatebitsML()
    prediction = ml.predict_next_state(mood)
    print(f"Predicted next state: {prediction['prediction']} "
          f"(confidence: {prediction['confidence']:.2f})")

    print("\n✨ That's Statebits in action!")

if __name__ == "__main__":
    quick_start_example()