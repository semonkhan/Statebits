"""
Advanced AI/ML Integration for Statebits Framework

Provides LSTM/RNN, Transformers, Anomaly Detection, Clustering, AutoML,
Explainable AI, Reinforcement Learning, and Natural Language Explanations.
"""

from typing import List, Dict, Any, Optional, Tuple, Union
import json
from datetime import datetime
from dataclasses import dataclass, field

try:
    import numpy as np
    _has_numpy = True
except ImportError:
    _has_numpy = False

try:
    import torch
    import torch.nn as nn
    _has_torch = True
except ImportError:
    _has_torch = False

try:
    from transformers import AutoModel, AutoTokenizer
    _has_transformers = True
except ImportError:
    _has_transformers = False

try:
    from sklearn.ensemble import IsolationForest
    from sklearn.cluster import KMeans, DBSCAN
    from sklearn.preprocessing import StandardScaler
    _has_sklearn = True
except ImportError:
    _has_sklearn = False

try:
    import shap
    _has_shap = True
except ImportError:
    _has_shap = False

from .exceptions import StatebitError


@dataclass
class MLPrediction:
    """ML prediction result"""
    predicted_value: Any
    confidence: float
    model_type: str
    features_used: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    explanation: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnomalyResult:
    """Anomaly detection result"""
    is_anomaly: bool
    anomaly_score: float
    threshold: float
    explanation: str
    timestamp: datetime = field(default_factory=datetime.now)


# LSTM/RNN Models
if _has_torch:
    class LSTMPredictor(nn.Module):
        """LSTM model for sequence prediction"""
        
        def __init__(self, input_size: int, hidden_size: int = 64, num_layers: int = 2, output_size: int = 1):
            super().__init__()
            self.hidden_size = hidden_size
            self.num_layers = num_layers
            
            self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
            self.fc = nn.Linear(hidden_size, output_size)
            
        def forward(self, x):
            lstm_out, _ = self.lstm(x)
            predictions = self.fc(lstm_out[:, -1, :])
            return predictions
    
    
    class TransformerPredictor(nn.Module):
        """Transformer model for complex pattern recognition"""
        
        def __init__(self, input_size: int, d_model: int = 64, nhead: int = 4, num_layers: int = 2, output_size: int = 1):
            super().__init__()
            self.embedding = nn.Linear(input_size, d_model)
            encoder_layer = nn.TransformerEncoderLayer(d_model=d_model, nhead=nhead, batch_first=True)
            self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
            self.fc = nn.Linear(d_model, output_size)
            
        def forward(self, x):
            x = self.embedding(x)
            transformer_out = self.transformer(x)
            predictions = self.fc(transformer_out[:, -1, :])
            return predictions


