"""
Statebits ML Integration Examples
Demonstrates LSTM/RNN, Transformers, Anomaly Detection, Clustering, AutoML,
Explainable AI, Reinforcement Learning, and Natural Language Explanations
"""

import asyncio
from statebits import Statebit


def example_nl_explainer():
    """Example: Natural Language Explanations"""
    print("\n" + "="*60)
    print("Example: Natural Language Explanations")
    print("="*60)
    
    from statebits import NLExplainer
    
    # Create statebit with rich history
    mood = Statebit(identity="user_mood", initial_value="neutral")
    mood.transition("happy", "User received good news", confidence=0.9, tags=["positive"])
    mood.transition("excited", "User won a prize", confidence=0.95, tags=["positive", "milestone"])
    mood.transition("calm", "User took a break", confidence=0.7, tags=["neutral"])
    mood.transition("content", "User finished work", confidence=0.85, tags=["positive"])
    
    explainer = NLExplainer()
    
    # Generate explanation for last transition
    print("\n--- Single Transition Explanation ---")
    explanation = explainer.generate_explanation(mood, transition_index=-1)
    print(explanation)
    
    # Explain confidence pattern
    print("\n--- Confidence Pattern Analysis ---")
    confidence_pattern = explainer.explain_pattern(mood, pattern_type="confidence")
    print(confidence_pattern)
    
    # Summarize entire history
    print("\n--- History Summary ---")
    summary = explainer.summarize_history(mood, max_transitions=10)
    print(summary)


