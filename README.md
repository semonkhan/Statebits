<div align="center">

<img src="https://img.shields.io/badge/version-0.2.0-6366f1?style=for-the-badge&labelColor=0f0f0f" alt="Version">
<img src="https://img.shields.io/badge/python-3.8+-3b82f6?style=for-the-badge&labelColor=0f0f0f&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/license-MIT-10b981?style=for-the-badge&labelColor=0f0f0f" alt="License">
<img src="https://img.shields.io/badge/PyPI-statebits-f59e0b?style=for-the-badge&labelColor=0f0f0f&logo=pypi&logoColor=white" alt="PyPI">

<br/><br/>

```
███████╗████████╗ █████╗ ████████╗███████╗██████╗ ██╗████████╗███████╗
██╔════╝╚══██╔══╝██╔══██╗╚══██╔══╝██╔════╝██╔══██╗██║╚══██╔══╝██╔════╝
███████╗   ██║   ███████║   ██║   █████╗  ██████╔╝██║   ██║   ███████╗
╚════██║   ██║   ██╔══██║   ██║   ██╔══╝  ██╔══██╗██║   ██║   ╚════██║
███████║   ██║   ██║  ██║   ██║   ███████╗██████╔╝██║   ██║   ███████║
╚══════╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═════╝ ╚═╝   ╚═╝   ╚══════╝
```

### **Causal computing for transparent, explainable state management**

*Every state change. Every reason. Every time.*

<br/>

