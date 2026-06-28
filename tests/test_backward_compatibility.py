# tests/test_backward_compatibility.py
"""
Tests for backward compatibility with v0.1.x.
"""

import pytest
from hypothesis import given, strategies as st, settings


def test_v01x_statebit_api_exists():
    """Test that v0.1.x Statebit API still exists"""
    from statebits.core import Statebit
    
    # Create statebit using v0.1.x API
    sb = Statebit(initial_value="test", identity="test_id")
    
    # Verify v0.1.x methods exist
    assert hasattr(sb, 'transition')
    assert hasattr(sb, 'explain')
    assert hasattr(sb, 'fork')
    assert hasattr(sb, 'merge')
    assert hasattr(sb, 'rollback')
    assert hasattr(sb, 'snapshot')
    assert hasattr(sb, 'restore_snapshot')


def test_v01x_state_transition_api():
    """Test that StateTransition API is unchanged"""
    from statebits.core import StateTransition
    import time
    
    # Create transition using v0.1.x API
    transition = StateTransition(
        from_value="old",
        to_value="new",
        reason="test",
        timestamp=time.time(),
        confidence=0.9
    )
    
    assert transition.from_value == "old"
    assert transition.to_value == "new"
    assert transition.reason == "test"
    assert transition.confidence == 0.9


# Property tests

@given(
    initial_value=st.text(min_size=1, max_size=100),
    new_value=st.text(min_size=1, max_size=100),
    reason=st.text(min_size=1, max_size=200)
)
@settings(max_examples=100, deadline=None)
def test_v01x_apis_remain_functional(initial_value, new_value, reason):
    """
    Feature: v0.2.0-enhanced-features, Property 36: v0.1.x APIs remain functional
    
    For any v0.1.x API call,
    the same call should work identically in v0.2.0 with the same inputs producing the same outputs
    
    Validates: Requirements 8.1
    """
    from statebits.core import Statebit
    
    # Create statebit using v0.1.x API
    sb = Statebit(initial_value=initial_value, identity="test")
    
    # Perform v0.1.x operations
    sb.transition(new_value, reason)
    
    # Verify state
    assert sb.value == new_value
    assert len(sb.history) == 2  # Initial + transition
    
    # Verify explain works
    explanation = sb.explain()
    assert isinstance(explanation, str)
    assert new_value in explanation or str(new_value) in explanation
    
    # Verify fork works
    forked = sb.fork("test fork")
    assert forked.value == new_value
    
    # Verify snapshot works
    snapshot = sb.snapshot()
    assert snapshot['value'] == new_value
    assert snapshot['identity'] == "test"


@given(
    value=st.one_of(
        st.text(min_size=1, max_size=100),
        st.integers(),
        st.floats(allow_nan=False, allow_infinity=False),
        st.lists(st.text(min_size=1, max_size=20), max_size=10)
    )
)
@settings(max_examples=100, deadline=None)
def test_v01x_serialization_compatible(value):
    """
    Feature: v0.2.0-enhanced-features, Property 37: v0.1.x serialization is compatible
    
    For any Statebit serialized in v0.1.x format,
    deserializing in v0.2.0 should produce an equivalent Statebit
    
    Validates: Requirements 8.2
    """
    from statebits.core import Statebit
    
    # Create statebit
    sb = Statebit(initial_value=value, identity="test")
    sb.transition(value, "test transition")
    
    # Create snapshot (v0.1.x serialization format)
    snapshot = sb.snapshot()
    
    # Verify snapshot has v0.1.x fields
    assert 'identity' in snapshot
    assert 'value' in snapshot
    assert 'history' in snapshot
    assert 'created_at' in snapshot
    
    # Create new statebit and restore
    sb2 = Statebit(initial_value="different", identity="different")
    sb2.restore_snapshot(snapshot)
    
    # Verify restoration
    assert sb2.identity == sb.identity
    assert sb2.value == sb.value
    assert len(sb2.history) == len(sb.history)


# Additional compatibility tests

def test_confidence_level_enum_unchanged():
    """Test that ConfidenceLevel enum is unchanged"""
    from statebits.core import ConfidenceLevel
    
    # Verify v0.1.x confidence levels exist
    assert hasattr(ConfidenceLevel, 'VERY_LOW')
    assert hasattr(ConfidenceLevel, 'LOW')
    assert hasattr(ConfidenceLevel, 'MEDIUM')
    assert hasattr(ConfidenceLevel, 'HIGH')
    assert hasattr(ConfidenceLevel, 'VERY_HIGH')
    assert hasattr(ConfidenceLevel, 'CERTAIN')
    
    # Verify values
    assert ConfidenceLevel.VERY_LOW.value == 0.1
    assert ConfidenceLevel.CERTAIN.value == 1.0


