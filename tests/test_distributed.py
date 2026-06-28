# tests/test_distributed.py
"""
Tests for distributed state functionality.
"""

import pytest
import asyncio
from hypothesis import given, strategies as st, settings

# Tests will require Redis to be running
pytest_plugins = ('pytest_asyncio',)

# Try to detect if Redis is available
def is_redis_available():
    """Check if Redis is available"""
    try:
        import redis.asyncio as aioredis
        import asyncio
        
        async def check():
            try:
                client = await aioredis.from_url("redis://localhost:6379", socket_connect_timeout=1)
                await client.ping()
                await client.close()
                return True
            except:
                return False
        
        return asyncio.run(check())
    except:
        return False

REDIS_AVAILABLE = is_redis_available()

pytestmark = pytest.mark.skipif(
    not REDIS_AVAILABLE,
    reason="Requires Redis server"
)


@pytest.mark.asyncio
async def test_distributed_basic():
    """Test basic distributed state operations"""
    from statebits.distributed import DistributedStatebit
    
    sb = DistributedStatebit(identity="test_dist", initial_value="start")
    await sb.connect()
    
    try:
        await sb.transition("end", "test transition")
        assert sb.value == "end"
    finally:
        await sb.disconnect()


# Property tests

@given(
    transitions=st.lists(
        st.tuples(
            st.text(min_size=1, max_size=50),  # new_value
            st.text(min_size=1, max_size=100),  # reason
            st.floats(min_value=0.0, max_value=1.0)  # confidence
        ),
        min_size=1,
        max_size=10
    )
)
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
async def test_reconnection_preserves_state(transitions):
    """
    Feature: v0.2.0-enhanced-features, Property 9: Reconnection preserves state
    
    For any distributed Statebit, after disconnection and reconnection,
    the local state should be synchronized with the Redis backend
    
    Validates: Requirements 2.5
    """
    from statebits.distributed import DistributedStatebit
    
    # Create distributed statebit
    sb = DistributedStatebit(
        identity="test_reconnect",
        initial_value="start",
        redis_url="redis://localhost:6379"
    )
    
    try:
        # Connect and perform transitions
        await sb.connect()
        
        for value, reason, confidence in transitions:
            await sb.transition(value, reason, confidence)
        
        # Capture state before disconnect
        value_before = sb.value
        history_length_before = len(sb.history)
        
        # Disconnect
        await sb.disconnect()
        
        # Create new instance with same identity and reconnect
        sb2 = DistributedStatebit(
            identity="test_reconnect",
            initial_value="different",  # Different initial value
            redis_url="redis://localhost:6379"
        )
        await sb2.connect()
        
        # Verify state was restored from Redis
        assert sb2.value == value_before, f"Value mismatch after reconnection: {sb2.value} != {value_before}"
        assert len(sb2.history) == history_length_before, f"History length mismatch: {len(sb2.history)} != {history_length_before}"
        
        await sb2.disconnect()
        
    except Exception as e:
        # Clean up on error
        try:
            await sb.disconnect()
        except:
            pass
        raise e


@given(
    ttl=st.integers(min_value=1, max_value=5),  # Short TTL for testing
    wait_time=st.integers(min_value=6, max_value=10)  # Wait longer than TTL
)
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
async def test_ttl_expiration_honored(ttl, wait_time):
    """
    Feature: v0.2.0-enhanced-features, Property 10: TTL expiration is honored
    
    For any distributed Statebit with TTL configured, after the TTL expires,
    the data should no longer be retrievable from Redis
    
    Validates: Requirements 2.8
    """
    from statebits.distributed import DistributedStatebit
    import asyncio
    
    # Create distributed statebit with TTL
    sb = DistributedStatebit(
        identity="test_ttl",
        initial_value="start",
        redis_url="redis://localhost:6379",
        ttl=ttl
    )
    
    try:
        await sb.connect()
        
        # Perform a transition
        await sb.transition("value1", "test transition")
        
        # Verify data is in Redis
        snapshot = await sb.redis_backend.load_snapshot("test_ttl")
        assert snapshot is not None, "Data should be in Redis immediately after transition"
        
        # Wait for TTL to expire
        await asyncio.sleep(wait_time)
        
        # Verify data has expired
        snapshot_after = await sb.redis_backend.load_snapshot("test_ttl")
        assert snapshot_after is None, f"Data should have expired after {wait_time}s (TTL={ttl}s)"
        
        await sb.disconnect()
        
    except Exception as e:
        # Clean up on error
        try:
            await sb.disconnect()
        except:
            pass
        raise e
