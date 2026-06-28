# statebits/async_support.py
"""
Async support for Statebits with full async/await integration.
"""

import asyncio
from typing import Any, Dict, List, Optional, Callable, Union, Awaitable
from copy import deepcopy

from .core import Statebit, StateTransition, ConfidenceLevel, StatebitType, StatebitValidator
from .exceptions import TransitionError


class AsyncStatebit(Statebit):
    """
    Async-enabled Statebit with full async/await support.
    
    Provides non-blocking state management using asyncio primitives.
    All operations are async-safe and maintain the same causal tracking
    guarantees as the synchronous Statebit.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._async_lock = asyncio.Lock()
        self._async_observers: List[Callable[[StateTransition], Awaitable[None]]] = []
    
    async def transition(
        self,
        new_value: Any,
        reason: str = "",
        confidence: Union[float, ConfidenceLevel] = 1.0,
        source: Optional[str] = None,
        tags: Optional[List[str]] = None,
        validate: bool = True,
        **metadata
    ) -> 'AsyncStatebit':
        """
        Execute an async state transition with full causal context.
        
        Args:
            new_value: The new state value
            reason: Human-readable explanation for the transition
            confidence: Confidence level (0.0-1.0) or ConfidenceLevel enum
            source: Source identifier for the transition
            tags: List of tags for categorization
            validate: Whether to validate the transition
            **metadata: Additional metadata for the transition
            
        Returns:
            Self for method chaining
            
        Raises:
            TransitionError: If transition fails validation
        """
        if self._is_frozen:
            raise TransitionError("Cannot modify frozen Statebit")
        
        async with self._async_lock:
            try:
                # Handle confidence level enum
                if isinstance(confidence, ConfidenceLevel):
                    confidence = confidence.value
                
                # Validate confidence
                if not 0.0 <= confidence <= 1.0:
                    raise ValueError("Confidence must be between 0.0 and 1.0")
                
                # Validate transition if requested
                if validate and not self.validator.validate_transition(self, new_value, reason):
                    raise TransitionError(f"Transition validation failed: {reason}")
                
                # Record start time for duration calculation
                import time
                start_time = time.time()
                
                # Create transition record
                transition = StateTransition(
                    from_value=deepcopy(self.value),
                    to_value=deepcopy(new_value),
                    reason=reason or f"Transition {len(self.history) + 1}",
                    timestamp=start_time,
                    confidence=confidence,
                    source=source or f"async_transition_{len(self.history)}",
                    tags=tags or [],
                    metadata={**metadata, 'version': self._version + 1, 'async': True}
                )
                
                # Execute transition
                self.value = new_value
                self._version += 1
                
                # Calculate duration
                transition.duration = time.time() - start_time
                
                # Record transition
                self.history.append(transition)
                
                # Notify async observers (non-blocking)
                await self._notify_async_observers(transition)
                
                # Persist if enabled
                if self._persistence_enabled:
                    await self._persist_state_async()
                
                return self
                
            except Exception as e:
                raise TransitionError(f"Failed to transition from {self.value} to {new_value}: {str(e)}")
    
    async def batch_transition(
        self,
        transitions: List[Dict[str, Any]]
    ) -> 'AsyncStatebit':
        """
        Execute multiple transitions atomically.
        
        Args:
            transitions: List of transition parameters
            
        Returns:
            Self for method chaining
        """
        async with self.async_atomic_transition():
            for t in transitions:
                await self.transition(**t)
        return self
    
    async def conditional_transition(
        self,
        condition: Callable[['AsyncStatebit'], Awaitable[bool]],
        new_value: Any,
        reason: str = "",
        **kwargs
    ) -> bool:
        """
        Execute transition only if async condition is met.
        
        Args:
            condition: Async function that returns bool
            new_value: The new state value
            reason: Reason for transition
            **kwargs: Additional transition parameters
            
        Returns:
            True if transition was executed, False otherwise
        """
        if await condition(self):
            await self.transition(new_value, reason, **kwargs)
            return True
        return False
    
    def add_async_observer(
        self,
        observer: Callable[[StateTransition], Awaitable[None]]
    ) -> None:
        """
        Add an async observer for state transitions.
        
        Args:
            observer: Async function to call on state changes
        """
        self._async_observers.append(observer)
    
    def remove_async_observer(
        self,
        observer: Callable[[StateTransition], Awaitable[None]]
    ) -> None:
        """Remove an async observer"""
        if observer in self._async_observers:
            self._async_observers.remove(observer)
    
    async def _notify_async_observers(self, transition: StateTransition) -> None:
        """Notify all async observers of a state transition"""
        if self._async_observers:
            # Run all observers concurrently
            await asyncio.gather(
                *[observer(transition) for observer in self._async_observers],
                return_exceptions=True
            )
    
    async def _persist_state_async(self) -> None:
        """Async persistence hook (override in subclasses)"""
        pass
    
    async def __aenter__(self) -> 'AsyncStatebit':
        """Async context manager entry for atomic transitions"""
        await self._async_lock.acquire()
        self._snapshot_value = deepcopy(self.value)
        self._snapshot_history = self.history.copy()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit with rollback on error"""
        try:
            if exc_type is not None:
                # Rollback on exception
                self.value = self._snapshot_value
                self.history = self._snapshot_history
        finally:
            self._async_lock.release()
            delattr(self, '_snapshot_value')
            delattr(self, '_snapshot_history')
    
    def async_atomic_transition(self):
        """
        Context manager for atomic async transitions.
        
        Usage:
            async with statebit.async_atomic_transition():
                await statebit.transition(...)
                await statebit.transition(...)
        """
        return self


__all__ = ['AsyncStatebit']