def test_statebit_type_enum_unchanged():
    """Test that StatebitType enum is unchanged"""
    from statebits.core import StatebitType
    
    # Verify v0.1.x types exist
    assert hasattr(StatebitType, 'BASIC')
    assert hasattr(StatebitType, 'LEARNING')
    assert hasattr(StatebitType, 'PERSISTENT')


def test_exceptions_unchanged():
    """Test that v0.1.x exceptions are unchanged"""
    from statebits.exceptions import (
        StatebitError,
        TransitionError,
        IntegrityError,
        MergeError
    )
    
    # Verify exceptions exist and can be raised
    assert StatebitError is not None
    assert TransitionError is not None
    assert IntegrityError is not None
    assert MergeError is not None
    
    # Test exception hierarchy
    assert issubclass(TransitionError, StatebitError)
    assert issubclass(IntegrityError, StatebitError)
    assert issubclass(MergeError, StatebitError)


def test_v01x_batch_transition():
    """Test that batch_transition works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    
    transitions = [
        {"new_value": "step1", "reason": "first"},
        {"new_value": "step2", "reason": "second"},
        {"new_value": "step3", "reason": "third"}
    ]
    
    sb.batch_transition(transitions)
    
    assert sb.value == "step3"
    assert len(sb.history) == 4  # Initial + 3 transitions


def test_v01x_conditional_transition():
    """Test that conditional_transition works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value=10, identity="test")
    
    # Condition that returns True
    result = sb.conditional_transition(
        condition=lambda s: s.value > 5,
        new_value=20,
        reason="value was greater than 5"
    )
    
    assert result is True
    assert sb.value == 20


def test_v01x_observers():
    """Test that observer pattern works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    
    observed_transitions = []
    
    def observer(transition):
        observed_transitions.append(transition)
    
    sb.add_observer(observer)
    sb.transition("end", "test")
    
    assert len(observed_transitions) == 1
    assert observed_transitions[0].to_value == "end"


def test_v01x_freeze_unfreeze():
    """Test that freeze/unfreeze works as in v0.1.x"""
    from statebits.core import Statebit
    from statebits.exceptions import TransitionError
    
    sb = Statebit(initial_value="start", identity="test")
    
    # Freeze
    sb.freeze()
    assert sb.is_frozen()
    
    # Cannot transition when frozen
    with pytest.raises(TransitionError, match="frozen"):
        sb.transition("new", "should fail")
    
    # Unfreeze
    sb.unfreeze()
    assert not sb.is_frozen()
    
    # Can transition after unfreeze
    sb.transition("new", "should work")
    assert sb.value == "new"


def test_v01x_rollback():
    """Test that rollback works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    sb.transition("step1", "first")
    sb.transition("step2", "second")
    sb.transition("step3", "third")
    
    # Rollback 1 step (goes back to from_value of last transition)
    sb.rollback(1)
    
    # After rollback, value should be step1 (the from_value of the step3 transition)
    assert sb.value == "step1"


def test_v01x_get_statistics():
    """Test that get_statistics works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    sb.transition("end", "test", confidence=0.8)
    
    stats = sb.get_statistics()
    
    assert 'total_transitions' in stats
    assert 'average_confidence' in stats
    assert stats['total_transitions'] == 2  # Initial + transition


def test_v01x_verify_integrity():
    """Test that verify_integrity works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    sb.transition("end", "test")
    
    # Should verify successfully
    assert sb.verify_integrity() is True


def test_v01x_atomic_transition():
    """Test that atomic_transition context manager works as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    
    try:
        with sb.atomic_transition():
            sb.transition("step1", "first")
            sb.transition("step2", "second")
            raise ValueError("Simulated error")
    except ValueError:
        pass
    
    # Should be rolled back to original value
    assert sb.value == "start"


def test_v01x_query_methods():
    """Test that query methods work as in v0.1.x"""
    from statebits.core import Statebit
    
    sb = Statebit(initial_value="start", identity="test")
    sb.transition("end", "test", tags=["important"])
    
    # Test query methods
    tagged = sb.get_transitions_by_tag("important")
    assert len(tagged) == 1
    
    high_conf = sb.get_transitions_by_confidence(0.5)
    assert len(high_conf) >= 1
    
    # Test custom query
    results = sb.query(lambda t: t.to_value == "end")
    assert len(results) == 1

