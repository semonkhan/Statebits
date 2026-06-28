"""
Unit tests for core Statebits functionality
"""

import pytest
from statebits import (
    Statebit,
    StateTransition,
    ConfidenceLevel,
    StatebitsCollection,
    StatebitError,
    TransitionError,
)


class TestStatebit:
    """Test Statebit class"""
    
    def test_creation(self):
        """Test Statebit creation"""
        sb = Statebit(initial_value=10, identity="test")
        assert sb.value == 10
        assert sb.identity == "test"
        assert len(sb.history) == 1
    
    def test_transition(self):
        """Test state transition"""
        sb = Statebit(initial_value=10, identity="test")
        sb.transition(20, "Test transition", confidence=0.9)
        
        assert sb.value == 20
        assert len(sb.history) == 2
        assert sb.history[-1].reason == "Test transition"
        assert sb.history[-1].confidence == 0.9
    
    def test_confidence_levels(self):
        """Test confidence level enums"""
        sb = Statebit(initial_value=0, identity="test")
        sb.transition(1, "High confidence", confidence=ConfidenceLevel.HIGH)
        
        assert sb.history[-1].confidence == 0.8
    
    def test_integrity(self):
        """Test integrity verification"""
        sb = Statebit(initial_value=10, identity="test")
        sb.transition(20, "Change", confidence=0.9)
        
        assert sb.verify_integrity() is True
    
    def test_forking(self):
        """Test forking"""
        original = Statebit(initial_value=100, identity="original")
        fork = original.fork(reason="test fork")
        
        assert fork.value == original.value
        assert fork.identity != original.identity
        assert fork.parent == original
    
    def test_rollback(self):
        """Test rollback"""
        sb = Statebit(initial_value=10, identity="test")
        sb.transition(20, "Change 1", confidence=0.9)
        sb.transition(30, "Change 2", confidence=0.9)
        
        # Rollback goes to the from_value of the target transition
        sb.rollback(steps=1)
        # After rollback, it creates a new transition to the previous from_value
        assert sb.value == 10  # Goes back to the from_value of the last transition


class TestStatebitsCollection:
    """Test StatebitsCollection class"""
    
    def test_creation(self):
        """Test collection creation"""
        collection = StatebitsCollection(name="test_collection")
        assert collection.name == "test_collection"
        assert len(collection) == 0
    
    def test_add_remove(self):
        """Test adding and removing statebits"""
        collection = StatebitsCollection(name="test")
        sb = Statebit(initial_value=1, identity="sb1")
        
        collection.add(sb)
        assert len(collection) == 1
        assert "sb1" in collection
        
        removed = collection.remove("sb1")
        assert removed == sb
        assert len(collection) == 0
    
    def test_statistics(self):
        """Test collection statistics"""
        collection = StatebitsCollection(name="test")
        sb1 = Statebit(initial_value=1, identity="sb1")
        sb2 = Statebit(initial_value=2, identity="sb2")
        
        collection.add(sb1)
        collection.add(sb2)
        
        stats = collection.get_collection_statistics()
        assert stats['total_statebits'] == 2


if __name__ == '__main__':
    pytest.main([__file__])