[📦 Install](#installation) · [⚡ Quick Start](#quick-start) · [🧠 ML/AI](#mlai-integration) · [🏢 Enterprise](#enterprise-features) · [📖 Docs](https://statebits.xyz/docs)

</div>

---

## What is Statebits?

Traditional state management treats changes as black boxes — values appear, disappear, and mutate with no record of *why*. **Statebits changes that.**

Every transition carries a reason, a confidence score, a timestamp, and full context. Your state becomes a story you can read, audit, query, and predict.

```python
from statebits import Statebit

mood = Statebit(identity="user_mood", initial_value="neutral")
mood.transition("happy",   "User received good news", confidence=0.90)
mood.transition("excited", "User won a prize",        confidence=0.95)

print(mood.explain())  # Full causal history, human-readable
```

<br/>

## Why Statebits?

| Traditional State | Statebits |
|---|---|
| `x = 42` — no context | `x → 42` with reason, confidence, timestamp |
| Debugging is guesswork | Full transition history to replay |
| Compliance is a nightmare | Built-in audit trail with integrity checks |
| ML feels bolted on | First-class LSTM, AutoML, anomaly detection |
| One machine, one state | Redis-backed distributed state out of the box |

<br/>

## Installation

```bash
pip install statebits              # Core
pip install statebits[ml]          # + LSTM, AutoML, anomaly detection, clustering
pip install statebits[enterprise]  # + RBAC, multi-tenancy, audit logging
pip install statebits[all]         # Everything
```

<details>
<summary>Full install options</summary>

```bash
pip install statebits[async_support]  # Async/await support
pip install statebits[distributed]    # Redis-backed distributed state
pip install statebits[streaming]      # WebSocket real-time streaming
pip install statebits[graphql]        # GraphQL API via FastAPI
pip install statebits[timeseries]     # InfluxDB / TimescaleDB backends
pip install statebits[encryption]     # AES-256 encrypted state
pip install statebits[visualization]  # Charts and graph export
```

</details>

<br/>

## Quick Start

### Basic state with full causal tracking

```python
from statebits import Statebit, ConfidenceLevel

temperature = Statebit(identity="room_temp", initial_value=20.0)

temperature.transition(22.0, "Heater turned on",  confidence=ConfidenceLevel.HIGH)
temperature.transition(25.0, "Target reached",    confidence=ConfidenceLevel.VERY_HIGH)
temperature.transition(24.0, "Slight cooling",    confidence=0.85)

# Query history
high_confidence = temperature.get_transitions_by_confidence(0.9)
stats = temperature.get_statistics()

# Rollback if needed
temperature.rollback(steps=1)
```

### Fork → test → merge

```python
# Non-destructive scenario testing
simulation = account.fork(reason="Testing withdrawal scenario")
simulation.transition(500, "Simulated withdrawal")

# Merge back only if simulation passed
account.merge(simulation, strategy='latest')
```

### Observers and alerts

```python
def alert_on_high_load(statebit, transition):
    if transition.to_value > 0.8:
        send_alert(f"⚠️ High CPU: {transition.to_value:.0%}")

cpu = Statebit(identity="cpu_load", initial_value=0.2)
cpu.add_observer(alert_on_high_load)
```

<br/>

## Core Features

<table>
<tr>
<td width="50%">

**🔍 Transparent Transitions**
Every change tracked with reason, confidence, timestamp, tags, and context.

**📦 Collections & Batch Ops**
Group related statebits; apply transitions across all at once.

**🌿 Fork & Merge**
Test scenarios on isolated forks; merge back when satisfied.

**⏪ Rollback**
Undo the last N transitions with a single call.

</td>
<td width="50%">

**🔒 Freeze & Lock**
Prevent mutations temporarily or permanently.

**🔔 Observers**
React to transitions in real-time with custom callbacks.

**💾 Serialization**
Export to JSON, CSV, or Pickle; restore with full fidelity.

**📊 Analysis**
Pattern detection, trend analysis, and statistical summaries.

</td>
</tr>
</table>

<br/>

## Enhanced Features `v0.2.0`

### ⚡ Async Support

```python
from statebits import AsyncStatebit
import asyncio

async def main():
    sb = AsyncStatebit(identity="price", initial_value=100.0)
    await sb.transition(105.0, "Market moved up", confidence=0.88)

asyncio.run(main())
```

### 🌐 Distributed State (Redis)

```python
from statebits import DistributedStatebit

async def main():
    sb = DistributedStatebit(
        identity="global_config",
        redis_url="redis://localhost:6379",
        initial_value={"feature_flags": {}}
    )
    await sb.connect()
    await sb.transition({"feature_flags": {"v2": True}}, "Feature flag enabled")
    await sb.disconnect()
```

### 📡 Real-time Streaming

```python
from statebits import StatebitsWebSocketServer

server = StatebitsWebSocketServer(host="0.0.0.0", port=8765)
server.register_statebit(my_statebit)
await server.start()  # Stream transitions to any WebSocket client
```

### 🔌 GraphQL API

```python
from statebits import create_graphql_router
from fastapi import FastAPI

app = FastAPI()
app.include_router(create_graphql_router(collection), prefix="/graphql")
```

### 🛡️ Encryption

```python
from statebits import EncryptedStatebit, EncryptionManager

encryption = EncryptionManager(key_derivation_password="secret")
sensitive = EncryptedStatebit(
    identity="patient_record",
    initial_value={"diagnosis": "..."},
    encryption_manager=encryption
)
```

<br/>

## ML/AI Integration

> **No ML dependency required to get started.** `NLExplainer` works out of the box. Heavier models need `pip install statebits[ml]`.

### 💬 Natural Language Explanations

```python
from statebits import NLExplainer

explainer = NLExplainer()
print(explainer.summarize_history(sb))  # Human-readable summary
print(explainer.generate_explanation(sb))  # Full causal narrative
```

### 🔮 LSTM/Transformer Prediction

```python
from statebits import SequencePredictor

predictor = SequencePredictor(model_type="lstm")
predictor.train(sb, epochs=50)

prediction = predictor.predict(sb)
print(f"Next value: {prediction.predicted_value}  (confidence: {prediction.confidence:.2f})")
```

### 🚨 Anomaly Detection

```python
from statebits import AnomalyDetector

detector = AnomalyDetector(contamination=0.05)
detector.fit(sb)

result = detector.detect(sb, transition_index=-1)
if result.is_anomaly:
    print(f"⚠️ Anomaly score: {result.anomaly_score:.4f}")
```

### 🤖 AutoML

```python
from statebits import AutoMLPredictor

automl = AutoMLPredictor()
results = automl.auto_select(sb)         # Tests all available models
prediction = automl.predict(sb)

print(f"Best model: {results['best_model']}")
print(f"Predicted:  {prediction.predicted_value}")
```

### 🧬 Reinforcement Learning

```python
from statebits import RLAgent

agent = RLAgent(state_space_size=20, action_space_size=5)

for episode in range(100):
    state_idx = agent.get_state_index(sb)
    action    = agent.choose_action(state_idx)
    reward    = apply_action(sb, action)
    agent.update(state_idx, action, reward, agent.get_state_index(sb))

optimal = agent.get_optimal_action(sb)
```

<details>
<summary>Full ML feature list</summary>

| Feature | Class | Description |
|---|---|---|
| NL Explanations | `NLExplainer` | No ML deps needed; summarizes history in plain English |
| Sequence Prediction | `SequencePredictor` | LSTM and Transformer models |
| Anomaly Detection | `AnomalyDetector` | Isolation Forest |
| Clustering | `StateClusterer` | K-Means and DBSCAN |
| AutoML | `AutoMLPredictor` | Automatically selects and tunes the best model |
| Explainable AI | `ExplainableAI` | SHAP-based feature importance |
| Reinforcement Learning | `RLAgent` | Q-learning for optimal transition policies |

</details>

<br/>

## Enterprise Features

```python
# Multi-tenancy
from statebits import MultiTenantManager, TenantContext

manager = MultiTenantManager()
tenant  = manager.create_tenant("acme_corp")

with TenantContext(tenant.tenant_id):
    sb = Statebit(identity="revenue", initial_value=0)

# Role-Based Access Control
from statebits import AccessControlManager, Permission

ac = AccessControlManager()
ac.create_user("alice", roles=["admin"])
ac.protect(sb, owner="alice")

if ac.check_permission("alice", sb, Permission.WRITE):
    sb.transition(1_000_000, "Q4 revenue", confidence=1.0)

# Audit Logging
from statebits import AuditLogger

logger = AuditLogger(storage="file")
logger.attach(sb)
report = logger.generate_compliance_report(sb.identity)

# Monitoring Dashboard
from statebits import MonitoringDashboard

dashboard = MonitoringDashboard(port=8080)
dashboard.register(sb)
await dashboard.start()  # Web UI at http://localhost:8080
```

<br/>

## Use Cases

<table>
<tr>
<th>Domain</th>
<th>What Statebits solves</th>
</tr>
<tr>
<td>🏦 <b>Finance</b></td>
<td>Immutable audit trails for transactions, anomaly detection for fraud, AutoML for risk scoring</td>
</tr>
<tr>
<td>🏥 <b>Healthcare</b></td>
<td>Patient state monitoring with full context, compliance reporting, vitals anomaly detection</td>
</tr>
<tr>
<td>🌡️ <b>IoT</b></td>
<td>Distributed device state via Redis, LSTM sensor prediction, real-time WebSocket streaming</td>
</tr>
<tr>
<td>🤖 <b>ML Ops</b></td>
<td>Model training tracking, SHAP-based prediction explanation, experiment management</td>
</tr>
<tr>
<td>🚚 <b>Supply Chain</b></td>
<td>End-to-end shipment tracking with complete transparency and delay prediction</td>
</tr>
</table>

<br/>

## CLI

```bash
statebits analyze   state.json                    # Statistical analysis
statebits visualize state.json --output graph.png # Export history graph
statebits validate  state.json                    # Integrity check
statebits export    state.json --format csv       # Convert format
statebits compare   state1.json state2.json       # Diff two statebits
```

<br/>

## Performance

| Operation | Benchmark |
|---|---|
| Single transition | `< 1ms` |
| Query over 1,000 transitions | `< 10ms` |
| ML model training | `5–20 seconds` |
| Scale | Millions of transitions |

**Security**: AES-256 encryption · SHA integrity checksums · Thread-safe · Secure key management

<br/>

## Project Structure

```
statebits/
├── core.py            # Statebit, StateTransition, collections
├── advanced.py        # Learning, Temporal, Persistent, Network, Scheduler
├── async_support.py   # AsyncStatebit
├── distributed.py     # Redis-backed DistributedStatebit
├── streaming.py       # WebSocket server
├── graphql_api.py     # GraphQL via Strawberry + FastAPI
├── timeseries.py      # InfluxDB / TimescaleDB backends
├── encryption.py      # AES-256 EncryptedStatebit
├── ml_integration.py  # LSTM, AutoML, anomaly, clustering, RL, SHAP
├── utils.py           # Serializer, Analyzer, Validator, Comparator
├── config.py          # Global configuration
└── performance.py     # Monitoring and profiling
```

<br/>

## Coverage

```
34 working examples  ·  100+ test cases  ·  49+ major features
```

Tests span core, async, distributed, streaming, GraphQL, time-series, encryption, ML, and backward compatibility.

<br/>

## Contributing

Contributions are welcome — bug fixes, new features, docs improvements, or example scripts.

See [CONTRIBUTING.md](CONTRIBUTING.md) to get started.

<br/>

## Links

| | |
|---|---|
| 🌐 Homepage | https://statebits.xyz |
| 📖 Documentation | https://statebits.xyz/docs |
| 📦 PyPI | https://pypi.org/project/statebits/ |
| 🐛 Issues | https://github.com/semonkhan/statebits/issues |
| 💬 Repository | https://github.com/semonkhan/statebits |

<br/>

## License

MIT © [Semon Khan](mailto:semon.2444@gmail.com)

---

<div align="center">

*Statebits — because every change deserves an explanation.*

</div>
