#!/usr/bin/env python3
"""
Simple test script to verify Statebits framework functionality
"""

import sys

def test_basic_import():
    """Test basic imports"""
    print("Testing basic imports...")
    try:
        from statebits import (
            Statebit, StateTransition, ConfidenceLevel,
            StatebitsCollection, LearningStatebit,
            TemporalStatebit, PersistentStatebit
        )
        print("✓ Core imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False


def test_basic_statebit():
    """Test basic Statebit functionality"""
    print("\nTesting basic Statebit...")
    try:
        from statebits import Statebit
        
        sb = Statebit(initial_value=10, identity="test")
        sb.transition(20, "Test transition", confidence=0.9)
        
        assert sb.value == 20, "Value not updated"
        assert len(sb.history) == 2, "History not recorded"
        assert sb.verify_integrity(), "Integrity check failed"
        
        print("✓ Basic Statebit works")
        return True
    except Exception as e:
        print(f"✗ Basic Statebit failed: {e}")
        return False


def test_confidence_levels():
    """Test confidence levels"""
    print("\nTesting confidence levels...")
    try:
        from statebits import Statebit, ConfidenceLevel
        
        sb = Statebit(initial_value=0, identity="conf_test")
        sb.transition(1, "High confidence", confidence=ConfidenceLevel.HIGH)
        
        assert sb.history[-1].confidence == 0.8, "Confidence level not applied"
        
        print("✓ Confidence levels work")
        return True
    except Exception as e:
        print(f"✗ Confidence levels failed: {e}")
        return False


def test_collections():
    """Test collections"""
    print("\nTesting collections...")
    try:
        from statebits import Statebit, StatebitsCollection
        
        collection = StatebitsCollection(name="test_collection")
        sb1 = Statebit(initial_value=1, identity="sb1")
        sb2 = Statebit(initial_value=2, identity="sb2")
        
        collection.add(sb1)
        collection.add(sb2)
        
        assert len(collection) == 2, "Collection size incorrect"
        assert "sb1" in collection, "Statebit not in collection"
        
        print("✓ Collections work")
        return True
    except Exception as e:
        print(f"✗ Collections failed: {e}")
        return False


def test_forking():
    """Test forking"""
    print("\nTesting forking...")
    try:
        from statebits import Statebit
        
        original = Statebit(initial_value=100, identity="original")
        fork = original.fork(reason="test fork")
        
        assert fork.value == original.value, "Fork value mismatch"
        assert fork.identity != original.identity, "Fork identity not unique"
        assert fork.parent == original, "Parent not set"
        
        print("✓ Forking works")
        return True
    except Exception as e:
        print(f"✗ Forking failed: {e}")
        return False


def test_learning_statebit():
    """Test learning statebit"""
    print("\nTesting learning statebit...")
    try:
        from statebits import LearningStatebit
        
        learning = LearningStatebit(initial_value=0.5, identity="learning_test")
        learning.transition(0.6, "Improved", confidence=0.8)
        learning.adapt_reasoning({'success': True, 'error_magnitude': 0.1})
        
        summary = learning.get_learning_summary()
        assert summary['total_adaptations'] == 1, "Adaptation not recorded"
        
        print("✓ Learning Statebit works")
        return True
    except Exception as e:
        print(f"✗ Learning Statebit failed: {e}")
        return False


def test_temporal_statebit():
    """Test temporal statebit"""
    print("\nTesting temporal statebit...")
    try:
        from statebits import TemporalStatebit
        import time
        
        temporal = TemporalStatebit(initial_value=1, identity="temporal_test")
        temporal.set_temporal_threshold(0.01)
        
        time.sleep(0.02)  # Wait before first transition
        temporal.transition(2, "First change", confidence=0.8)
        time.sleep(0.02)  # Wait before second transition
        temporal.transition(3, "Second change", confidence=0.8)
        
        summary = temporal.get_temporal_summary()
        assert 'temporal_threshold' in summary, "Temporal summary incomplete"
        
        print("✓ Temporal Statebit works")
        return True
    except Exception as e:
        print(f"✗ Temporal Statebit failed: {e}")
        return False


def test_serialization():
    """Test serialization"""
    print("\nTesting serialization...")
    try:
        from statebits import Statebit, StatebitsSerializer
        
        original = Statebit(initial_value=42, identity="serialize_test")
        original.transition(43, "Change", confidence=0.9)
        
        # Serialize
        json_data = StatebitsSerializer.to_json(original)
        
        # Deserialize
        restored = StatebitsSerializer.from_json(json_data)
        
        assert restored.value == original.value, "Value not preserved"
        assert len(restored.history) == len(original.history), "History not preserved"
        
        print("✓ Serialization works")
        return True
    except Exception as e:
        print(f"✗ Serialization failed: {e}")
        return False


def test_analysis():
    """Test analysis"""
    print("\nTesting analysis...")
    try:
        from statebits import Statebit, StatebitsAnalyzer
        
        sb = Statebit(initial_value=0, identity="analysis_test")
        sb.transition(1, "Change 1", confidence=0.8)
        sb.transition(2, "Change 2", confidence=0.9)
        
        analysis = StatebitsAnalyzer.analyze_transitions(sb)
        
        assert 'total_transitions' in analysis, "Analysis incomplete"
        assert analysis['total_transitions'] == 3, "Transition count wrong"
        
        print("✓ Analysis works")
        return True
    except Exception as e:
        print(f"✗ Analysis failed: {e}")
        return False


def test_advanced_features():
    """Test advanced features"""
    print("\nTesting advanced features...")
    try:
        from statebits import StatebitsNetwork, StatebitsML
        
        # Test network
        network = StatebitsNetwork()
        from statebits import Statebit
        node = Statebit(initial_value=1, identity="node1")
        network.add_node(node)
        
        assert "node1" in network.nodes, "Node not added to network"
        
        # Test ML
        ml = StatebitsML()
        sb = Statebit(initial_value="a", identity="ml_test")
        sb.transition("b", "Change", confidence=0.8)
        sb.transition("a", "Change back", confidence=0.8)
        
        prediction = ml.predict_next_state(sb, method='markov')
        assert 'prediction' in prediction, "Prediction incomplete"
        
        print("✓ Advanced features work")
        return True
    except Exception as e:
        print(f"✗ Advanced features failed: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("STATEBITS FRAMEWORK - TEST SUITE")
    print("="*60)
    
    tests = [
        test_basic_import,
        test_basic_statebit,
        test_confidence_levels,
        test_collections,
        test_forking,
        test_learning_statebit,
        test_temporal_statebit,
        test_serialization,
        test_analysis,
        test_advanced_features,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        if test():
            passed += 1
        else:
            failed += 1
    
    print("\n" + "="*60)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("="*60)
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
