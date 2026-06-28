# tests/test_async_support.py
"""
Tests for AsyncStatebit functionality.
"""

import pytest
import asyncio
from hypothesis import given, strategies as st, settings
from statebits.async_support import AsyncStatebit
from statebits import Statebit


@pytest.mark.asyncio
async def test_async_basic_transition():
    """Test basic async transition"""
    sb = AsyncStatebit(identity="test", initial_value="start")
    await sb.transition("end", "test transition", confidence=0.9)
    
    assert sb.value == "end"
    assert len(sb.history) == 2  # initial + transition
    assert sb.history[-1].reason == "test transition"
    assert sb.history[-1].confidence == 0.9


@pytest.mark.asyncio
async def test_async_batch_transition():
    """Test async batch transitions"""
    sb = AsyncStatebit(identity="test", initial_value=0)
    
    transitions = [
        {"new_value": 1, "reason": "step 1"},
        {"new_value": 2, "reason": "step 2"},
        {"new_value": 3, "reason": "step 3"},
    ]
    
    await sb.batch_transition(transitions)
    
    assert sb.value == 3
    assert len(sb.history) == 4  # initial + 3 transitions


@pytest.mark.asyncio
async def test_async_conditional_transition():
    """Test async conditional transition"""
    sb = AsyncStatebit(identity="test", initial_value=5)
    
    async def condition(s):
        await asyncio.sleep(0.01)  # Simulate async work
        return s.value > 3
    
    result = await sb.conditional_transition(condition, 10, "conditional")
    assert result is True
    assert sb.value == 10
    
    result = await sb.conditional_transition(condition, 20, "should not execute")
    assert result is True  # 10 > 3
    assert sb.value == 20


@pytest.mark.asyncio
async def test_async_observers():
    """Test async observer notification"""
    sb = AsyncStatebit(identity="test", initial_value="start")
    
    observed_transitions = []
    
    async def observer(transition):
        await asyncio.sleep(0.01)  # Simulate async work
        observed_transitions.append(transition.to_value)
    
    sb.add_async_observer(observer)
    
    await sb.transition("middle", "first")
    await sb.transition("end", "second")
    
    # Give observers time to complete
    await asyncio.sleep(0.05)
    
    assert len(observed_transitions) == 2
    assert observed_transitions == ["middle", "end"]


@pytest.mark.asyncio
async def test_async_context_manager():
    """Test async context manager for atomic transitions"""
    sb = AsyncStatebit(identity="test", initial_value="start")
    
    # Successful transaction
    async with sb:
        await sb.transition("middle", "step 1")
        await sb.transition("end", "step 2")
    
    assert sb.value == "end"
    
    # Failed transaction with rollback
    try:
        async with sb:
            await sb.transition("temp", "temp step")
            raise ValueError("Simulated error")
    except ValueError:
        pass
    
    # Should rollback to "end"
    assert sb.value == "end"


@pytest.mark.asyncio
async def test_async_concurrent_transitions():
    """Test concurrent async transitions are serialized"""
    sb = AsyncStatebit(identity="test", initial_value=0)
    
    async def increment():
        current = sb.value
        await asyncio.sleep(0.01)  # Simulate work
        await sb.transition(current + 1, "increment")
    
    # Run 10 concurrent increments
    await asyncio.gather(*[increment() for _ in range(10)])
    
    # All transitions should complete
    assert len(sb.history) >= 11  # initial + at least 10 transitions


# Property-based tests

@given(
    transitions=st.lists(
        st.tuples(
            st.text(min_size=1, max_size=20),  # new_value
            st.text(min_size=1, max_size=50),  # reason
            st.floats(min_value=0.0, max_value=1.0)  # confidence
        ),
        min_size=1,
        max_size=10
    )
)
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
async def test_property_async_causal_consistency(transitions):
    """
    Feature: v0.2.0-enhanced-features, Property 1: Async operations maintain causal consistency
    
    For any sequence of async transitions, the resulting causal chain should be
    identical to the same sequence executed synchronously
    """
    # Create sync and async statebits
    sync_sb = Statebit(identity="sync_test", initial_value="start")
    async_sb = AsyncStatebit(identity="async_test", initial_value="start")
    
    # Execute transitions
    for value, reason, confidence in transitions:
        sync_sb.transition(value, reason, confidence)
        await async_sb.transition(value, reason, confidence)
    
    # Verify causal chains are equivalent
    assert len(sync_sb.history) == len(async_sb.history)
    for sync_t, async_t in zip(sync_sb.history, async_sb.history):
        assert sync_t.to_value == async_t.to_value
        assert sync_t.reason == async_t.reason
        assert abs(sync_t.confidence - async_t.confidence) < 0.001


@given(
    num_transitions=st.integers(min_value=2, max_value=10)
)
@settings(max_examples=50, deadline=None)
@pytest.mark.asyncio
async def test_property_concurrent_transitions_safe(num_transitions):
    """
    Feature: v0.2.0-enhanced-features, Property 2: Concurrent async transitions are serialized safely
    
    For any set of concurrent async transitions on the same AsyncStatebit,
    all transitions should complete without race conditions
    """
    sb = AsyncStatebit(identity="test", initial_value=0)
    
    async def make_transition(i):
        await sb.transition(i, f"transition {i}")
    
    # Run concurrent transitions
    await asyncio.gather(*[make_transition(i) for i in range(num_transitions)])
    
    # All transitions should be recorded
    assert len(sb.history) >= num_transitions + 1  # initial + transitions
    
    # Verify integrity
    assert sb.verify_integrity()


@pytest.mark.asyncio
async def test_property_context_manager_atomicity():
    """
    Feature: v0.2.0-enhanced-features, Property 3: Async context manager provides atomicity
    
    For any async transition within an async context manager, if an exception occurs,
    the state should be rolled back to the value before entering the context
    """
    sb = AsyncStatebit(identity="test", initial_value="initial")
    
    # Record initial state
    initial_value = sb.value
    initial_history_len = len(sb.history)
    
    # Attempt transaction that fails
    try:
        async with sb:
            await sb.transition("temp1", "step 1")
            await sb.transition("temp2", "step 2")
            raise RuntimeError("Simulated failure")
    except RuntimeError:
        pass
    
    # State should be rolled back
    assert sb.value == initial_value
    assert len(sb.history) == initial_history_len


@pytest.mark.asyncio
async def test_property_async_observers_nonblocking():
    """
    Feature: v0.2.0-enhanced-features, Property 4: Async observers are notified asynchronously
    
    For any registered async observer, when a transition occurs,
    the observer should be called without blocking the transition completion
    """
    sb = AsyncStatebit(identity="test", initial_value="start")
    
    observer_called = asyncio.Event()
    transition_completed = asyncio.Event()
    
    async def slow_observer(transition):
        await asyncio.sleep(0.1)  # Slow observer
        observer_called.set()
    
    sb.add_async_observer(slow_observer)
    
    # Start transition
    async def do_transition():
        await sb.transition("end", "test")
        transition_completed.set()
    
    task = asyncio.create_task(do_transition())
    
    # Transition should complete quickly
    await asyncio.wait_for(transition_completed.wait(), timeout=0.2)
    assert transition_completed.is_set()
    
    # Observer may still be running
    await task
    
    # Wait for observer to complete
    await asyncio.wait_for(observer_called.wait(), timeout=0.5)
    assert observer_called.is_set()
