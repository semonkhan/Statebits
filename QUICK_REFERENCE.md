# Statebits Quick Reference

Fast reference for common operations.

## Installation

```bash
pip install statebits              # Basic
pip install statebits[ml]          # With ML/AI
pip install statebits[enterprise]  # With Enterprise
pip install statebits[all]         # Everything
```

## Basic Usage

```python
from statebits import Statebit

# Create
sb = Statebit(identity="my_state", initial_value=0)

# Transition
sb.transition(1, "Changed to 1", confidence=0.9)

# Get value
print(sb.value)  # 1

# Get history
for t in sb.history:
    print(f"{t.from_value} → {t.to_value}: {t.reason}")
```

## Common Operations

### Confidence Levels
```python
from statebits import ConfidenceLevel

sb.transition(2, "High confidence", confidence=ConfidenceLevel.HIGH)
```

### Collections
```python
from statebits import StatebitsCollection

collection = StatebitsCollection(name="sensors")
collection.add(sensor1)
collection.add(sensor2)
stats = collection.get_collection_statistics()
```

### Forking & Merging
```python
fork = sb.fork(reason="Testing")
fork.transition(100, "Test change")
sb.merge(fork, strategy='latest')
```

### Rollback
```python
sb.rollback(steps=1)  # Undo last transition
```

### Freeze
```python
sb.freeze()    # Prevent changes
sb.unfreeze()  # Allow changes
```

### Observers
```python
def on_change(statebit, transition):
    print(f"Changed to {transition.to_value}")

sb.add_observer(on_change)
```

### Batch Operations
```python
transitions = [
    {'new_value': i, 'reason': f'Batch {i}', 'confidence': 0.9}
    for i in range(10)
]
sb.batch_transition(transitions)
```

### Querying
```python
# By predicate
high = sb.query(lambda t: t.to_value > 100)

# By tag
critical = sb.get_transitions_by_tag('critical')

# By confidence
confident = sb.get_transitions_by_confidence(0.8)

# Statistics
stats = sb.get_statistics()
```

## Serialization

```python
from statebits import StatebitsSerializer

# JSON
json_str = StatebitsSerializer.to_json(sb)
restored = StatebitsSerializer.from_json(json_str)

# Pickle
StatebitsSerializer.to_pickle(sb, "state.pkl")
loaded = StatebitsSerializer.from_pickle("state.pkl")

# CSV
StatebitsSerializer.to_csv(sb, "history.csv")
```

## Async Support

```python
from statebits import AsyncStatebit
import asyncio

async def main():
    sb = AsyncStatebit(identity="async", initial_value=0)
    await sb.transition(1, "Async change", confidence=0.9)
    print(sb.value)

asyncio.run(main())
```

## Distributed State

```python
from statebits import DistributedStatebit

async def main():
    sb = DistributedStatebit(
        identity="shared",
        redis_url="redis://localhost:6379",
        initial_value=0
    )
    await sb.connect()
    await sb.transition(1, "Distributed change")
    await sb.disconnect()

asyncio.run(main())
```

## ML/AI Features

### Natural Language Explanations
```python
from statebits import NLExplainer

explainer = NLExplainer()
explanation = explainer.generate_explanation(sb)
summary = explainer.summarize_history(sb)
```

### LSTM Prediction
```python
from statebits import SequencePredictor

predictor = SequencePredictor(model_type="lstm")
predictor.train(sb, epochs=50)
prediction = predictor.predict(sb)
print(f"Predicted: {prediction.predicted_value}")
```

### Anomaly Detection
```python
from statebits import AnomalyDetector

detector = AnomalyDetector(contamination=0.1)
detector.fit(sb)
result = detector.detect(sb, transition_index=-1)
print(f"Is anomaly: {result.is_anomaly}")
```

### Clustering
```python
from statebits import StateClusterer

clusterer = StateClusterer(n_clusters=3)
clusterer.fit(sb)
clusters = clusterer.get_all_clusters(sb)
```

### AutoML
```python
from statebits import AutoMLPredictor

automl = AutoMLPredictor()
results = automl.auto_select(sb)
prediction = automl.predict(sb)
print(f"Best model: {results['best_model']}")
```

### Reinforcement Learning
```python
from statebits import RLAgent

agent = RLAgent(state_space_size=20, action_space_size=5)
state_idx = agent.get_state_index(sb)
action = agent.choose_action(state_idx)
agent.update(state_idx, action, reward, next_state_idx)
```

## Configuration

```python
from statebits import configure

configure(
    max_history_size=1000,
    default_confidence=0.8,
    enable_integrity_checks=True
)
```

## Logging

