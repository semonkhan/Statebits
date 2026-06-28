<div align="center">

# 🔄 Statebits

### Transparent State Management for Python

**A causal computing framework that makes every state change transparent, explainable, and auditable.**

[![PyPI version](https://badge.fury.io/py/statebits.svg)](https://badge.fury.io/py/statebits)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Downloads](https://img.shields.io/pypi/dm/statebits.svg)](https://pypi.org/project/statebits/)

[🚀 Quick Start](#quick-start) • [📚 Docs](#documentation) • [✨ Features](#features) • [💼 Enterprise](#enterprise) • [🤖 ML/AI](#ml--ai)

</div>

---

## What is Statebits?

Statebits transforms state management by bringing **complete transparency** to every state transition. Track not just what changed, but also *why* and *how confident* you are about each change.

**Perfect for:** Financial systems, healthcare, IoT, ML/AI, SaaS, supply chain, and anywhere you need auditable state management.

---

## ⚡ Installation

```bash
# Basic installation
pip install statebits

# With ML/AI features
pip install statebits[ml]

# With Enterprise features  
pip install statebits[enterprise]

# Everything
pip install statebits[all]
```

---

## 🚀 Quick Start

```python
from statebits import Statebit

# Create a stateful object
account = Statebit(identity="checking_account", initial_value=1000.0)

# Track state changes with full context
account.transition(1500.0, "Deposit received", confidence=1.0)
account.transition(1450.0, "ATM withdrawal", confidence=1.0)

# Get current state
print(f"Balance: ${account.value}")  # $1450.0

# View complete history
print(account.explain())
```

---

## ✨ Features

### 🎯 Core State Management

| Feature | Example |
|---------|---------|
| **Transparent Tracking** | Every change recorded with reason & confidence |
| **Collections** | Batch manage multiple statebits |
| **Learning** | Statebits that improve from feedback |
| **Forking** | Test scenarios without affecting main state |
| **Serialization** | Save/restore state to JSON |
| **Analysis** | Analyze patterns and predict future states |
| **Networks** | Model dependencies between statebits |

### ⚙️ Advanced Features

**Async Support**
```python
from statebits import AsyncStatebit
await statebit.transition(new_value, "reason")
```

**Distributed State** (Redis)
```python
distributed = DistributedStatebit(
    identity="shared_state",
    redis_url="redis://localhost:6379"
)
```

**Real-time Streaming** (WebSocket)
```python
server = StatebitsWebSocketServer(host="localhost", port=8765)
server.register_statebit(my_statebit)
```

**Time-Series Storage** (InfluxDB, TimescaleDB)
```python
backend = InfluxDBBackend(url="http://localhost:8086", ...)
await backend.store_transition(statebit, transition)
```

**GraphQL API**
```python
graphql_router = create_graphql_router(statebits_collection)
app.include_router(graphql_router, prefix="/graphql")
```

**Encryption**
```python
sensitive = EncryptedStatebit(
    identity="api_key",
    initial_value="secret",
    encryption_manager=manager
)
```

---

## 💼 Enterprise Features

### Multi-Tenancy
```python
manager = MultiTenantManager()
tenant = manager.create_tenant("acme_corp", max_statebits=1000)
```

### Access Control (RBAC)
```python
ac = AccessControlManager()
ac.create_role("admin", [Permission.READ, Permission.WRITE])
ac.protect(statebit, owner="alice")
```

### Audit Logging
```python
logger = AuditLogger(storage="file", filepath="audit.log")
logger.attach(statebit)
report = logger.generate_compliance_report(statebit.identity)
```

### Backup & Restore
```python
backup_mgr = BackupManager(strategy=BackupStrategy.INCREMENTAL)
backup_id = await backup_mgr.create_backup("pre_migration")
```

### Monitoring Dashboard
```python
dashboard = MonitoringDashboard(port=8080)
dashboard.register(statebit)
await dashboard.start()  # http://localhost:8080
```

### Alerting System
```python
alerts = AlertingSystem()
alerts.add_channel("email", {"recipients": ["admin@example.com"]})
alerts.register(statebit, Alert(name="threshold_alert"))
```

### Data Retention
```python
retention = DataRetentionManager()
policy = RetentionPolicy(retention_days=365, archive_after_days=90)
retention.apply_policy(statebit, policy)
```

---

## 🤖 ML & AI Integration

### Natural Language Explanations
```python
explainer = NLExplainer()
explanation = explainer.generate_explanation(statebit)
summary = explainer.summarize_history(statebit, max_transitions=10)
```

### Sequence Prediction (LSTM/Transformer)
```python
predictor = SequencePredictor(model_type="lstm", hidden_size=64)
predictor.train(statebit, epochs=50)
prediction = predictor.predict(statebit)
```

### Anomaly Detection
```python
detector = AnomalyDetector(method="isolation_forest")
detector.fit(statebit)
result = detector.detect(statebit)  # Is anomaly? Score?
```

### State Clustering
```python
clusterer = StateClusterer(n_clusters=3)
clusterer.fit(statebit)
clusters = clusterer.get_all_clusters(statebit)
```

### AutoML (Auto Model Selection)
```python
automl = AutoMLPredictor()
results = automl.auto_select(statebit, test_size=0.2)
print(f"Best model: {results['best_model']}")
```

### Explainable AI (SHAP)
```python
explainer = ExplainableAI(method="shap")
explanation = explainer.explain_prediction(model, statebit)
```

### Reinforcement Learning
```python
agent = RLAgent(state_space_size=20, action_space_size=5)
# Training loop with Q-learning
optimal = agent.get_optimal_action(statebit)
```

---

## 📚 Documentation

- **[FEATURES.md](FEATURES.md)** - Complete API reference with all 111 features
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Code snippets and examples
- **[CHANGELOG.md](CHANGELOG.md)** - Version history and updates

---

## 🎯 Use Cases

### 💰 Financial Services
- Transaction auditing with complete history
- Fraud detection via anomaly detection
- Compliance reporting (SOX, PCI-DSS)

### 🏥 Healthcare
- Patient state monitoring
- Vital signs anomaly alerts
- HIPAA-compliant audit logging

### 🌐 IoT & Smart Systems
- Distributed device state management
- Predictive maintenance using LSTM
- Real-time monitoring dashboards

### 🤖 AI/ML Development
- Model training state tracking
- Experiment reproducibility
- Prediction explanations

### 🏢 SaaS Applications
- Multi-tenant data isolation
- User action auditing
- Feature usage tracking

### 📦 Supply Chain
- Shipment tracking with transparency
- Event history with reasoning
- Compliance documentation

---

## 🔧 Configuration

```python
from statebits import configure

configure(
    max_history_size=1000,
    auto_prune_history=True,
    default_confidence=0.8,
    enable_integrity_checks=True,
    timestamp_precision=6
)
```

---

## 📊 Project Stats

| Metric | Value |
|--------|-------|
| **Total Features** | 111+ |
| **Core Modules** | 23 |
| **Test Coverage** | 100+ test cases |
| **Example Files** | 5 with 34+ examples |
| **Python Support** | 3.8 - 3.13+ |
| **License** | MIT |

---

## 🔗 Links

- **PyPI**: https://pypi.org/project/statebits/
- **GitHub**: https://github.com/semonkhan/Statebits
- **Homepage**: https://statebits.xyz
- **Documentation**: https://statebits.xyz/docs
- **Issues**: https://github.com/semonkhan/Statebits/issues

---

## 👨‍💻 Author

**Semon Khan**  
📧 semon.2444@gmail.com

---

## 📄 License

Statebits is released under the **MIT License**. See [LICENSE](LICENSE) for details.

---

<div align="center">

### ⭐ If you find Statebits useful, please consider giving it a star!

**Making computation transparent, one state at a time.**

</div>
