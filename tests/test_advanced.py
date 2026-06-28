"""
Unit tests for advanced Statebits features
"""

import pytest
from statebits import (
    LearningStatebit,
    TemporalStatebit,
    PersistentStatebit,
    StatebitsNetwork,
    StatebitsML,
    Statebit,
)
import time


class TestLearningStatebit:
    """Test LearningStatebit class"""
    
    def test_creation(self):
        """Test learning statebit creation"""
        learning = LearningStatebit(initial_value=0.5, identity="learning_test")
        assert learning.value == 0.5
        assert learning.adaptation_count == 0
    
    def test_adaptation(self):
        """Test adaptation"""
        learning = LearningStatebit(initial_value=0.5, identity="learning_test")
        learning.transition(0.6, "Improved", confidence=0.8)
        learning.adapt_reasoning({'success': True, 'error_magnitude': 0.1})
        
        summary = learning.get_learning_summary()
        assert summary['total_adaptations'] == 1


class TestTemporalStatebit:
    """Test TemporalStatebit class"""
    
    def test_creation(self):
        """Test temporal statebit creation"""
        temporal = TemporalStatebit(initial_value=1, identity="temporal_test")
        assert temporal.value == 1
        assert temporal.temporal_threshold == 0.1
    
    def test_temporal_threshold(self):
        """Test temporal threshold enforcement"""
        temporal = TemporalStatebit(initial_value=1, identity="temporal_test")
        temporal.set_temporal_threshold(0.1)
        
        time.sleep(0.15)
        temporal.transition(2, "Change", confidence=0.8)
        
        assert temporal.value == 2


class TestStatebitsNetwork:
    """Test StatebitsNetwork class"""
    
    def test_creation(self):
        """Test network creation"""
        network = StatebitsNetwork()
        assert len(network.nodes) == 0
    
    def test_add_node(self):
        """Test adding nodes"""
        network = StatebitsNetwork()
        node = Statebit(initial_value=1, identity="node1")
        network.add_node(node)
        
        assert "node1" in network.nodes
    
    def test_connect(self):
        """Test connecting nodes"""
        network = StatebitsNetwork()
        node1 = Statebit(initial_value=1, identity="node1")
        node2 = Statebit(initial_value=0, identity="node2")
        
        network.add_node(node1)
        network.add_node(node2)
        network.connect("node1", "node2")
        
        assert "node2" in network.connections["node1"]


class TestStatebitsML:
    """Test StatebitsML class"""
    
    def test_prediction(self):
        """Test state prediction"""
        ml = StatebitsML()
        sb = Statebit(initial_value="a", identity="ml_test")
        sb.transition("b", "Change", confidence=0.8)
        sb.transition("a", "Change back", confidence=0.8)
        
        prediction = ml.predict_next_state(sb, method='markov')
        assert 'prediction' in prediction
        assert 'confidence' in prediction


if __name__ == '__main__':
    pytest.main([__file__])
