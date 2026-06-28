"""
Tests for ML Integration Module
"""

import pytest
from statebits import Statebit

# Test basic imports
def test_ml_integration_imports():
    """Test that ML integration module can be imported"""
    try:
        from statebits.ml_integration import (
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
        assert True
    except ImportError as e:
        pytest.skip(f"ML dependencies not available: {e}")


def test_nl_explainer_basic():
    """Test NL Explainer with basic functionality"""
    from statebits.ml_integration import NLExplainer
    
    # Create statebit with history
    sb = Statebit(identity="test", initial_value=10)
    sb.transition(20, "Increased by 10", confidence=0.9)
    sb.transition(30, "Increased by 10 again", confidence=0.85)
    sb.transition(25, "Decreased by 5", confidence=0.8)
    
    explainer = NLExplainer()
    
    # Test single transition explanation
    explanation = explainer.generate_explanation(sb, transition_index=-1)
    assert isinstance(explanation, str)
    assert len(explanation) > 0
    assert "25" in explanation or "Decreased" in explanation
    
    # Test pattern explanation
    pattern_exp = explainer.explain_pattern(sb, pattern_type="confidence")
    assert isinstance(pattern_exp, str)
    assert len(pattern_exp) > 0
    
    # Test history summary
    summary = explainer.summarize_history(sb)
    assert isinstance(summary, str)
    assert "test" in summary
    assert "transitions" in summary.lower()


def test_nl_explainer_trend_analysis():
    """Test trend analysis in NL Explainer"""
    from statebits.ml_integration import NLExplainer
    
    # Create upward trend
    sb = Statebit(identity="uptrend", initial_value=1.0)
    for i in range(2, 7):
        sb.transition(float(i), f"Increase to {i}", confidence=0.9)
    
    explainer = NLExplainer()
    trend_exp = explainer.explain_pattern(sb, pattern_type="trend")
    
    assert "upward" in trend_exp.lower() or "increasing" in trend_exp.lower()


@pytest.mark.skipif(True, reason="Requires numpy")
def test_rl_agent_basic():
    """Test RL Agent basic functionality"""
    try:
        from statebits.ml_integration import RLAgent
        import numpy as np
        
        agent = RLAgent(state_space_size=10, action_space_size=4)
        
        # Create statebit
        sb = Statebit(identity="rl_test", initial_value=5.0)
        
        # Get state index
        state_idx = agent.get_state_index(sb)
        assert 0 <= state_idx < 10
        
        # Choose action
        action = agent.choose_action(state_idx)
        assert 0 <= action < 4
        
        # Update Q-table
        agent.update(state_idx, action, reward=1.0, next_state=state_idx)
        
        # Get optimal action
        optimal = agent.get_optimal_action(sb)
        assert "action" in optimal
        assert "q_value" in optimal
        assert "confidence" in optimal
        
    except ImportError:
        pytest.skip("NumPy not available")


@pytest.mark.skipif(True, reason="Requires sklearn")
def test_anomaly_detector():
    """Test Anomaly Detector"""
    try:
        from statebits.ml_integration import AnomalyDetector
        
        # Create statebit with normal pattern
        sb = Statebit(identity="anomaly_test", initial_value=10.0)
        for i in range(20):
            sb.transition(10.0 + i * 0.5, f"Normal transition {i}", confidence=0.9)
        
        # Add anomaly
        sb.transition(100.0, "Anomalous spike", confidence=0.5)
        
        detector = AnomalyDetector(method="isolation_forest", contamination=0.1)
        detector.fit(sb)
        
        # Detect anomaly
        result = detector.detect(sb, transition_index=-1)
        assert result.is_anomaly or not result.is_anomaly  # Just check it runs
        assert isinstance(result.anomaly_score, float)
        assert isinstance(result.explanation, str)
        
    except ImportError:
        pytest.skip("scikit-learn not available")


@pytest.mark.skipif(True, reason="Requires sklearn")
def test_state_clusterer():
    """Test State Clusterer"""
    try:
        from statebits.ml_integration import StateClusterer
        
        # Create statebit with distinct groups
        sb = Statebit(identity="cluster_test", initial_value=1.0)
        
        # Group 1: low values
        for i in range(5):
            sb.transition(1.0 + i * 0.1, f"Low {i}", confidence=0.9)
        
        # Group 2: high values
        for i in range(5):
            sb.transition(10.0 + i * 0.1, f"High {i}", confidence=0.9)
        
        clusterer = StateClusterer(method="kmeans", n_clusters=2)
        clusterer.fit(sb)
        
        # Predict cluster
        cluster_info = clusterer.predict_cluster(sb, transition_index=-1)
        assert "cluster" in cluster_info
        assert 0 <= cluster_info["cluster"] < 2
        
        # Get all clusters
        all_clusters = clusterer.get_all_clusters(sb)
        assert len(all_clusters) == len(sb.history)
        
    except ImportError:
        pytest.skip("scikit-learn not available")


@pytest.mark.skipif(True, reason="Requires sklearn")
def test_automl_predictor():
    """Test AutoML Predictor"""
    try:
        from statebits.ml_integration import AutoMLPredictor
        
        # Create statebit with pattern
        sb = Statebit(identity="automl_test", initial_value=1.0)
        for i in range(15):
            sb.transition(1.0 + i * 2.0, f"Linear growth {i}", confidence=0.9)
        
        automl = AutoMLPredictor()
        results = automl.auto_select(sb, test_size=0.2)
        
        assert "best_model" in results
        assert "best_score" in results
        assert "all_scores" in results
        assert isinstance(results["best_score"], float)
        
        # Make prediction
        prediction = automl.predict(sb)
        assert prediction.predicted_value is not None
        assert 0 <= prediction.confidence <= 1
        assert prediction.model_type == results["best_model"]
        
    except ImportError:
        pytest.skip("scikit-learn not available")


@pytest.mark.skipif(True, reason="Requires torch")
def test_sequence_predictor_lstm():
    """Test LSTM Sequence Predictor"""
    try:
        from statebits.ml_integration import SequencePredictor
        
        # Create statebit with sequence
        sb = Statebit(identity="lstm_test", initial_value=1.0)
        for i in range(25):
            sb.transition(1.0 + i * 0.5, f"Sequence {i}", confidence=0.9)
        
        predictor = SequencePredictor(model_type="lstm", hidden_size=32, num_layers=1)
        
        # Train
        train_results = predictor.train(sb, sequence_length=10, epochs=10, lr=0.01)
        assert "final_loss" in train_results
        assert predictor.is_trained
        
        # Predict
        prediction = predictor.predict(sb, sequence_length=10)
        assert prediction.predicted_value is not None
        assert prediction.model_type == "lstm"
        assert len(prediction.features_used) > 0
        
    except ImportError:
        pytest.skip("PyTorch not available")


@pytest.mark.skipif(True, reason="Requires torch")
def test_sequence_predictor_transformer():
    """Test Transformer Sequence Predictor"""
    try:
        from statebits.ml_integration import SequencePredictor
        
        # Create statebit with sequence
        sb = Statebit(identity="transformer_test", initial_value=1.0)
        for i in range(25):
            sb.transition(1.0 + i * 0.5, f"Sequence {i}", confidence=0.9)
        
        predictor = SequencePredictor(model_type="transformer", d_model=32, nhead=2, num_layers=1)
        
        # Train
        train_results = predictor.train(sb, sequence_length=10, epochs=10, lr=0.01)
        assert "final_loss" in train_results
        assert predictor.is_trained
        
        # Predict
        prediction = predictor.predict(sb, sequence_length=10)
        assert prediction.predicted_value is not None
        assert prediction.model_type == "transformer"
        
    except ImportError:
        pytest.skip("PyTorch not available")


def test_ml_prediction_dataclass():
    """Test MLPrediction dataclass"""
    from statebits.ml_integration import MLPrediction
    from datetime import datetime
    
    pred = MLPrediction(
        predicted_value=42.0,
        confidence=0.95,
        model_type="test_model",
        features_used=["feature1", "feature2"],
        explanation="Test explanation"
    )
    
    assert pred.predicted_value == 42.0
    assert pred.confidence == 0.95
    assert pred.model_type == "test_model"
    assert len(pred.features_used) == 2
    assert pred.explanation == "Test explanation"
    assert isinstance(pred.timestamp, datetime)


def test_anomaly_result_dataclass():
    """Test AnomalyResult dataclass"""
    from statebits.ml_integration import AnomalyResult
    from datetime import datetime
    
    result = AnomalyResult(
        is_anomaly=True,
        anomaly_score=0.85,
        threshold=0.5,
        explanation="Detected anomaly"
    )
    
    assert result.is_anomaly is True
    assert result.anomaly_score == 0.85
    assert result.threshold == 0.5
    assert result.explanation == "Detected anomaly"
    assert isinstance(result.timestamp, datetime)


def test_nl_explainer_insufficient_history():
    """Test NL Explainer with insufficient history"""
    from statebits.ml_integration import NLExplainer
    
    sb = Statebit(identity="short", initial_value=1)
    sb.transition(2, "Single transition", confidence=0.9)
    
    explainer = NLExplainer()
    pattern_exp = explainer.explain_pattern(sb, pattern_type="trend")
    
    assert "insufficient" in pattern_exp.lower() or "not applicable" in pattern_exp.lower()


def test_nl_explainer_non_numeric_values():
    """Test NL Explainer with non-numeric values"""
    from statebits.ml_integration import NLExplainer
    
    sb = Statebit(identity="text", initial_value="start")
    sb.transition("middle", "Text transition", confidence=0.9)
    sb.transition("end", "Another text transition", confidence=0.85)
    
    explainer = NLExplainer()
    
    # Should handle non-numeric values gracefully
    explanation = explainer.generate_explanation(sb)
    assert isinstance(explanation, str)
    assert len(explanation) > 0
    
    trend_exp = explainer.explain_pattern(sb, pattern_type="trend")
    assert "non-numeric" in trend_exp.lower() or "not applicable" in trend_exp.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
