# tests/conftest.py
"""
Pytest configuration and fixtures for Statebits tests.
"""

import pytest
import asyncio


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_statebit():
    """Create a sample Statebit for testing"""
    from statebits import Statebit
    return Statebit(identity="test_statebit", initial_value="initial")


@pytest.fixture
async def sample_async_statebit():
    """Create a sample AsyncStatebit for testing"""
    try:
        from statebits import AsyncStatebit
        return AsyncStatebit(identity="test_async_statebit", initial_value="initial")
    except ImportError:
        pytest.skip("AsyncStatebit not available")
