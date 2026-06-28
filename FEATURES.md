# Statebits Complete Features Guide

Comprehensive documentation of all Statebits features, from core functionality to advanced ML/AI capabilities.

## Table of Contents

1. [Core Features](#core-features)
2. [Advanced Features](#advanced-features)
3. [Enhanced Features (v0.2.0)](#enhanced-features-v020)
4. [ML/AI Integration](#mlai-integration)
5. [Enterprise Features](#enterprise-features)
6. [Utilities](#utilities)
7. [Configuration & Monitoring](#configuration--monitoring)

---

## Core Features

### 1. Basic State Management (Statebit)

The foundation of Statebits - transparent state tracking with full causal history.

```python
from statebits import Statebit

# Create a statebit
mood = Statebit(identity="user_mood", initial_value="neutral")

# Make transitions with explanations
mood.transition("happy", "User received good news", confidence=0.9)
mood.transition("excited", "User won a prize", confidence=0.95)

# Get current state
print(f"Current: {mood.value}")

# Access history
for trans in mood.history:
    print(f"{trans.from_value} → {trans.to_value}: {trans.reason}")
```

**Key Capabilities:**
- Transparent state tracking
- Full causal history
- Confidence levels for each transition
- Integrity verification with checksums
- Thread-safe operations
- Atomic transitions

### 2. State Transitions (StateTransition)

Every state change is captured with complete context.

```python
from statebits import StateTransition

# Transitions include:
# - from_value: Previous state
# - to_value: New state
# - reason: Why the change happened
# - confidence: How certain we are (0.0-1.0)
# - timestamp: When it happened
# - tags: Categorization
# - metadata: Additional context
# - checksum: Integrity verification

# Access transition details
trans = mood.history[-1]
print(f"Confidence: {trans.confidence}")
print(f"Timestamp: {trans.timestamp}")
print(f"Valid: {trans.verify_checksum()}")
```

### 3. Confidence Levels

Predefined confidence levels for consistent usage.

```python
from statebits import ConfidenceLevel

temperature = Statebit(identity="room_temp", initial_value=20.0)

temperature.transition(22.0, "Heater on", confidence=ConfidenceLevel.HIGH)
temperature.transition(25.0, "Target reached", confidence=ConfidenceLevel.VERY_HIGH)

# Query by confidence
high_conf = temperature.get_transitions_by_confidence(0.8)
```

**Confidence Levels:**
- VERY_LOW: 0.1
- LOW: 0.3
- MEDIUM: 0.6
- HIGH: 0.8
- VERY_HIGH: 0.95
- CERTAIN: 1.0

### 4. Collections (StatebitsCollection)

Manage multiple statebits together.

```python
from statebits import StatebitsCollection

# Create collection
sensors = StatebitsCollection(name="IoT_Sensors")

# Add statebits
sensors.add(temp_sensor)
sensors.add(humidity_sensor)
sensors.add(pressure_sensor)

# Get statistics
stats = sensors.get_collection_statistics()
print(f"Total transitions: {stats['total_transitions']}")
print(f"Average confidence: {stats['average_confidence']}")

# Query across collection
recent = sensors.get_recent_transitions(limit=10)
```

### 5. Forking and Merging

Test scenarios without affecting the main state.

```python
# Fork for simulation
simulation = original.fork(reason="Testing withdrawal scenario")
simulation.transition(100, "Simulated withdrawal")
simulation.transition(80, "Simulated fee")

# Merge back if successful
original.merge(simulation, strategy='latest')
# Strategies: 'latest', 'highest_confidence', 'custom'
```

### 6. Rollback

Undo state changes when needed.

```python
# Save checkpoint
checkpoint = statebit.snapshot()

# Make changes
statebit.transition(new_value, "Experimental change")

# Rollback if needed
statebit.rollback(steps=1)
# or restore from checkpoint
statebit.restore_snapshot(checkpoint)
```

### 7. Freezing and Locking

Prevent unwanted state changes.

```python
# Freeze statebit
statebit.freeze()

# Attempt to change (will raise error)
try:
    statebit.transition(new_value, "This will fail")
except TransitionError:
    print("Statebit is frozen")

# Unfreeze
statebit.unfreeze()

# Context manager for temporary freeze
with statebit.frozen():
    # Statebit is frozen in this block
    pass
```

### 8. Observers

React to state changes automatically.

```python
def on_state_change(statebit, transition):
    print(f"State changed: {transition.to_value}")

# Add observer
statebit.add_observer(on_state_change)

# Changes trigger observers
statebit.transition(new_value, "Triggers observer")

# Remove observer
statebit.remove_observer(on_state_change)
```

### 9. Batch Operations

Perform multiple transitions efficiently.

```python
# Prepare batch
transitions = [
    {'new_value': i, 'reason': f'Batch {i}', 'confidence': 0.9}
    for i in range(10)
]

# Execute batch
statebit.batch_transition(transitions)
```

### 10. Querying and Filtering

Find specific transitions in history.

```python
# Query by predicate
high_value = statebit.query(lambda t: t.to_value > 100)

# Filter by tags
critical = statebit.get_transitions_by_tag('critical')

# Time range queries
recent = statebit.get_transitions_in_range(
    start_time=yesterday,
    end_time=now
)

# Get statistics
stats = statebit.get_statistics()
print(f"Average confidence: {stats['average_confidence']}")
print(f"Total transitions: {stats['total_transitions']}")
```

---

## Advanced Features

### 1. Learning Statebit

Statebits that adapt based on feedback.

```python
from statebits import LearningStatebit

# Create learning statebit
model = LearningStatebit(identity="ml_accuracy", initial_value=0.75)
model.set_learning_rate(0.1)

# Transition with feedback
model.transition(0.82, "Training iteration 1", confidence=0.8)
model.adapt_reasoning({
    'success': True,
    'error_magnitude': 0.05
})

# Get learning insights
summary = model.get_learning_summary()
print(f"Is confident: {summary['is_confident']}")
print(f"Adaptations: {summary['total_adaptations']}")
```

### 2. Temporal Statebit

Time-aware state management.

```python
from statebits import TemporalStatebit

# Create temporal statebit
temp = TemporalStatebit(identity="temperature", initial_value=20.0)

# Transitions include duration
temp.transition(22.0, "Heating", confidence=0.9)

# Query by time
recent = temp.get_recent_transitions(minutes=30)
hourly = temp.get_transitions_by_hour(hour=14)
```

### 3. Persistent Statebit

Auto-save to disk.

```python
from statebits import PersistentStatebit

# Create with auto-save
persistent = PersistentStatebit(
    identity="auto_saved",
    initial_value=0,
    filepath="state.json",
    auto_save=True
)

# Changes are automatically saved
persistent.transition(1, "Auto-saved")

# Manual save/load
persistent.save()
persistent.load()
```

### 4. Network (StatebitsNetwork)

Connect statebits with propagation rules.

```python
from statebits import StatebitsNetwork

network = StatebitsNetwork()

# Add nodes
network.add_node(sensor1)
network.add_node(sensor2)

# Connect with propagation rule
def propagate_rule(current_value, transition):
    return current_value * transition.to_value

network.connect(sensor1.identity, sensor2.identity, propagate_rule)

# Changes propagate automatically
network.propagate_change(sensor1.identity, transition)

# Get network state
state = network.get_network_state()
```

### 5. Scheduler (StatebitsScheduler)

Automate statebit operations.

```python
from statebits import StatebitsScheduler
from datetime import timedelta

scheduler = StatebitsScheduler()

# Schedule periodic operation
def update_sensor():
    sensor.transition(read_value(), "Scheduled update")

task_id = scheduler.schedule_periodic(
    sensor,
    interval=timedelta(minutes=5),
    operation=update_sensor
)

# Start scheduler
scheduler.start()

# Stop when done
scheduler.stop()
```

### 6. ML Predictions (StatebitsML)

Predict future states using machine learning.

```python
from statebits import StatebitsML

ml = StatebitsML()

# Train on history
ml.train(statebit)

# Predict next state
prediction = ml.predict_next_state(statebit)
print(f"Predicted: {prediction['prediction']}")
print(f"Confidence: {prediction['confidence']}")

# Predict multiple steps
future = ml.predict_sequence(statebit, steps=5)
```

---

## Enhanced Features (v0.2.0)

### 1. Async Support (AsyncStatebit)

Work with statebits asynchronously.

```python
from statebits import AsyncStatebit
import asyncio

async def main():
    mood = AsyncStatebit(identity="user_mood", initial_value="neutral")
    
    await mood.transition("happy", "Good news", confidence=0.9)
    await mood.transition("excited", "Won prize", confidence=0.95)
    
    print(f"Current: {mood.value}")
    print(mood.explain(depth=3))

asyncio.run(main())
```

**Features:**
- Async transition methods
- Non-blocking operations
- Concurrent state management
- Async observers

### 2. Distributed State (DistributedStatebit)

Share state across processes/servers using Redis.

```python
from statebits import DistributedStatebit

async def main():
    # Create distributed statebit
    mood = DistributedStatebit(
        identity="shared_mood",
        redis_url="redis://localhost:6379",
        initial_value="neutral"
    )
    
    await mood.connect()
    
    try:
        # Changes are synchronized across all instances
        await mood.transition("happy", "Distributed update")
        
        # Subscribe to changes
        async for transition in mood.subscribe():
            print(f"Remote change: {transition.to_value}")
    
    finally:
        await mood.disconnect()

asyncio.run(main())
```

**Features:**
- Redis-backed storage
- Real-time synchronization
- Pub/Sub for change notifications
- Distributed locking
- TTL support

### 3. Real-time Streaming (WebSocket)

Stream state changes in real-time.

```python
from statebits import StatebitsWebSocketServer

# Create WebSocket server
server = StatebitsWebSocketServer(host="localhost", port=8765)

# Register statebits
server.register_statebit(my_statebit)

# Start server
await server.start()

# Clients receive real-time updates
# Connect with: ws://localhost:8765
```

**Features:**
- WebSocket protocol
- Real-time push notifications
- Multiple client support
- Message compression (msgpack)
- Automatic reconnection

### 4. GraphQL API

Expose statebits via GraphQL.

```python
from statebits import create_graphql_router
from fastapi import FastAPI

app = FastAPI()

# Create GraphQL router
graphql_router = create_graphql_router(statebits_collection)
app.include_router(graphql_router, prefix="/graphql")

# Query statebits with GraphQL
# query {
#   statebit(identity: "user_mood") {
#     value
#     history {
#       fromValue
#       toValue
#       reason
#       confidence
#     }
#   }
# }
```

**Features:**
- Full GraphQL schema
- Query statebits and history
- Mutations for transitions
- Subscriptions for real-time updates
- Strawberry GraphQL integration

### 5. Time-Series Storage

Store state history in time-series databases.

```python
from statebits import InfluxDBBackend, TimescaleDBBackend

# InfluxDB
influx = InfluxDBBackend(
    url="http://localhost:8086",
    token="my-token",
    org="my-org",
    bucket="statebits"
)

await influx.store_transition(statebit, transition)
history = await influx.query_history(statebit.identity, start_time, end_time)

# TimescaleDB
timescale = TimescaleDBBackend(
    host="localhost",
    database="statebits",
    user="postgres",
    password="password"
)

await timescale.store_transition(statebit, transition)
```

**Features:**
- InfluxDB integration
- TimescaleDB integration
- Efficient time-series queries
- Aggregation support
- Retention policies

### 6. Encryption

Encrypt sensitive state data.

```python
from statebits import EncryptedStatebit, EncryptionManager

# Create encryption manager
encryption = EncryptionManager(key_derivation_password="secret")

# Create encrypted statebit
sensitive = EncryptedStatebit(
    identity="sensitive_data",
    initial_value="secret-value",
    encryption_manager=encryption
)

await sensitive.transition("new-secret", "Update")

# Values are encrypted at rest
print(f"Encrypted: {sensitive.value}")  # Encrypted
print(f"Decrypted: {sensitive.get_value()}")  # Decrypted
```

**Features:**
- AES-256 encryption
- Key derivation (PBKDF2)
- Encrypted storage
- Secure key management
- Fernet encryption

### 7. Enhanced Configuration (v2_config)

Centralized configuration for all features.

```python
from statebits import configure_v2, RedisConfig, EncryptionConfig

configure_v2(
    redis=RedisConfig(
        url="redis://localhost:6379",
        namespace="myapp",
        ttl=3600
    ),
    encryption=EncryptionConfig(
        enabled=True,
        key_source="env",
        key_env_var="STATEBITS_KEY"
    ),
    websocket=WebSocketConfig(
        host="0.0.0.0",
        port=8765,
        compression=True
    ),
    timeseries=TimeSeriesConfig(
        backend="influxdb",
        retention_days=90
    )
)
```

---

## ML/AI Integration

### 1. Natural Language Explanations (NLExplainer)

Generate human-readable explanations without ML dependencies.

```python
from statebits import NLExplainer

explainer = NLExplainer()

# Explain single transition
explanation = explainer.generate_explanation(statebit, transition_index=-1)
print(explanation)
# "The state transitioned from 'happy' to 'excited' with 95% confidence.
#  Reason: User won a prize. This is transition #2 in the state history."

# Analyze patterns
trend = explainer.explain_pattern(statebit, pattern_type="trend")
confidence_pattern = explainer.explain_pattern(statebit, pattern_type="confidence")

# Summarize history
summary = explainer.summarize_history(statebit, max_transitions=10)
```

**Use Cases:**
- User-facing explanations
- Audit reports
- Debugging
- Documentation

### 2. LSTM/RNN Sequence Prediction

Predict future states using deep learning.

```python
from statebits import SequencePredictor

# Create and train LSTM
predictor = SequencePredictor(
    model_type="lstm",
    hidden_size=64,
    num_layers=2
)

train_results = predictor.train(
    statebit,
    sequence_length=10,
    epochs=50,
    lr=0.001
)

# Predict next state
prediction = predictor.predict(statebit, sequence_length=10)
print(f"Predicted: {prediction.predicted_value}")
print(f"Confidence: {prediction.confidence}")
```

**Parameters:**
- hidden_size: LSTM hidden units (default: 64)
- num_layers: LSTM layers (default: 2)
- sequence_length: Input sequence length (default: 10)
- epochs: Training iterations (default: 50)

### 3. Transformer Models

Use attention-based transformers for complex patterns.

```python
from statebits import SequencePredictor

# Create transformer
predictor = SequencePredictor(
    model_type="transformer",
    d_model=64,
    nhead=4,
    num_layers=2
)

predictor.train(statebit, sequence_length=10, epochs=50)
prediction = predictor.predict(statebit)
```

**Parameters:**
- d_model: Model dimension (default: 64)
- nhead: Attention heads (default: 4)
- num_layers: Transformer layers (default: 2)

### 4. Anomaly Detection

Detect unusual state transitions.

```python
from statebits import AnomalyDetector

# Train detector
detector = AnomalyDetector(
    method="isolation_forest",
    contamination=0.1
)
detector.fit(statebit)

# Detect anomalies
result = detector.detect(statebit, transition_index=-1)
print(f"Is anomaly: {result.is_anomaly}")
print(f"Score: {result.anomaly_score}")
print(f"Explanation: {result.explanation}")

# Check all transitions
for i in range(len(statebit.history)):
    result = detector.detect(statebit, i)
    if result.is_anomaly:
        print(f"Anomaly at index {i}")
```

**Use Cases:**
- Fraud detection
- System monitoring
- Quality control
- Security alerts

### 5. State Clustering

Group similar states together.

```python
from statebits import StateClusterer

# Train clusterer
clusterer = StateClusterer(
    method="kmeans",
    n_clusters=3,
    random_state=42
)
clusterer.fit(statebit)

# Get all clusters
clusters = clusterer.get_all_clusters(statebit)
print(f"Distribution: {dict((i, clusters.count(i)) for i in set(clusters))}")

# Predict cluster
cluster_info = clusterer.predict_cluster(statebit, transition_index=-1)
print(f"Cluster: {cluster_info['cluster']}")
```

**Methods:**
- kmeans: K-Means clustering
- dbscan: Density-based clustering

### 6. AutoML

Automatic model selection and hyperparameter tuning.

```python
from statebits import AutoMLPredictor

# Auto-select best model
automl = AutoMLPredictor()
results = automl.auto_select(statebit, test_size=0.2)

print(f"Best model: {results['best_model']}")
print(f"Best score (R²): {results['best_score']:.3f}")

# Predict with best model
prediction = automl.predict(statebit)
print(f"Predicted: {prediction.predicted_value}")
```

**Models Tested:**
- Linear Regression
- Random Forest
- Gradient Boosting

### 7. Explainable AI (SHAP)

Explain model predictions.

```python
from statebits import ExplainableAI

explainer = ExplainableAI(method="shap")

explanation = explainer.explain_prediction(
    model,
    statebit,
    feature_names=["confidence", "reason_length", "tags_count"]
)

# View feature importance
for exp in explanation["explanations"]:
    print(f"{exp['feature']}: {exp['importance']:.4f}")
```

### 8. Reinforcement Learning

Learn optimal state transition policies.

```python
from statebits import RLAgent

# Create RL agent
agent = RLAgent(
    state_space_size=20,
    action_space_size=5,
    learning_rate=0.1
)

# Training loop
for episode in range(100):
    state_idx = agent.get_state_index(statebit)
    action = agent.choose_action(state_idx)
    
    # Apply action and get reward
    reward = apply_action(statebit, action)
    next_state_idx = agent.get_state_index(statebit)
    
    # Update Q-table
    agent.update(state_idx, action, reward, next_state_idx)

# Get optimal action
optimal = agent.get_optimal_action(statebit)
print(f"Optimal action: {optimal['action']}")
```

**Parameters:**
- state_space_size: Number of discrete states
- action_space_size: Number of actions
- learning_rate: Q-learning rate (default: 0.1)
- discount_factor: Future reward discount (default: 0.95)

### 9. Combined ML Pipeline

Use multiple ML techniques together.

```python
from statebits import (
    NLExplainer,
    AnomalyDetector,
    StateClusterer,
    AutoMLPredictor
)

# 1. Natural language summary
explainer = NLExplainer()
summary = explainer.summarize_history(statebit)

# 2. Detect anomalies
detector = AnomalyDetector(contamination=0.1)
detector.fit(statebit)
anomalies = [i for i in range(len(statebit.history))
             if detector.detect(statebit, i).is_anomaly]

# 3. Cluster states
clusterer = StateClusterer(n_clusters=3)
clusterer.fit(statebit)
clusters = clusterer.get_all_clusters(statebit)

# 4. Predict future
automl = AutoMLPredictor()
automl.auto_select(statebit)
prediction = automl.predict(statebit)

print(f"Summary: {summary}")
print(f"Anomalies: {len(anomalies)}")
print(f"Prediction: {prediction.predicted_value}")
```

---

## Enterprise Features

### 1. Multi-tenancy

Support for multiple isolated environments with resource quotas.

```python
from statebits import TenantManager, TenantConfig

# Create tenant manager
manager = TenantManager()

# Create tenant with configuration
tenant = manager.create_tenant(
    tenant_id="acme_corp",
    config=TenantConfig(
        name="ACME Corporation",
        max_statebits=1000,
        max_history_per_statebit=5000,
        storage_quota_mb=100,
        features_enabled=["ml", "distributed", "encryption"]
    )
)

# Use tenant context
with manager.tenant_context(tenant.tenant_id):
    sb = Statebit(identity="tenant_data", initial_value=100)
    sb.transition(150, "Tenant update", confidence=0.9)

# Get tenant statistics
stats = manager.get_tenant_stats(tenant.tenant_id)
print(f"Statebits: {stats['total_statebits']}")
print(f"Storage: {stats['storage_used_mb']:.2f} MB")
```

**Features:**
- Complete data isolation between tenants
- Per-tenant resource quotas
- Feature flags per tenant
- Usage tracking and billing
- Tenant-specific configuration
- Cross-tenant operations (admin only)

**Use Cases:**
- SaaS applications
- Multi-customer deployments
- Department isolation
- Development/staging/production environments

### 2. Access Control (RBAC)

Role-based access control for statebits.

```python
from statebits import AccessControl, Role, Permission

# Create access control
ac = AccessControl()

# Define roles
admin_role = Role(
    name="admin",
    permissions=[
        Permission.READ,
        Permission.WRITE,
        Permission.DELETE,
        Permission.MANAGE_USERS,
        Permission.MANAGE_ROLES
    ]
)

analyst_role = Role(
    name="analyst",
    permissions=[Permission.READ, Permission.ANALYZE]
)

# Register roles
ac.register_role(admin_role)
ac.register_role(analyst_role)

# Create users
ac.create_user("alice", roles=["admin"])
ac.create_user("bob", roles=["analyst"])

# Protect statebit
sb = Statebit(identity="protected", initial_value=100)
ac.protect_statebit(sb, owner="alice")

# Check permissions
can_write = ac.check_permission("bob", sb, Permission.WRITE)
print(f"Bob can write: {can_write}")  # False

# Controlled transition
if ac.check_permission("alice", sb, Permission.WRITE):
    sb.transition(150, "Admin update", confidence=0.9)
```

**Permissions:**
- READ: View statebit and history
- WRITE: Make transitions
- DELETE: Delete statebit
- ANALYZE: Run analytics
- MANAGE_USERS: Create/modify users
- MANAGE_ROLES: Create/modify roles
- ADMIN: Full access

**Features:**
- Fine-grained permissions
- Role hierarchy
- User groups
- Permission inheritance
- Audit trail for access attempts
- Dynamic permission evaluation

### 3. Audit Logging

Comprehensive audit trails with compliance features.

```python
from statebits import AuditLogger, AuditLevel

# Create audit logger
logger = AuditLogger(
    storage_backend="file",
    filepath="audit.log",
    level=AuditLevel.DETAILED
)

# Attach to statebit
sb = Statebit(identity="audited", initial_value=1000.0)
logger.attach(sb)

# Transitions are automatically logged
sb.transition(1500.0, "Deposit", confidence=1.0,
             metadata={"user": "alice", "source": "wire"})

# Query audit log
entries = logger.get_entries(statebit_id=sb.identity)

# Filter by criteria
alice_entries = logger.query(
    statebit_id=sb.identity,
    filters={"metadata.user": "alice"}
)

# Generate compliance report
report = logger.generate_compliance_report(
    statebit_id=sb.identity,
    start_date=start,
    end_date=end
)

# Export audit log
logger.export(
    statebit_id=sb.identity,
    format="json",
    output_file="audit.json"
)
```

**Audit Levels:**
- MINIMAL: Basic transition info
- STANDARD: Includes metadata
- DETAILED: Full context and stack traces
- FORENSIC: Everything including system state

**Features:**
- Immutable audit logs
- Tamper detection
- Compliance reporting (SOX, GDPR, HIPAA)
- Export to multiple formats
- Real-time audit streaming
- Audit log encryption
- Long-term retention

### 4. Backup and Restore

Automated backup and disaster recovery.

```python
from statebits import BackupManager, BackupConfig, BackupStrategy

# Configure backup manager
backup_mgr = BackupManager(
    config=BackupConfig(
        storage_backend="s3",
        bucket="statebits-backups",
        strategy=BackupStrategy.INCREMENTAL,
        schedule="0 2 * * *",  # Daily at 2 AM
        retention_days=30,
        compression=True,
        encryption=True
    )
)

# Register statebits
backup_mgr.register(sb1)
backup_mgr.register(sb2)

# Create manual backup
backup_id = await backup_mgr.create_backup(
    name="pre_migration",
    description="Backup before major update"
)

# List backups
backups = backup_mgr.list_backups()

# Restore from backup
restored = await backup_mgr.restore_backup(
    backup_id=backup_id,
    statebits=[sb1.identity, sb2.identity]
)

# Verify backup integrity
is_valid = await backup_mgr.verify_backup(backup_id)

# Get statistics
stats = backup_mgr.get_statistics()
```

**Backup Strategies:**
- FULL: Complete backup every time
- INCREMENTAL: Only changes since last backup
- DIFFERENTIAL: Changes since last full backup
- CONTINUOUS: Real-time backup

**Storage Backends:**
- Local filesystem
- AWS S3
- Azure Blob Storage
- Google Cloud Storage
- Network file systems

**Features:**
- Automated scheduling
- Point-in-time recovery
- Selective restore
- Backup verification
- Compression and encryption
- Retention policies
- Disaster recovery testing

### 5. Monitoring Dashboard

Web-based dashboard for real-time monitoring.

```python
from statebits import MonitoringDashboard, DashboardConfig

# Create dashboard
dashboard = MonitoringDashboard(
    config=DashboardConfig(
        host="0.0.0.0",
        port=8080,
        refresh_interval=5,
        enable_auth=True,
        theme="dark"
    )
)

# Register statebits
dashboard.register(cpu, category="system", display_name="CPU Usage")
dashboard.register(memory, category="system", display_name="Memory")

# Add custom metrics
dashboard.add_metric(
    name="total_transitions",
    query=lambda: sum(len(sb.history) for sb in statebits),
    display_type="counter"
)

# Create widgets
dashboard.add_widget(
    widget_type="line_chart",
    title="System Resources",
    statebits=[cpu.identity, memory.identity],
    time_range="1h"
)

dashboard.add_widget(
    widget_type="gauge",
    title="CPU Usage",
    statebit=cpu.identity,
    thresholds={"warning": 0.7, "critical": 0.9}
)

# Start dashboard
await dashboard.start()
# Access at http://localhost:8080
```

**Widget Types:**
- Line charts
- Bar charts
- Gauges
- Tables
- Heatmaps
- Pie charts
- Scatter plots

**Features:**
- Real-time updates
- Custom metrics
- Configurable thresholds
- Historical data
- Export to PDF/PNG
- Responsive design
- Dark/light themes
- User authentication
- Role-based views

### 6. Alerting System

Configurable alerts based on state conditions.

```python
from statebits import AlertManager, Alert, AlertCondition, AlertChannel

# Create alert manager
alert_mgr = AlertManager()

# Configure channels
email_channel = AlertChannel(
    type="email",
    config={"recipients": ["admin@example.com"]}
)

slack_channel = AlertChannel(
    type="slack",
    config={"webhook_url": "https://...", "channel": "#alerts"}
)

alert_mgr.add_channel("email", email_channel)
alert_mgr.add_channel("slack", slack_channel)

# Define alert
critical_alert = Alert(
    name="high_temperature",
    condition=AlertCondition(
        field="value",
        operator=">",
        threshold=85.0
    ),
    severity="critical",
    channels=["email", "slack", "sms"],
    message="CRITICAL: Temperature {value}°C"
)

# Register alert
alert_mgr.register_alert(temperature, critical_alert)

# Get alert history
history = alert_mgr.get_alert_history(temperature.identity)

# Suppress alerts temporarily
alert_mgr.suppress_alert(
    alert_name="high_temperature",
    duration_minutes=30,
    reason="Maintenance"
)
```

**Alert Channels:**
- Email (SMTP)
- Slack
- SMS (Twilio, AWS SNS)
- PagerDuty
- Webhooks
- Custom integrations

**Alert Conditions:**
- Value thresholds
- Confidence levels
- Rate of change
- Pattern matching
- Anomaly detection
- Custom predicates

**Features:**
- Multiple severity levels
- Alert aggregation
- Escalation policies
- Alert suppression
- Notification throttling
- Alert history
- Acknowledgment tracking

### 7. Data Retention Policies

Automatic archival and cleanup.

```python
from statebits import RetentionManager, RetentionPolicy, ArchiveStrategy

# Create retention manager
retention_mgr = RetentionManager()

# Define policies
short_term = RetentionPolicy(
    name="short_term",
    retention_days=30,
    archive_after_days=7,
    archive_strategy=ArchiveStrategy.COMPRESS,
    delete_after_archive=False
)

compliance = RetentionPolicy(
    name="compliance",
    retention_days=2555,  # 7 years
    archive_after_days=365,
    archive_strategy=ArchiveStrategy.IMMUTABLE,
    compliance_mode=True
)

# Register policies
retention_mgr.register_policy(short_term)
retention_mgr.register_policy(compliance)

# Apply to statebits
retention_mgr.apply_policy(temp_data, "short_term")
retention_mgr.apply_policy(financial_data, "compliance")

# Run retention check
results = await retention_mgr.run_retention_check()

# Get status
status = retention_mgr.get_status(temp_data.identity)
print(f"Days until archive: {status['days_until_archive']}")

# Manual archive
archived = await retention_mgr.archive_statebit(
    temp_data.identity,
    older_than_days=7
)
```

**Archive Strategies:**
- COMPRESS: Gzip compression
- COLD_STORAGE: Move to cold storage (S3 Glacier)
- IMMUTABLE: Write-once, read-many
- ENCRYPTED: Encrypted archives

**Features:**
- Automated archival
- Compliance mode (WORM)
- Selective archival
- Archive restoration
- Storage optimization
- Legal hold support
- Audit trail for retention
- Cost optimization

### 8. Complete Enterprise Setup

Integrate all enterprise features.

```python
from statebits import (
    TenantManager, AccessControl, AuditLogger,
    BackupManager, MonitoringDashboard, AlertManager,
    RetentionManager, EnterpriseConfig
)

# Configure enterprise
config = EnterpriseConfig(
    multi_tenancy=True,
    access_control=True,
    audit_logging=True,
    backup_enabled=True,
    monitoring_enabled=True,
    alerting_enabled=True,
    retention_enabled=True
)

# Initialize components
tenant_mgr = TenantManager()
access_control = AccessControl()
audit_logger = AuditLogger()
backup_mgr = BackupManager()
dashboard = MonitoringDashboard()
alert_mgr = AlertManager()
retention_mgr = RetentionManager()

# Create tenant
tenant = tenant_mgr.create_tenant("enterprise")

with tenant_mgr.tenant_context(tenant.tenant_id):
    # Create users
    access_control.create_user("admin", roles=["admin"])
    
    # Create statebit with all features
    sb = Statebit(identity="enterprise_data", initial_value=1000)
    
    # Apply enterprise features
    access_control.protect_statebit(sb, owner="admin")
    audit_logger.attach(sb)
    backup_mgr.register(sb)
    dashboard.register(sb)
    alert_mgr.register_alert(sb, critical_alert)
    retention_mgr.apply_policy(sb, "compliance")
```

---

## Utilities

### 1. Serialization (StatebitsSerializer)

Save and load statebits in various formats.

```python
from statebits import StatebitsSerializer

# JSON
json_data = StatebitsSerializer.to_json(statebit)
restored = StatebitsSerializer.from_json(json_data)

# Pickle
StatebitsSerializer.to_pickle(statebit, "state.pkl")
loaded = StatebitsSerializer.from_pickle("state.pkl")

# CSV export
StatebitsSerializer.to_csv(statebit, "history.csv")
```

### 2. Analysis (StatebitsAnalyzer)

Analyze patterns and trends.

```python
from statebits import StatebitsAnalyzer

analyzer = StatebitsAnalyzer()

# Analyze transitions
analysis = analyzer.analyze_transitions(statebit)
print(f"Average confidence: {analysis['average_confidence']}")
print(f"Tag distribution: {analysis['tag_distribution']}")

# Detect patterns
patterns = analyzer.detect_patterns(statebit)
print(f"Trends: {patterns['trends']}")

# Compare statebits
similarity = analyzer.compare_statebits(statebit1, statebit2)
```

### 3. Validation (StatebitsValidator)

Validate state transitions and integrity.

```python
from statebits import StatebitsValidator

validator = StatebitsValidator()

# Validate transition
is_valid = validator.validate_transition(statebit, new_value, reason)

# Validate merge
can_merge = validator.validate_merge(statebit1, statebit2)

# Check integrity
integrity = validator.check_integrity(statebit)
```

### 4. Comparison (StatebitsComparator)

Compare statebits and find differences.

```python
from statebits import StatebitsComparator

comparator = StatebitsComparator()

# Compare two statebits
diff = comparator.compare(statebit1, statebit2)
print(f"Differences: {diff['differences']}")
print(f"Similarity: {diff['similarity_score']}")

# Find divergence point
divergence = comparator.find_divergence(statebit1, statebit2)
```

### 5. Visualization

Visualize state history and patterns.

```python
from statebits import visualization

# Plot state history
visualization.plot_history(statebit, output="history.png")

# Plot confidence over time
visualization.plot_confidence(statebit, output="confidence.png")

# Network visualization
visualization.plot_network(network, output="network.png")

# Cluster visualization
visualization.plot_clusters(clusterer, statebit, output="clusters.png")
```

---

## Configuration & Monitoring

### 1. Configuration System

Configure Statebits globally.

```python
from statebits import configure, get_config, get_setting, set_setting

# Configure settings
configure(
    max_history_size=1000,
    auto_prune_history=True,
    default_confidence=0.8,
    enable_integrity_checks=True,
    timestamp_precision=6
)

# Get configuration
config = get_config()

# Get/set individual settings
max_history = get_setting('max_history_size')
set_setting('default_confidence', 0.85)
```

### 2. Logging System

Comprehensive logging for debugging.

```python
from statebits import get_logger, set_log_level, add_file_logging
import logging

# Get logger
logger = get_logger()

# Set log level
set_log_level(logging.DEBUG)

# Add file logging
add_file_logging("statebits.log")

# Logs are automatically generated for all operations
```

### 3. Performance Monitoring

Track performance metrics.

```python
from statebits import get_monitor, monitor_performance

# Get monitor
monitor = get_monitor()

# Decorate functions
@monitor_performance("custom_operation")
def my_function():
    # Your code
    pass

# Print performance report
monitor.print_report()

# Get specific stats
stats = monitor.get_stats("custom_operation")
print(f"Average time: {stats['avg_time']:.4f}s")
print(f"Total calls: {stats['count']}")
```

### 4. Error Handling

Structured error codes and messages.

```python
from statebits import ErrorCode, format_error_message

try:
    statebit.transition(new_value, reason)
except TransitionError as e:
    error_msg = format_error_message(
        ErrorCode.TRANSITION_FAILED,
        details=str(e)
    )
    print(error_msg)
```

### 5. CLI Tool

Command-line interface for common operations.

```bash
# Analyze a statebit
statebits analyze state.json

# Visualize history
statebits visualize state.json --output graph.png

# Validate integrity
statebits validate state.json

# Export to CSV
statebits export state.json --format csv --output history.csv

# Compare statebits
statebits compare state1.json state2.json
```

---

## Installation

```bash
# Basic installation
pip install statebits

# With specific features
pip install statebits[async_support]
pip install statebits[distributed]
pip install statebits[streaming]
pip install statebits[graphql]
pip install statebits[timeseries]
pip install statebits[encryption]
pip install statebits[visualization]
pip install statebits[ml]
pip install statebits[enterprise]

# All features
pip install statebits[all]
```

---

## Dependencies

### Core (Required)
- pydantic>=2.0.0
- typing-extensions>=4.0.0

### Optional Features
- **Async**: Built into Python 3.8+
- **Distributed**: redis>=4.5.0
- **Streaming**: websockets>=11.0, msgpack>=1.0.0
- **GraphQL**: strawberry-graphql[fastapi]>=0.200.0
- **Time-series**: influxdb-client>=1.36.0, psycopg2-binary>=2.9.0
- **Encryption**: cryptography>=41.0.0
- **Visualization**: matplotlib>=3.5.0, networkx>=2.8.0
- **ML/AI**: torch>=2.0.0, numpy>=1.21.0, scikit-learn>=1.0.0, transformers>=4.30.0, shap>=0.42.0
- **Enterprise**: fastapi>=0.100.0, uvicorn>=0.23.0, boto3>=1.28.0, pyjwt>=2.8.0

---

## Performance Considerations

### Memory Usage
- Basic Statebit: ~1-5 KB per transition
- Collections: ~10-50 KB for 100 statebits
- ML Models: ~10-100 MB depending on size
- Distributed: Minimal (Redis handles storage)

### Speed
- Transition: <1ms
- Query: <10ms for 1000 transitions
- Serialization: <100ms for 1000 transitions
- ML Training: 5-20 seconds depending on model

### Scalability
- Single statebit: Millions of transitions
- Collections: Thousands of statebits
- Distributed: Unlimited (Redis cluster)
- ML: Optimized for 20-1000 transitions

---

## Best Practices

1. **Use appropriate confidence levels** - Be consistent
2. **Add meaningful reasons** - Explain why changes happen
3. **Tag transitions** - Makes querying easier
4. **Use collections** - Group related statebits
5. **Enable integrity checks** - Catch corruption early
6. **Monitor performance** - Track bottlenecks
7. **Use async for I/O** - Better concurrency
8. **Encrypt sensitive data** - Security first
9. **Start with NLExplainer** - No ML dependencies
10. **Test with AutoML** - Quick prototyping

---

## Support

- **Documentation**: https://statebits.xyz/docs
- **Repository**: https://github.com/semonkhan/statebits
- **Issues**: https://github.com/semonkhan/statebits/issues
- **Email**: semon.2444@gmail.com

---

## License

MIT License - See LICENSE file for details.
