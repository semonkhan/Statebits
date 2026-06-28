# statebits/distributed.py
"""
Distributed state management with Redis backend.
"""

import json
import asyncio
from typing import Any, Dict, List, Optional
from copy import deepcopy

try:
    import redis.asyncio as aioredis
    _has_redis = True
except ImportError:
    _has_redis = False

from .async_support import AsyncStatebit
from .core import StateTransition
from .exceptions import StatebitError


class DistributedError(StatebitError):
    """Distributed state operation errors"""
    pass


class ConflictError(DistributedError):
    """Concurrent modification conflict"""
    pass


class SynchronizationError(DistributedError):
    """State synchronization failure"""
    pass


class RedisBackend:
    """Redis backend for distributed state storage and pub/sub"""
    
    def __init__(
        self,
        url: str = "redis://localhost:6379",
        namespace: str = "statebits",
        password: Optional[str] = None,
        db: int = 0
    ):
        if not _has_redis:
            raise ImportError("redis is required for distributed state. Install with: pip install redis")
        
        self.url = url
        self.namespace = namespace
        self.password = password
        self.db = db
        self._client: Optional[aioredis.Redis] = None
        self._pubsub: Optional[aioredis.client.PubSub] = None
    
    async def connect(self) -> None:
        """Establish Redis connection"""
        self._client = await aioredis.from_url(
            self.url,
            password=self.password,
            db=self.db,
            decode_responses=True
        )
        self._pubsub = self._client.pubsub()
    
    async def disconnect(self) -> None:
        """Close Redis connection"""
        if self._pubsub:
            await self._pubsub.close()
        if self._client:
            await self._client.close()
    
    def _make_key(self, identity: str) -> str:
        """Generate Redis key for statebit"""
        return f"{self.namespace}:statebit:{identity}"
    
    def _make_channel(self, identity: str) -> str:
        """Generate Redis pub/sub channel for statebit"""
        return f"{self.namespace}:channel:{identity}"
    
    async def save_snapshot(
        self,
        identity: str,
        snapshot: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> None:
        """Save statebit snapshot to Redis"""
        key = self._make_key(identity)
        data = json.dumps(snapshot, default=str)
        
        if ttl:
            await self._client.setex(key, ttl, data)
        else:
            await self._client.set(key, data)
    
    async def load_snapshot(self, identity: str) -> Optional[Dict[str, Any]]:
        """Load statebit snapshot from Redis"""
        key = self._make_key(identity)
        data = await self._client.get(key)
        
        if data:
            return json.loads(data)
        return None
    
    async def publish_transition(
        self,
        identity: str,
        transition: StateTransition,
        source_process: str
    ) -> None:
        """Publish state transition to Redis pub/sub"""
        channel = self._make_channel(identity)
        message = {
            "transition_id": transition.transition_id,
            "from_value": transition.from_value,
            "to_value": transition.to_value,
            "reason": transition.reason,
            "timestamp": transition.timestamp,
            "confidence": transition.confidence,
            "source": transition.source,
            "tags": transition.tags,
            "metadata": transition.metadata,
            "source_process": source_process,
        }
        await self._client.publish(channel, json.dumps(message, default=str))
    
    async def subscribe(self, identity: str) -> None:
        """Subscribe to state changes for a statebit"""
        channel = self._make_channel(identity)
        await self._pubsub.subscribe(channel)
    
    async def unsubscribe(self, identity: str) -> None:
        """Unsubscribe from state changes"""
        channel = self._make_channel(identity)
        await self._pubsub.unsubscribe(channel)
    
    async def get_message(self, timeout: float = 1.0) -> Optional[Dict[str, Any]]:
        """Get next message from subscribed channels"""
        message = await self._pubsub.get_message(timeout=timeout)
        if message and message['type'] == 'message':
            return json.loads(message['data'])
        return None


class DistributedStatebit(AsyncStatebit):
    """
    Distributed Statebit with Redis backend.
    
    Enables state sharing across multiple processes using Redis for
    storage and pub/sub for synchronization.
    """
    
    def __init__(
        self,
        identity: str,
        redis_url: str = "redis://localhost:6379",
        namespace: str = "statebits",
        conflict_strategy: str = "latest",
        ttl: Optional[int] = None,
        **kwargs
    ):
        super().__init__(identity=identity, **kwargs)
        
        self.redis_backend = RedisBackend(url=redis_url, namespace=namespace)
        self.conflict_strategy = conflict_strategy
        self.ttl = ttl
        self._process_id = f"pid-{id(self)}"
        self._listener_task: Optional[asyncio.Task] = None
        self._connected = False
    
    async def connect(self) -> None:
        """Establish Redis connection and subscribe to updates"""
        await self.redis_backend.connect()
        await self.redis_backend.subscribe(self.identity)
        
        # Load existing state from Redis
        snapshot = await self.redis_backend.load_snapshot(self.identity)
        if snapshot:
            self.restore_snapshot(snapshot)
        
        # Start listening for remote changes
        self._listener_task = asyncio.create_task(self._listen_for_changes())
        self._connected = True
    
    async def disconnect(self) -> None:
        """Close Redis connection gracefully"""
        if self._listener_task:
            self._listener_task.cancel()
            try:
                await self._listener_task
            except asyncio.CancelledError:
                pass
        
        await self.redis_backend.unsubscribe(self.identity)
        await self.redis_backend.disconnect()
        self._connected = False
    
    async def transition(self, *args, **kwargs) -> 'DistributedStatebit':
        """Execute distributed state transition with conflict resolution"""
        if not self._connected:
            raise DistributedError("Not connected to Redis. Call connect() first.")
        
        # Execute local transition
        await super().transition(*args, **kwargs)
        
        # Save to Redis
        await self.sync()
        
        # Publish change
        latest_transition = self.history[-1]
        await self.redis_backend.publish_transition(
            self.identity,
            latest_transition,
            self._process_id
        )
        
        return self
    
    async def sync(self) -> None:
        """Manually synchronize with Redis backend"""
        snapshot = self.snapshot()
        await self.redis_backend.save_snapshot(self.identity, snapshot, self.ttl)
    
    async def _listen_for_changes(self) -> None:
        """Listen for remote state changes"""
        while True:
            try:
                message = await self.redis_backend.get_message(timeout=1.0)
                if message and message.get('source_process') != self._process_id:
                    await self._handle_remote_change(message)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error listening for changes: {e}")
                await asyncio.sleep(1.0)
    
    async def _handle_remote_change(self, message: Dict[str, Any]) -> None:
        """Handle state change from another process"""
        async with self._async_lock:
            # Create transition from message
            remote_transition = StateTransition(
                from_value=message['from_value'],
                to_value=message['to_value'],
                reason=message['reason'],
                timestamp=message['timestamp'],
                confidence=message['confidence'],
                source=message.get('source'),
                tags=message.get('tags', []),
                metadata={**message.get('metadata', {}), 'replicated': True},
                transition_id=message['transition_id']
            )
            
            # Apply conflict resolution
            if self.conflict_strategy == "latest":
                if remote_transition.timestamp > self.history[-1].timestamp:
                    self.value = remote_transition.to_value
                    self.history.append(remote_transition)
                    self._version += 1
            
            elif self.conflict_strategy == "highest_confidence":
                if remote_transition.confidence > self.history[-1].confidence:
                    self.value = remote_transition.to_value
                    self.history.append(remote_transition)
                    self._version += 1
            
            else:
                raise ConflictError(f"Unknown conflict strategy: {self.conflict_strategy}")


__all__ = [
    'RedisBackend',
    'DistributedStatebit',
    'DistributedError',
    'ConflictError',
    'SynchronizationError',
]