def example_rl_agent():
    """Example: Reinforcement Learning Agent"""
    print("\n" + "="*60)
    print("Example: Reinforcement Learning Agent")
    print("="*60)
    
    try:
        from statebits import RLAgent
        
        # Create RL agent
        agent = RLAgent(state_space_size=20, action_space_size=5, learning_rate=0.1)
        
        # Create statebit
        temperature = Statebit(identity="room_temp", initial_value=20.0)
        
        # Simulate learning episodes
        print("\nTraining RL agent...")
        for episode in range(10):
            state_idx = agent.get_state_index(temperature)
            action = agent.choose_action(state_idx)
            
            # Simulate action effect
            new_temp = temperature.value + (action - 2) * 0.5
            temperature.transition(new_temp, f"RL action {action}", confidence=0.8)
            
            # Calculate reward (closer to 22°C is better)
            reward = -abs(new_temp - 22.0)
            
            next_state_idx = agent.get_state_index(temperature)
            agent.update(state_idx, action, reward, next_state_idx)
        
        # Get optimal action
        print("\n--- Optimal Action ---")
        optimal = agent.get_optimal_action(temperature)
        print(f"Optimal action: {optimal['action']}")
        print(f"Q-value: {optimal['q_value']:.3f}")
        print(f"Confidence: {optimal['confidence']:.3f}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_anomaly_detection():
    """Example: Anomaly Detection"""
    print("\n" + "="*60)
    print("Example: Anomaly Detection")
    print("="*60)
    
    try:
        from statebits import AnomalyDetector
        
        # Create statebit with normal pattern
        cpu_load = Statebit(identity="cpu_load", initial_value=0.2)
        
        # Normal transitions
        for i in range(20):
            cpu_load.transition(0.2 + (i % 5) * 0.1, f"Normal load {i}", confidence=0.9)
        
        # Add anomalous spike
        cpu_load.transition(0.95, "Anomalous spike!", confidence=0.6, tags=["alert"])
        
        # Train detector
        print("\nTraining anomaly detector...")
        detector = AnomalyDetector(method="isolation_forest", contamination=0.1)
        detector.fit(cpu_load)
        
        # Detect anomaly in last transition
        print("\n--- Anomaly Detection Result ---")
        result = detector.detect(cpu_load, transition_index=-1)
        print(f"Is anomaly: {result.is_anomaly}")
        print(f"Anomaly score: {result.anomaly_score:.3f}")
        print(f"Explanation: {result.explanation}")
        
        # Check a normal transition
        result_normal = detector.detect(cpu_load, transition_index=-5)
        print(f"\nNormal transition check: {result_normal.is_anomaly}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_clustering():
    """Example: State Clustering"""
    print("\n" + "="*60)
    print("Example: State Clustering")
    print("="*60)
    
    try:
        from statebits import StateClusterer
        
        # Create statebit with distinct groups
        system_state = Statebit(identity="system_state", initial_value="idle")
        
        # Cluster 1: Low activity
        for i in range(5):
            system_state.transition(f"idle_{i}", "Low activity", confidence=0.9, tags=["low"])
        
        # Cluster 2: Medium activity
        for i in range(5):
            system_state.transition(f"active_{i}", "Medium activity", confidence=0.85, tags=["medium"])
        
        # Cluster 3: High activity
        for i in range(5):
            system_state.transition(f"busy_{i}", "High activity", confidence=0.8, tags=["high"])
        
        # Train clusterer
        print("\nTraining state clusterer...")
        clusterer = StateClusterer(method="kmeans", n_clusters=3, random_state=42)
        clusterer.fit(system_state)
        
        # Get all cluster assignments
        print("\n--- Cluster Assignments ---")
        all_clusters = clusterer.get_all_clusters(system_state)
        print(f"Total transitions: {len(all_clusters)}")
        print(f"Cluster distribution: {dict((i, all_clusters.count(i)) for i in set(all_clusters))}")
        
        # Predict cluster for last transition
        cluster_info = clusterer.predict_cluster(system_state, transition_index=-1)
        print(f"\nLast transition cluster: {cluster_info['cluster']}")
        print(f"Total clusters: {cluster_info['total_clusters']}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_automl():
    """Example: AutoML for Model Selection"""
    print("\n" + "="*60)
    print("Example: AutoML Model Selection")
    print("="*60)
    
    try:
        from statebits import AutoMLPredictor
        
        # Create statebit with predictable pattern
        revenue = Statebit(identity="monthly_revenue", initial_value=1000.0)
        
        # Linear growth pattern
        for i in range(1, 20):
            revenue.transition(1000.0 + i * 150.0, f"Month {i} revenue", confidence=0.9)
        
        # AutoML model selection
        print("\nRunning AutoML model selection...")
        automl = AutoMLPredictor()
        results = automl.auto_select(revenue, test_size=0.2)
        
        print("\n--- AutoML Results ---")
        print(f"Best model: {results['best_model']}")
        print(f"Best score (R²): {results['best_score']:.3f}")
        print("\nAll model scores:")
        for model, score in results['all_scores'].items():
            print(f"  {model}: {score:.3f}")
        
        # Make prediction
        print("\n--- Prediction ---")
        prediction = automl.predict(revenue)
        print(f"Predicted next value: ${prediction.predicted_value:.2f}")
        print(f"Confidence: {prediction.confidence:.3f}")
        print(f"Explanation: {prediction.explanation}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_lstm_prediction():
    """Example: LSTM Sequence Prediction"""
    print("\n" + "="*60)
    print("Example: LSTM Sequence Prediction")
    print("="*60)
    
    try:
        from statebits import SequencePredictor
        
        # Create statebit with time series pattern
        stock_price = Statebit(identity="stock_price", initial_value=100.0)
        
        # Simulate stock price movements
        import random
        random.seed(42)
        current_price = 100.0
        for i in range(30):
            change = random.uniform(-2, 3)
            current_price += change
            stock_price.transition(current_price, f"Day {i+1} close", confidence=0.9)
        
        # Train LSTM
        print("\nTraining LSTM model...")
        predictor = SequencePredictor(model_type="lstm", hidden_size=32, num_layers=2)
        train_results = predictor.train(stock_price, sequence_length=10, epochs=20, lr=0.001)
        
        print(f"Training complete. Final loss: {train_results['final_loss']:.4f}")
        
        # Make prediction
        print("\n--- LSTM Prediction ---")
        prediction = predictor.predict(stock_price, sequence_length=10)
        print(f"Predicted next price: ${prediction.predicted_value:.2f}")
        print(f"Current price: ${stock_price.value:.2f}")
        print(f"Model type: {prediction.model_type}")
        print(f"Explanation: {prediction.explanation}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_transformer_prediction():
    """Example: Transformer Sequence Prediction"""
    print("\n" + "="*60)
    print("Example: Transformer Sequence Prediction")
    print("="*60)
    
    try:
        from statebits import SequencePredictor
        
        # Create statebit with complex pattern
        metric = Statebit(identity="performance_metric", initial_value=0.5)
        
        # Simulate complex pattern
        import math
        for i in range(30):
            value = 0.5 + 0.3 * math.sin(i * 0.5) + 0.1 * (i / 30)
            metric.transition(value, f"Measurement {i+1}", confidence=0.85)
        
        # Train Transformer
        print("\nTraining Transformer model...")
        predictor = SequencePredictor(model_type="transformer", d_model=32, nhead=2, num_layers=2)
        train_results = predictor.train(metric, sequence_length=10, epochs=20, lr=0.001)
        
        print(f"Training complete. Final loss: {train_results['final_loss']:.4f}")
        
        # Make prediction
        print("\n--- Transformer Prediction ---")
        prediction = predictor.predict(metric, sequence_length=10)
        print(f"Predicted next value: {prediction.predicted_value:.3f}")
        print(f"Current value: {metric.value:.3f}")
        print(f"Model type: {prediction.model_type}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_explainable_ai():
    """Example: Explainable AI with SHAP"""
    print("\n" + "="*60)
    print("Example: Explainable AI (SHAP)")
    print("="*60)
    
    try:
        from statebits import ExplainableAI, AutoMLPredictor
        
        # Create statebit
        sales = Statebit(identity="daily_sales", initial_value=100.0)
        for i in range(20):
            sales.transition(100.0 + i * 5.0, f"Day {i+1}", confidence=0.85 + i * 0.005)
        
        # Train a model
        automl = AutoMLPredictor()
        automl.auto_select(sales, test_size=0.2)
        
        # Explain predictions
        print("\nGenerating SHAP explanations...")
        explainer = ExplainableAI(method="shap")
        
        try:
            explanation = explainer.explain_prediction(
                automl.best_model,
                sales,
                feature_names=["confidence", "reason_length", "tags_count"]
            )
            
            print("\n--- Feature Importance ---")
            for exp in explanation["explanations"]:
                print(f"{exp['feature']}: {exp['importance']:.4f} (value: {exp['value']:.2f})")
            
            print(f"\nSummary: {explanation['summary']}")
            
        except Exception as e:
            print(f"SHAP explanation not available: {e}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_combined_ml_pipeline():
    """Example: Combined ML Pipeline"""
    print("\n" + "="*60)
    print("Example: Combined ML Pipeline")
    print("="*60)
    
    from statebits import NLExplainer
    
    # Create statebit
    user_engagement = Statebit(identity="user_engagement", initial_value=0.3)
    
    # Simulate engagement over time
    import random
    random.seed(42)
    for i in range(25):
        change = random.uniform(-0.05, 0.1)
        new_value = max(0.0, min(1.0, user_engagement.value + change))
        user_engagement.transition(new_value, f"Day {i+1} engagement", confidence=0.8 + random.uniform(0, 0.15))
    
    print(f"Created statebit with {len(user_engagement.history)} transitions")
    
    # 1. Natural Language Summary
    print("\n--- 1. Natural Language Summary ---")
    explainer = NLExplainer()
    summary = explainer.summarize_history(user_engagement)
    print(summary)
    
    # 2. Anomaly Detection
    try:
        from statebits import AnomalyDetector
        print("\n--- 2. Anomaly Detection ---")
        detector = AnomalyDetector(method="isolation_forest", contamination=0.1)
        detector.fit(user_engagement)
        
        anomalies = []
        for i in range(len(user_engagement.history)):
            result = detector.detect(user_engagement, transition_index=i)
            if result.is_anomaly:
                anomalies.append(i)
        
        print(f"Detected {len(anomalies)} anomalies out of {len(user_engagement.history)} transitions")
        
    except ImportError:
        print("Anomaly detection skipped (sklearn not available)")
    
    # 3. Clustering
    try:
        from statebits import StateClusterer
        print("\n--- 3. State Clustering ---")
        clusterer = StateClusterer(method="kmeans", n_clusters=3, random_state=42)
        clusterer.fit(user_engagement)
        
        clusters = clusterer.get_all_clusters(user_engagement)
        print(f"Cluster distribution: {dict((i, clusters.count(i)) for i in set(clusters))}")
        
    except ImportError:
        print("Clustering skipped (sklearn not available)")
    
    # 4. Prediction
    try:
        from statebits import AutoMLPredictor
        print("\n--- 4. AutoML Prediction ---")
        automl = AutoMLPredictor()
        results = automl.auto_select(user_engagement, test_size=0.2)
        prediction = automl.predict(user_engagement)
        
        print(f"Best model: {results['best_model']} (R²={results['best_score']:.3f})")
        print(f"Predicted next engagement: {prediction.predicted_value:.3f}")
        
    except ImportError:
        print("AutoML skipped (sklearn not available)")
    
    print("\n--- Pipeline Complete ---")


def main():
    """Run all ML integration examples"""
    print("\n" + "="*60)
    print("STATEBITS ML INTEGRATION EXAMPLES")
    print("="*60)
    
    examples = [
        example_nl_explainer,
        example_rl_agent,
        example_anomaly_detection,
        example_clustering,
        example_automl,
        example_lstm_prediction,
        example_transformer_prediction,
        example_explainable_ai,
        example_combined_ml_pipeline,
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"\nError in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("All ML examples completed!")
    print("="*60)


if __name__ == "__main__":
    main()