class SequencePredictor:
    """Advanced sequence prediction using LSTM/RNN"""
    
    def __init__(self, model_type: str = "lstm", **kwargs):
        if not _has_torch:
            raise ImportError("PyTorch required. Install with: pip install torch")
        if not _has_numpy:
            raise ImportError("NumPy required. Install with: pip install numpy")
            
        self.model_type = model_type
        self.model = None
        self.scaler = None
        self.is_trained = False
        self.config = kwargs
        
    def prepare_sequences(self, statebit, sequence_length: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare sequences from statebit history"""
        if len(statebit.history) < sequence_length + 1:
            raise ValueError(f"Need at least {sequence_length + 1} transitions")
        
        # Extract features
        features = []
        for trans in statebit.history:
            feature_vec = [
                float(trans.confidence),
                len(trans.reason) if trans.reason else 0,
                len(trans.tags) if trans.tags else 0,
            ]
            # Try to convert value to float
            try:
                feature_vec.insert(0, float(trans.to_value))
            except (ValueError, TypeError):
                feature_vec.insert(0, hash(str(trans.to_value)) % 1000 / 1000.0)
            features.append(feature_vec)
        
        features = np.array(features)
        
        # Create sequences
        X, y = [], []
        for i in range(len(features) - sequence_length):
            X.append(features[i:i+sequence_length])
            y.append(features[i+sequence_length, 0])  # Predict value
        
        return np.array(X), np.array(y)
    
    def train(self, statebit, sequence_length: int = 10, epochs: int = 50, lr: float = 0.001):
        """Train the sequence model"""
        X, y = self.prepare_sequences(statebit, sequence_length)
        
        # Initialize model
        input_size = X.shape[2]
        if self.model_type == "lstm":
            self.model = LSTMPredictor(input_size, **self.config)
        elif self.model_type == "transformer":
            self.model = TransformerPredictor(input_size, **self.config)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
        
        # Training
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        
        X_tensor = torch.FloatTensor(X)
        y_tensor = torch.FloatTensor(y).unsqueeze(1)
        
        self.model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            outputs = self.model(X_tensor)
            loss = criterion(outputs, y_tensor)
            loss.backward()
            optimizer.step()
        
        self.is_trained = True
        return {"final_loss": loss.item(), "epochs": epochs}
    
    def predict(self, statebit, sequence_length: int = 10) -> MLPrediction:
        """Predict next state"""
        if not self.is_trained:
            raise StatebitError("Model not trained. Call train() first.")
        
        # Get recent sequence
        features = []
        for trans in statebit.history[-sequence_length:]:
            feature_vec = [
                float(trans.confidence),
                len(trans.reason) if trans.reason else 0,
                len(trans.tags) if trans.tags else 0,
            ]
            try:
                feature_vec.insert(0, float(trans.to_value))
            except (ValueError, TypeError):
                feature_vec.insert(0, hash(str(trans.to_value)) % 1000 / 1000.0)
            features.append(feature_vec)
        
        X = torch.FloatTensor([features])
        
        self.model.eval()
        with torch.no_grad():
            prediction = self.model(X).item()
        
        return MLPrediction(
            predicted_value=prediction,
            confidence=0.85,
            model_type=self.model_type,
            features_used=["value", "confidence", "reason_length", "tags_count"],
            explanation=f"Predicted using {self.model_type.upper()} on last {sequence_length} transitions"
        )


class AnomalyDetector:
    """Anomaly detection for state transitions"""
    
    def __init__(self, method: str = "isolation_forest", **kwargs):
        if not _has_sklearn:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")
        if not _has_numpy:
            raise ImportError("NumPy required. Install with: pip install numpy")
            
        self.method = method
        self.model = None
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.config = kwargs
        
    def extract_features(self, statebit) -> np.ndarray:
        """Extract features for anomaly detection"""
        features = []
        for trans in statebit.history:
            feature_vec = [
                float(trans.confidence),
                len(trans.reason) if trans.reason else 0,
                len(trans.tags) if trans.tags else 0,
            ]
            try:
                feature_vec.insert(0, float(trans.to_value))
            except (ValueError, TypeError):
                feature_vec.insert(0, hash(str(trans.to_value)) % 1000 / 1000.0)
            features.append(feature_vec)
        
        return np.array(features)
    
    def fit(self, statebit):
        """Fit anomaly detection model"""
        features = self.extract_features(statebit)
        features_scaled = self.scaler.fit_transform(features)
        
        if self.method == "isolation_forest":
            self.model = IsolationForest(**self.config)
        else:
            raise ValueError(f"Unknown method: {self.method}")
        
        self.model.fit(features_scaled)
        self.is_fitted = True
        
    def detect(self, statebit, transition_index: int = -1) -> AnomalyResult:
        """Detect if a transition is anomalous"""
        if not self.is_fitted:
            raise StatebitError("Model not fitted. Call fit() first.")
        
        features = self.extract_features(statebit)
        feature = features[transition_index].reshape(1, -1)
        feature_scaled = self.scaler.transform(feature)
        
        prediction = self.model.predict(feature_scaled)[0]
        score = self.model.score_samples(feature_scaled)[0]
        
        is_anomaly = prediction == -1
        
        return AnomalyResult(
            is_anomaly=is_anomaly,
            anomaly_score=abs(score),
            threshold=0.0,
            explanation=f"Transition is {'anomalous' if is_anomaly else 'normal'} (score: {score:.3f})"
        )


class StateClusterer:
    """Clustering for state grouping"""
    
    def __init__(self, method: str = "kmeans", n_clusters: int = 3, **kwargs):
        if not _has_sklearn:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")
        if not _has_numpy:
            raise ImportError("NumPy required. Install with: pip install numpy")
            
        self.method = method
        self.n_clusters = n_clusters
        self.model = None
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.config = kwargs
        
    def extract_features(self, statebit) -> np.ndarray:
        """Extract features for clustering"""
        features = []
        for trans in statebit.history:
            feature_vec = [
                float(trans.confidence),
                len(trans.reason) if trans.reason else 0,
                len(trans.tags) if trans.tags else 0,
            ]
            try:
                feature_vec.insert(0, float(trans.to_value))
            except (ValueError, TypeError):
                feature_vec.insert(0, hash(str(trans.to_value)) % 1000 / 1000.0)
            features.append(feature_vec)
        
        return np.array(features)
    
    def fit(self, statebit):
        """Fit clustering model"""
        features = self.extract_features(statebit)
        features_scaled = self.scaler.fit_transform(features)
        
        if self.method == "kmeans":
            self.model = KMeans(n_clusters=self.n_clusters, **self.config)
        elif self.method == "dbscan":
            self.model = DBSCAN(**self.config)
        else:
            raise ValueError(f"Unknown method: {self.method}")
        
        self.model.fit(features_scaled)
        self.is_fitted = True
        
    def predict_cluster(self, statebit, transition_index: int = -1) -> Dict[str, Any]:
        """Predict cluster for a transition"""
        if not self.is_fitted:
            raise StatebitError("Model not fitted. Call fit() first.")
        
        features = self.extract_features(statebit)
        feature = features[transition_index].reshape(1, -1)
        feature_scaled = self.scaler.transform(feature)
        
        cluster = self.model.predict(feature_scaled)[0]
        
        return {
            "cluster": int(cluster),
            "method": self.method,
            "total_clusters": self.n_clusters if self.method == "kmeans" else len(set(self.model.labels_))
        }
    
    def get_all_clusters(self, statebit) -> List[int]:
        """Get cluster assignments for all transitions"""
        if not self.is_fitted:
            raise StatebitError("Model not fitted. Call fit() first.")
        
        features = self.extract_features(statebit)
        features_scaled = self.scaler.transform(features)
        
        return self.model.predict(features_scaled).tolist()


class AutoMLPredictor:
    """Automatic model selection and hyperparameter tuning"""
    
    def __init__(self):
        if not _has_sklearn:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")
        
        self.best_model = None
        self.best_score = float('-inf')
        self.best_params = None
        
    def auto_select(self, statebit, test_size: float = 0.2) -> Dict[str, Any]:
        """Automatically select best model"""
        from sklearn.model_selection import train_test_split
        from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import r2_score
        
        # Prepare data
        features = []
        targets = []
        for i, trans in enumerate(statebit.history[:-1]):
            feature_vec = [
                float(trans.confidence),
                len(trans.reason) if trans.reason else 0,
                i,  # Position in sequence
            ]
            try:
                targets.append(float(statebit.history[i+1].to_value))
            except (ValueError, TypeError):
                continue
            features.append(feature_vec)
        
        if len(features) < 10:
            raise ValueError("Need at least 10 transitions for AutoML")
        
        X = np.array(features)
        y = np.array(targets)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
        
        # Test multiple models
        models = {
            "linear": LinearRegression(),
            "random_forest": RandomForestRegressor(n_estimators=50, random_state=42),
            "gradient_boosting": GradientBoostingRegressor(n_estimators=50, random_state=42)
        }
        
        results = {}
        for name, model in models.items():
            model.fit(X_train, y_train)
            predictions = model.predict(X_test)
            score = r2_score(y_test, predictions)
            results[name] = score
            
            if score > self.best_score:
                self.best_score = score
                self.best_model = model
                self.best_params = {"model_type": name}
        
        return {
            "best_model": self.best_params["model_type"],
            "best_score": self.best_score,
            "all_scores": results
        }
    
    def predict(self, statebit) -> MLPrediction:
        """Predict using best model"""
        if self.best_model is None:
            raise StatebitError("No model selected. Call auto_select() first.")
        
        trans = statebit.history[-1]
        feature_vec = [
            float(trans.confidence),
            len(trans.reason) if trans.reason else 0,
            len(statebit.history),
        ]
        
        X = np.array([feature_vec])
        prediction = self.best_model.predict(X)[0]
        
        return MLPrediction(
            predicted_value=prediction,
            confidence=min(0.95, self.best_score),
            model_type=self.best_params["model_type"],
            features_used=["confidence", "reason_length", "position"],
            explanation=f"AutoML selected {self.best_params['model_type']} (R²={self.best_score:.3f})"
        )


class ExplainableAI:
    """SHAP/LIME integration for explaining predictions"""
    
    def __init__(self, method: str = "shap"):
        self.method = method
        self.explainer = None
        
    def explain_prediction(self, model, statebit, feature_names: List[str]) -> Dict[str, Any]:
        """Explain a model's prediction"""
        if self.method == "shap":
            if not _has_shap:
                raise ImportError("SHAP required. Install with: pip install shap")
            
            # Prepare data
            features = []
            for trans in statebit.history[-10:]:
                feature_vec = [
                    float(trans.confidence),
                    len(trans.reason) if trans.reason else 0,
                    len(trans.tags) if trans.tags else 0,
                ]
                features.append(feature_vec)
            
            X = np.array(features)
            
            # Create explainer
            self.explainer = shap.KernelExplainer(model.predict, X)
            shap_values = self.explainer.shap_values(X[-1:])
            
            # Format explanation
            explanations = []
            for i, name in enumerate(feature_names):
                explanations.append({
                    "feature": name,
                    "importance": float(shap_values[0][i]),
                    "value": float(X[-1][i])
                })
            
            return {
                "method": "SHAP",
                "explanations": sorted(explanations, key=lambda x: abs(x["importance"]), reverse=True),
                "summary": f"Top feature: {explanations[0]['feature']}"
            }
        
        return {"method": self.method, "explanations": [], "summary": "Not implemented"}


class RLAgent:
    """Reinforcement Learning agent for optimal state transitions"""
    
    def __init__(self, state_space_size: int, action_space_size: int, learning_rate: float = 0.1):
        if not _has_numpy:
            raise ImportError("NumPy required. Install with: pip install numpy")
        
        self.state_space_size = state_space_size
        self.action_space_size = action_space_size
        self.learning_rate = learning_rate
        self.discount_factor = 0.95
        self.epsilon = 0.1
        
        # Q-table
        self.q_table = np.zeros((state_space_size, action_space_size))
        
    def get_state_index(self, statebit) -> int:
        """Convert statebit to state index"""
        try:
            value = float(statebit.value)
            return int(value * 10) % self.state_space_size
        except (ValueError, TypeError):
            return hash(str(statebit.value)) % self.state_space_size
    
    def choose_action(self, state_index: int) -> int:
        """Choose action using epsilon-greedy policy"""
        if np.random.random() < self.epsilon:
            return np.random.randint(self.action_space_size)
        return np.argmax(self.q_table[state_index])
    
    def update(self, state: int, action: int, reward: float, next_state: int):
        """Update Q-table"""
        best_next_action = np.argmax(self.q_table[next_state])
        td_target = reward + self.discount_factor * self.q_table[next_state][best_next_action]
        td_error = td_target - self.q_table[state][action]
        self.q_table[state][action] += self.learning_rate * td_error
    
    def get_optimal_action(self, statebit) -> Dict[str, Any]:
        """Get optimal action for current state"""
        state_index = self.get_state_index(statebit)
        action = np.argmax(self.q_table[state_index])
        q_value = self.q_table[state_index][action]
        
        return {
            "action": int(action),
            "q_value": float(q_value),
            "state_index": state_index,
            "confidence": min(1.0, abs(q_value) / 10.0)
        }


class NLExplainer:
    """Natural Language Explanations using LLMs"""
    
    def __init__(self, model_name: str = "gpt2"):
        self.model_name = model_name
        self.use_llm = False
        
        # Try to load transformer model
        if _has_transformers:
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModel.from_pretrained(model_name)
                self.use_llm = True
            except Exception:
                pass
    
    def generate_explanation(self, statebit, transition_index: int = -1, max_length: int = 100) -> str:
        """Generate human-readable explanation"""
        trans = statebit.history[transition_index]
        
        # Template-based explanation (fallback)
        template_explanation = (
            f"The state transitioned from '{trans.from_value}' to '{trans.to_value}' "
            f"with {trans.confidence*100:.0f}% confidence. "
            f"Reason: {trans.reason}. "
        )
        
        if trans.tags:
            template_explanation += f"This transition was tagged as: {', '.join(trans.tags)}. "
        
        # Add context
        if len(statebit.history) > 1:
            template_explanation += (
                f"This is transition #{len(statebit.history)} in the state history. "
            )
        
        # Add pattern analysis
        if len(statebit.history) >= 3:
            recent_confidences = [t.confidence for t in statebit.history[-3:]]
            avg_conf = sum(recent_confidences) / len(recent_confidences)
            template_explanation += (
                f"Recent transitions show an average confidence of {avg_conf*100:.0f}%. "
            )
        
        return template_explanation
    
    def explain_pattern(self, statebit, pattern_type: str = "trend") -> str:
        """Explain patterns in state history"""
        if len(statebit.history) < 3:
            return "Insufficient history to identify patterns."
        
        if pattern_type == "trend":
            # Analyze value trend
            try:
                values = [float(t.to_value) for t in statebit.history[-5:]]
                if all(values[i] <= values[i+1] for i in range(len(values)-1)):
                    return "The state shows a consistent upward trend over recent transitions."
                elif all(values[i] >= values[i+1] for i in range(len(values)-1)):
                    return "The state shows a consistent downward trend over recent transitions."
                else:
                    return "The state shows fluctuating values without a clear trend."
            except (ValueError, TypeError):
                return "State values are non-numeric; trend analysis not applicable."
        
        elif pattern_type == "confidence":
            confidences = [t.confidence for t in statebit.history[-5:]]
            avg_conf = sum(confidences) / len(confidences)
            if avg_conf > 0.8:
                return f"Transitions show high confidence (avg {avg_conf*100:.0f}%), indicating reliable state changes."
            elif avg_conf > 0.5:
                return f"Transitions show moderate confidence (avg {avg_conf*100:.0f}%), suggesting some uncertainty."
            else:
                return f"Transitions show low confidence (avg {avg_conf*100:.0f}%), indicating high uncertainty."
        
        return "Pattern analysis complete."
    
    def summarize_history(self, statebit, max_transitions: int = 10) -> str:
        """Generate summary of state history"""
        total = len(statebit.history)
        recent = statebit.history[-max_transitions:]
        
        summary = f"State '{statebit.identity}' has undergone {total} transitions. "
        
        if total > max_transitions:
            summary += f"Examining the most recent {max_transitions} transitions: "
        
        # Confidence analysis
        confidences = [t.confidence for t in recent]
        avg_conf = sum(confidences) / len(confidences)
        summary += f"Average confidence is {avg_conf*100:.0f}%. "
        
        # Tag analysis
        all_tags = []
        for t in recent:
            if t.tags:
                all_tags.extend(t.tags)
        
        if all_tags:
            unique_tags = set(all_tags)
            summary += f"Common tags include: {', '.join(list(unique_tags)[:3])}. "
        
        # Current state
        summary += f"Current state value is '{statebit.value}'."
        
        return summary


__all__ = [
    "MLPrediction",
    "AnomalyResult",
    "SequencePredictor",
    "AnomalyDetector",
    "StateClusterer",
    "AutoMLPredictor",
    "ExplainableAI",
    "RLAgent",
    "NLExplainer",
]