```python
from statebits import get_logger, set_log_level
import logging

logger = get_logger()
set_log_level(logging.DEBUG)
```

## Performance Monitoring

```python
from statebits import get_monitor, monitor_performance

@monitor_performance("my_operation")
def my_function():
    pass

monitor = get_monitor()
monitor.print_report()
```

## CLI Commands

```bash
# Analyze
statebits analyze state.json

# Visualize
statebits visualize state.json --output graph.png

# Validate
statebits validate state.json

# Export
statebits export state.json --format csv

# Compare
statebits compare state1.json state2.json
```

## Error Handling

```python
from statebits import TransitionError, IntegrityError

try:
    sb.transition(new_value, reason)
except TransitionError as e:
    print(f"Transition failed: {e}")
except IntegrityError as e:
    print(f"Integrity check failed: {e}")
```

## Common Patterns

### State Machine
```python
class StateMachine:
    def __init__(self):
        self.state = Statebit(identity="machine", initial_value="idle")
    
    def start(self):
        self.state.transition("running", "Started", confidence=1.0)
    
    def stop(self):
        self.state.transition("idle", "Stopped", confidence=1.0)
```

### Audit Trail
```python
account = Statebit(identity="account_123", initial_value=1000.0)
account.transition(1500.0, "Deposit: Wire transfer", confidence=1.0, tags=['deposit'])
account.transition(1450.0, "Withdrawal: ATM", confidence=1.0, tags=['withdrawal'])

# Full audit trail
print(account.explain(format='text'))
```

### Monitoring
```python
cpu = Statebit(identity="cpu_load", initial_value=0.2)

def alert_on_high_load(statebit, transition):
    if transition.to_value > 0.8:
        send_alert(f"High CPU: {transition.to_value}")

cpu.add_observer(alert_on_high_load)
```

### ML Pipeline
```python
from statebits import NLExplainer, AnomalyDetector, AutoMLPredictor

# 1. Explain
explainer = NLExplainer()
summary = explainer.summarize_history(sb)

# 2. Detect anomalies
detector = AnomalyDetector()
detector.fit(sb)

# 3. Predict
automl = AutoMLPredictor()
automl.auto_select(sb)
prediction = automl.predict(sb)
```

## Enterprise Features

### Multi-tenancy
```python
from statebits import MultiTenantManager

manager = MultiTenantManager()
tenant = manager.create_tenant("acme_corp")

with TenantContext(tenant.tenant_id):
    sb = Statebit(identity="data", initial_value=100)
```

### Access Control
```python
from statebits import AccessControlManager, Permission

ac = AccessControlManager()
ac.create_user("alice", roles=["admin"])
ac.protect(sb, owner="alice")

if ac.check_permission("alice", sb, Permission.WRITE):
    sb.transition(150, "Update", confidence=0.9)
```

### Audit Logging
```python
from statebits import AuditLogger

logger = AuditLogger(storage="file")
logger.attach(sb)

# Transitions automatically logged
report = logger.generate_compliance_report(sb.identity)
```

### Backup/Restore
```python
from statebits import BackupManager

backup_mgr = BackupManager()
backup_mgr.register(sb)

backup_id = await backup_mgr.create_backup("manual")
restored = await backup_mgr.restore_backup(backup_id)
```

### Monitoring Dashboard
```python
from statebits import MonitoringDashboard

dashboard = MonitoringDashboard(port=8080)
dashboard.register(sb)
await dashboard.start()
```

### Alerting
```python
from statebits import AlertingSystem, Alert

alerts = AlertingSystem()
alerts.register(sb, Alert(name="high_value", threshold=100))
```

### Data Retention
```python
from statebits import DataRetentionManager, RetentionPolicy

retention = DataRetentionManager()
retention.apply_policy(sb, RetentionPolicy(retention_days=365))
await retention.run_retention_check()
```

## Tips

1. **Use meaningful reasons** - Explain why changes happen
2. **Tag transitions** - Makes querying easier
3. **Set appropriate confidence** - Be honest about uncertainty
4. **Enable integrity checks** - Catch corruption early
5. **Use collections** - Group related statebits
6. **Monitor performance** - Track bottlenecks
7. **Start with NLExplainer** - No ML dependencies needed
8. **Use AutoML first** - Quick prototyping
9. **Encrypt sensitive data** - Security first
10. **Test with examples** - Learn from working code

## Resources

- **Full Documentation**: [FEATURES.md](FEATURES.md)
- **Examples**: `examples/` directory
- **Tests**: `tests/` directory
- **Repository**: https://github.com/semonkhan/statebits
- **Issues**: https://github.com/semonkhan/statebits/issues

## Support

Email: semon.2444@gmail.com
