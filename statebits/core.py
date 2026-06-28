# src/statebits/core.py
"""
Core Statebits implementation with causal state tracking.
"""

import time
import json
import hashlib
import uuid
from typing import Any, Dict, List, Optional, Callable, Union, Type, Generator
from dataclasses import dataclass, asdict, field
from datetime import datetime
from enum import Enum
from copy import deepcopy
import threading
from contextlib import contextmanager

from .exceptions import StatebitError, TransitionError, IntegrityError, MergeError


class ConfidenceLevel(Enum):
    """Predefined confidence levels for transitions"""
    VERY_LOW = 0.1
    LOW = 0.3
    MEDIUM = 0.6
    HIGH = 0.8
    VERY_HIGH = 0.95
    CERTAIN = 1.0


class StatebitType(Enum):
    """Types of Statebits for different use cases"""
    BASIC = "basic"
    LEARNING = "learning"
    PERSISTENT = "persistent"
    DISTRIBUTED = "distributed"
    TEMPORAL = "temporal"


@dataclass
class StateTransition:
    """Represents a single state transition with full causal context"""
    from_value: Any
    to_value: Any
    reason: str
    timestamp: float
    confidence: float
    source: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    transition_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    duration: Optional[float] = None
    checksum: Optional[str] = field(default=None)
    
    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        
        # Generate checksum for integrity verification
        if self.checksum is None:
            self.checksum = self._generate_checksum()
    
    def _generate_checksum(self) -> str:
        """Generate checksum for integrity verification"""
        data = f"{self.from_value}{self.to_value}{self.reason}{self.timestamp}{self.confidence}"
        return hashlib.md5(data.encode()).hexdigest()[:8]
    
    def verify_checksum(self) -> bool:
        """Verify the integrity of this transition"""
        return self.checksum == self._generate_checksum()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert transition to dictionary"""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert transition to JSON string"""
        return json.dumps(self.to_dict(), default=str)
    
    def __eq__(self, other):
        if not isinstance(other, StateTransition):
            return False
        return self.transition_id == other.transition_id
    
    def __hash__(self):
        return hash(self.transition_id)


class StatebitValidator:
    """Validates state transitions and maintains consistency"""
    
    @staticmethod
    def validate_transition(statebit: 'Statebit', new_value: Any, reason: str) -> bool:
        """Validate if a transition is allowed"""
        # Override in subclasses for custom validation logic
        return True
    
    @staticmethod
    def validate_merge(statebit1: 'Statebit', statebit2: 'Statebit') -> bool:
        """Validate if two statebits can be merged"""
        return statebit1.identity != statebit2.identity
    
    @staticmethod
    def validate_fork(statebit: 'Statebit') -> bool:
        """Validate if a statebit can be forked"""
        return True


class Statebit:
    """
    Core Statebit implementation with causal tracking.
    
    A Statebit is a computational primitive that maintains a complete
    causal history of all state transitions with explanations.
    """
    
    def __init__(self, 
                 initial_value: Any = None, 
                 identity: Optional[str] = None,
                 description: Optional[str] = None,
                 statebit_type: StatebitType = StatebitType.BASIC,
                 validator: Optional[StatebitValidator] = None):
        self.value = initial_value
        self.identity = identity or self._generate_identity()
        self.description = description or f"Statebit {self.identity}"
        self.statebit_type = statebit_type
        self.validator = validator or StatebitValidator()
        self.history: List[StateTransition] = []
        self.created_at = time.time()
        self.metadata: Dict[str, Any] = {}
        self.children: List['Statebit'] = []
        self.parent: Optional['Statebit'] = None
        self._observers: List[Callable] = []
        self._lock = threading.RLock()
        self._version = 0
        self._is_frozen = False
        self._persistence_enabled = False
        
        # Initialize with creation transition
        if initial_value is not None:
            self._add_initial_transition(initial_value)
    
    def _add_initial_transition(self, value: Any) -> None:
        """Add initial transition without validation"""
        transition = StateTransition(
            from_value=None,
            to_value=value,
            reason="Initial state",
            timestamp=self.created_at,
            confidence=1.0,
            source="initialization",
            tags=['initial'],
            metadata={'version': self._version}
        )
        self.history.append(transition)
    
    @contextmanager
    def atomic_transition(self):
        """Context manager for atomic state transitions"""
        with self._lock:
            old_value = self.value
            old_history = self.history.copy()
            try:
                yield
            except Exception:
                # Rollback on error
                self.value = old_value
                self.history = old_history
                raise
    
    def transition(self, 
                  new_value: Any, 
                  reason: str = "", 
                  confidence: Union[float, ConfidenceLevel] = 1.0,
                  source: Optional[str] = None, 
                  tags: Optional[List[str]] = None,
                  validate: bool = True,
                  **metadata) -> 'Statebit':
        """
        Execute a state transition with full causal context.
        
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
        
        with self._lock:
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
                start_time = time.time()
                
                # Create transition record
                transition = StateTransition(
                    from_value=deepcopy(self.value),
                    to_value=deepcopy(new_value),
                    reason=reason or f"Transition {len(self.history) + 1}",
                    timestamp=start_time,
                    confidence=confidence,
                    source=source or f"transition_{len(self.history)}",
                    tags=tags or [],
                    metadata={**metadata, 'version': self._version + 1}
                )
                
                # Execute transition
                old_value = self.value
                self.value = new_value
                self._version += 1
                
                # Calculate duration
                transition.duration = time.time() - start_time
                
                # Record transition
                self.history.append(transition)
                
                # Notify observers
                self._notify_observers(transition)
                
                # Persist if enabled
                if self._persistence_enabled:
                    self._persist_state()
                
                return self
                
            except Exception as e:
                raise TransitionError(f"Failed to transition from {self.value} to {new_value}: {str(e)}")
    
    def batch_transition(self, transitions: List[Dict[str, Any]]) -> 'Statebit':
        """Execute multiple transitions atomically"""
        with self.atomic_transition():
            for t in transitions:
                self.transition(**t)
        return self
    
    def conditional_transition(self, 
                             condition: Callable[['Statebit'], bool],
                             new_value: Any,
                             reason: str = "",
                             **kwargs) -> bool:
        """Execute transition only if condition is met"""
        if condition(self):
            self.transition(new_value, reason, **kwargs)
            return True
        return False
    
    def explain(self, 
                depth: Optional[int] = None, 
                format: str = 'text',
                include_metadata: bool = True,
                filter_tags: Optional[List[str]] = None) -> str:
        """
        Generate explanation of current state.
        
        Args:
            depth: Number of recent transitions to include (None for all)
            format: Output format ('text', 'json', 'markdown')
            include_metadata: Whether to include metadata in explanations
            filter_tags: Only include transitions with these tags
            
        Returns:
            Formatted explanation string
        """
        with self._lock:
            if not self.history:
                return f"Statebit {self.identity}: No transitions recorded (value: {self.value})"
            
            transitions = self.history[-depth:] if depth else self.history
            
            # Filter by tags if specified
            if filter_tags:
                transitions = [t for t in transitions if any(tag in t.tags for tag in filter_tags)]
            
            if format == 'text':
                return self._text_explanation(transitions, include_metadata)
            elif format == 'json':
                return self._json_explanation(transitions, include_metadata)
            elif format == 'markdown':
                return self._markdown_explanation(transitions, include_metadata)
            else:
                raise ValueError(f"Unknown format: {format}")
    
    def query(self, predicate: Callable[[StateTransition], bool]) -> List[StateTransition]:
        """Query history with custom predicate"""
        with self._lock:
            return [t for t in self.history if predicate(t)]
    
    def get_transitions_by_tag(self, tag: str) -> List[StateTransition]:
        """Get all transitions with a specific tag"""
        return self.query(lambda t: tag in t.tags)
    
    def get_transitions_by_confidence(self, min_confidence: float) -> List[StateTransition]:
        """Get all transitions above a confidence threshold"""
        return self.query(lambda t: t.confidence >= min_confidence)
    
    def get_transitions_by_timerange(self, start_time: float, end_time: float) -> List[StateTransition]:
        """Get all transitions within a time range"""
        return self.query(lambda t: start_time <= t.timestamp <= end_time)
    
    def fork(self, reason: str = "forked", identity: Optional[str] = None) -> 'Statebit':
        """
        Create a new Statebit based on current state.
        
        Args:
            reason: Reason for forking
            identity: Optional identity for the new Statebit
            
        Returns:
            New Statebit instance
        """
        with self._lock:
            if not self.validator.validate_fork(self):
                raise TransitionError("Fork validation failed")
            
            child_identity = identity or f"{self.identity}_fork_{len(self.children)}"
            child = Statebit(
                initial_value=deepcopy(self.value),
                identity=child_identity,
                statebit_type=self.statebit_type,
                validator=self.validator
            )
            child.parent = self
            child.transition(self.value, f"Forked from {self.identity}: {reason}", tags=['fork'])
            self.children.append(child)
            return child
    
    def merge(self, other: 'Statebit', strategy: str = 'latest') -> 'Statebit':
        """
        Merge with another Statebit.
        
        Args:
            other: The Statebit to merge with
            strategy: Merge strategy ('latest', 'highest_confidence', 'manual', 'average')
            
        Returns:
            Self for method chaining
            
        Raises:
            MergeError: If merge fails
        """
        with self._lock:
            try:
                if not self.validator.validate_merge(self, other):
                    raise MergeError("Merge validation failed")
                
                if strategy == 'latest':
                    if (other.history and 
                        (not self.history or other.history[-1].timestamp > self.history[-1].timestamp)):
                        new_value = other.value
                        reason = f"Merged with {other.identity} (latest value)"
                        confidence = other.history[-1].confidence
                    else:
                        new_value = self.value
                        reason = f"Merged with {other.identity} (keeping current)"
                        confidence = self.history[-1].confidence if self.history else 1.0
                
                elif strategy == 'highest_confidence':
                    if (other.history and 
                        (not self.history or other.history[-1].confidence > self.history[-1].confidence)):
                        new_value = other.value
                        reason = f"Merged with {other.identity} (highest confidence)"
                        confidence = other.history[-1].confidence
                    else:
                        new_value = self.value
                        reason = f"Merged with {other.identity} (keeping current)"
                        confidence = self.history[-1].confidence if self.history else 1.0
                
                elif strategy == 'average':
                    # For numeric values, try to average
                    try:
                        new_value = (self.value + other.value) / 2
                        reason = f"Merged with {other.identity} (averaged values)"
                        confidence = (self.history[-1].confidence + other.history[-1].confidence) / 2 if self.history and other.history else 1.0
                    except (TypeError, AttributeError):
                        # Fall back to latest strategy
                        new_value = other.value if other.history else self.value
                        reason = f"Merged with {other.identity} (fallback to latest)"
                        confidence = other.history[-1].confidence if other.history else 1.0
                
                else:
                    raise ValueError(f"Unknown merge strategy: {strategy}")
                
                self.transition(
                    new_value, 
                    reason, 
                    confidence=confidence,
                    tags=['merge'],
                    merged_from=other.identity,
                    merge_strategy=strategy
                )
                return self
                
            except Exception as e:
                raise MergeError(f"Failed to merge with {other.identity}: {str(e)}")
    
    def get_causal_chain(self) -> List[StateTransition]:
        """Get the complete causal chain including parent history"""
        chain = []
        if self.parent:
            chain.extend(self.parent.get_causal_chain())
        chain.extend(self.history)
        return chain
    
    def verify_integrity(self) -> bool:
        """
        Verify the integrity of the causal chain.
        
        Returns:
            True if integrity is maintained, False otherwise
        """
        with self._lock:
            try:
                # Check transition checksums
                for transition in self.history:
                    if not transition.verify_checksum():
                        return False
                
                # Check causal chain
                for i, transition in enumerate(self.history):
                    if i == 0:
                        continue
                    
                    prev_transition = self.history[i-1]
                    if transition.from_value != prev_transition.to_value:
                        return False
                
                return True
                
            except Exception:
                return False
    
    def add_observer(self, observer: Callable[[StateTransition], None]) -> None:
        """Add an observer for state transitions"""
        with self._lock:
            self._observers.append(observer)
    
    def remove_observer(self, observer: Callable[[StateTransition], None]) -> None:
        """Remove an observer"""
        with self._lock:
            if observer in self._observers:
                self._observers.remove(observer)
    
    def rollback(self, steps: int = 1) -> 'Statebit':
        """
        Rollback to a previous state.
        
        Args:
            steps: Number of steps to rollback
            
        Returns:
            Self for method chaining
        """
        with self._lock:
            if steps >= len(self.history):
                raise ValueError("Cannot rollback beyond initial state")
            
            if steps <= 0:
                raise ValueError("Steps must be positive")
            
            target_transition = self.history[-(steps + 1)]
            self.transition(
                target_transition.from_value,
                f"Rolled back {steps} steps to {target_transition.transition_id}",
                tags=['rollback'],
                rollback_steps=steps,
                target_transition_id=target_transition.transition_id
            )
            return self
    
    def rollback_to_tag(self, tag: str) -> 'Statebit':
        """Rollback to the most recent transition with a specific tag"""
        with self._lock:
            for i in range(len(self.history) - 1, -1, -1):
                if tag in self.history[i].tags:
                    steps = len(self.history) - i - 1
                    if steps > 0:
                        return self.rollback(steps)
                    return self
            
            raise ValueError(f"No transition found with tag '{tag}'")
    
    def rollback_to_confidence(self, min_confidence: float) -> 'Statebit':
        """Rollback to the most recent transition with sufficient confidence"""
        with self._lock:
            for i in range(len(self.history) - 1, -1, -1):
                if self.history[i].confidence >= min_confidence:
                    steps = len(self.history) - i - 1
                    if steps > 0:
                        return self.rollback(steps)
                    return self
            
            raise ValueError(f"No transition found with confidence >= {min_confidence}")
    
    def freeze(self) -> None:
        """Freeze the Statebit to prevent further modifications"""
        with self._lock:
            self._is_frozen = True
    
    def unfreeze(self) -> None:
        """Unfreeze the Statebit to allow modifications"""
        with self._lock:
            self._is_frozen = False
    
    def is_frozen(self) -> bool:
        """Check if the Statebit is frozen"""
        return self._is_frozen
    
    def enable_persistence(self, storage_path: Optional[str] = None) -> None:
        """Enable automatic persistence of state changes"""
        self._persistence_enabled = True
        if storage_path:
            self.metadata['storage_path'] = storage_path
    
    def disable_persistence(self) -> None:
        """Disable automatic persistence"""
        self._persistence_enabled = False
    
    def _persist_state(self) -> None:
        """Persist current state (override in subclasses)"""
        pass
    
    def snapshot(self) -> Dict[str, Any]:
        """Create a snapshot of current state"""
        with self._lock:
            return {
                'identity': self.identity,
                'value': deepcopy(self.value),
                'description': self.description,
                'statebit_type': self.statebit_type.value,
                'created_at': self.created_at,
                'history': [t.to_dict() for t in self.history],
                'metadata': deepcopy(self.metadata),
                'version': self._version,
                'integrity_verified': self.verify_integrity(),
                'is_frozen': self._is_frozen,
                'child_identities': [c.identity for c in self.children],
                'parent_identity': self.parent.identity if self.parent else None
            }
    
    def restore_snapshot(self, snapshot: Dict[str, Any]) -> None:
        """Restore from a snapshot"""
        with self._lock:
            self.identity = snapshot['identity']
            self.value = snapshot['value']
            self.description = snapshot['description']
            self.statebit_type = StatebitType(snapshot.get('statebit_type', 'basic'))
            self.created_at = snapshot['created_at']
            self.metadata = snapshot['metadata']
            self._version = snapshot.get('version', 0)
            self._is_frozen = snapshot.get('is_frozen', False)
            
            # Restore history
            self.history = []
            for t_dict in snapshot['history']:
                transition = StateTransition(**t_dict)
                self.history.append(transition)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistical information about the Statebit"""
        with self._lock:
            if not self.history:
                return {'total_transitions': 0}
            
            confidences = [t.confidence for t in self.history]
            durations = [t.duration for t in self.history if t.duration is not None]
            
            stats = {
                'total_transitions': len(self.history),
                'average_confidence': sum(confidences) / len(confidences),
                'min_confidence': min(confidences),
                'max_confidence': max(confidences),
                'current_version': self._version,
                'created_at': self.created_at,
                'age_seconds': time.time() - self.created_at,
                'children_count': len(self.children),
                'has_parent': self.parent is not None,
                'is_frozen': self._is_frozen,
                'integrity_verified': self.verify_integrity()
            }
            
            if durations:
                stats.update({
                    'average_transition_duration': sum(durations) / len(durations),
                    'min_transition_duration': min(durations),
                    'max_transition_duration': max(durations)
                })
            
            # Tag statistics
            all_tags = []
            for t in self.history:
                all_tags.extend(t.tags)
            
            tag_counts = {}
            for tag in all_tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
            
            stats['tag_counts'] = tag_counts
            
            return stats
    
    def clear_history(self, keep_initial: bool = True) -> None:
        """Clear transition history"""
        with self._lock:
            if self._is_frozen:
                raise TransitionError("Cannot clear history of frozen Statebit")
            
            if keep_initial and self.history:
                self.history = self.history[:1]  # Keep only first transition
            else:
                self.history = []
    
    def _generate_identity(self) -> str:
        """Generate unique identity for this Statebit"""
        return str(uuid.uuid4())[:8]
    
    def _notify_observers(self, transition: StateTransition) -> None:
        """Notify all observers of a state transition"""
        for observer in self._observers:
            try:
                observer(transition)
            except Exception as e:
                # Log error but don't interrupt transition
                print(f"Observer error: {e}")
    
    def _text_explanation(self, transitions: List[StateTransition], include_metadata: bool) -> str:
        """Generate human-readable explanation"""
        # Use ASCII-safe characters for Windows compatibility
        check_mark = 'OK' if not self.verify_integrity() else 'VERIFIED'
        frozen_status = 'Yes' if self._is_frozen else 'No'
        
        explanation = f"Statebit {self.identity}: {self.description}\n"
        explanation += f"Type: {self.statebit_type.value}\n"
        explanation += f"Current value: {self.value}\n"
        explanation += f"Version: {self._version}\n"
        explanation += f"Created: {datetime.fromtimestamp(self.created_at)}\n"
        explanation += f"Transitions: {len(self.history)}\n"
        explanation += f"Frozen: {frozen_status}\n"
        explanation += f"Integrity: {check_mark}\n"
        
        if self.parent:
            explanation += f"Parent: {self.parent.identity}\n"
        if self.children:
            explanation += f"Children: {[c.identity for c in self.children]}\n"
        
        explanation += "\n"
        
        for i, t in enumerate(transitions):
            explanation += f"Step {i+1}: {t.from_value} → {t.to_value}\n"
            explanation += f"  Reason: {t.reason}\n"
            explanation += f"  Confidence: {t.confidence:.2f}\n"
            explanation += f"  Time: {datetime.fromtimestamp(t.timestamp)}\n"
            explanation += f"  Source: {t.source}\n"
            explanation += f"  ID: {t.transition_id}\n"
            
            if t.duration is not None:
                explanation += f"  Duration: {t.duration:.4f}s\n"
            
            if t.tags:
                explanation += f"  Tags: {', '.join(t.tags)}\n"
            
            if include_metadata and t.metadata:
                explanation += f"  Metadata: {t.metadata}\n"
            
            explanation += "\n"
        
        return explanation
    
    def _json_explanation(self, transitions: List[StateTransition], include_metadata: bool) -> str:
        """Generate JSON explanation"""
        data = {
            'identity': self.identity,
            'description': self.description,
            'statebit_type': self.statebit_type.value,
            'current_value': self.value,
            'version': self._version,
            'created_at': self.created_at,
            'is_frozen': self._is_frozen,
            'transitions': [t.to_dict() for t in transitions],
            'integrity_verified': self.verify_integrity(),
            'parent': self.parent.identity if self.parent else None,
            'children': [c.identity for c in self.children],
            'statistics': self.get_statistics()
        }
        
        if not include_metadata:
            for t in data['transitions']:
                t.pop('metadata', None)
        
        return json.dumps(data, indent=2, default=str)
    
    def _markdown_explanation(self, transitions: List[StateTransition], include_metadata: bool) -> str:
        """Generate Markdown explanation"""
        check_mark = '[OK]' if self.verify_integrity() else '[FAIL]'
        
        explanation = f"# Statebit: {self.identity}\n\n"
        explanation += f"**Description:** {self.description}\n"
        explanation += f"**Type:** {self.statebit_type.value}\n"
        explanation += f"**Current Value:** `{self.value}`\n"
        explanation += f"**Version:** {self._version}\n"
        explanation += f"**Created:** {datetime.fromtimestamp(self.created_at)}\n"
        explanation += f"**Transitions:** {len(self.history)}\n"
        explanation += f"**Frozen:** {'Yes' if self._is_frozen else 'No'}\n"
        explanation += f"**Integrity:** {check_mark}\n\n"
        
        if self.parent:
            explanation += f"**Parent:** {self.parent.identity}\n"
        if self.children:
            explanation += f"**Children:** {', '.join(c.identity for c in self.children)}\n"
        
        explanation += "\n## Transition History\n\n"
        
        for i, t in enumerate(transitions):
            explanation += f"### Step {i+1}: `{t.from_value}` → `{t.to_value}`\n\n"
            explanation += f"- **Reason:** {t.reason}\n"
            explanation += f"- **Confidence:** {t.confidence:.2f}\n"
            explanation += f"- **Time:** {datetime.fromtimestamp(t.timestamp)}\n"
            explanation += f"- **Source:** {t.source}\n"
            explanation += f"- **ID:** {t.transition_id}\n"
            
            if t.duration is not None:
                explanation += f"- **Duration:** {t.duration:.4f}s\n"
            
            if t.tags:
                explanation += f"- **Tags:** {', '.join(t.tags)}\n"
            
            if include_metadata and t.metadata:
                explanation += f"- **Metadata:** `{t.metadata}`\n"
            
            explanation += "\n"
        
        return explanation
    
    def __str__(self) -> str:
        return f"Statebit({self.identity}: {self.value})"
    
    def __repr__(self) -> str:
        return f"Statebit(identity='{self.identity}', value={self.value}, transitions={len(self.history)})"
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if exc_type is not None:
            # Log error but don't suppress
            print(f"Error in Statebit context: {exc_val}")
        return False


class StatebitsCollection:
    """Collection of related Statebits with group operations"""
    
    def __init__(self, name: str = "collection", description: Optional[str] = None):
        self.name = name
        self.description = description or f"Collection {name}"
        self.statebits: Dict[str, Statebit] = {}
        self.created_at = time.time()
        self.metadata: Dict[str, Any] = {}
        self._lock = threading.RLock()
    
    def add(self, statebit: Statebit) -> None:
        """Add a Statebit to the collection"""
        with self._lock:
            self.statebits[statebit.identity] = statebit
    
    def remove(self, identity: str) -> Optional[Statebit]:
        """Remove a Statebit from the collection"""
        with self._lock:
            return self.statebits.pop(identity, None)
    
    def get(self, identity: str) -> Optional[Statebit]:
        """Get a Statebit by identity"""
        with self._lock:
            return self.statebits.get(identity)
    
    def query_all(self, predicate: Callable[[Statebit], bool]) -> List[Statebit]:
        """Query all Statebits with a predicate"""
        with self._lock:
            return [sb for sb in self.statebits.values() if predicate(sb)]
    
    def bulk_transition(self, transitions: Dict[str, Dict[str, Any]]) -> Dict[str, bool]:
        """Execute transitions on multiple Statebits"""
        results = {}
        with self._lock:
            for identity, transition_kwargs in transitions.items():
                statebit = self.statebits.get(identity)
                if statebit:
                    try:
                        statebit.transition(**transition_kwargs)
                        results[identity] = True
                    except Exception as e:
                        results[identity] = False
                        print(f"Bulk transition failed for {identity}: {e}")
                else:
                    results[identity] = False
        return results
    
    def sync_collection(self, target_value: Any, reason: str = "Collection sync") -> None:
        """Sync all Statebits in collection to the same value"""
        with self._lock:
            for statebit in self.statebits.values():
                try:
                    statebit.transition(target_value, reason, tags=['sync'])
                except Exception as e:
                    print(f"Sync failed for {statebit.identity}: {e}")
    
    def get_collection_statistics(self) -> Dict[str, Any]:
        """Get aggregate statistics for the collection"""
        with self._lock:
            if not self.statebits:
                return {'total_statebits': 0}
            
            total_transitions = sum(len(sb.history) for sb in self.statebits.values())
            all_confidences = []
            integrity_count = 0
            
            for sb in self.statebits.values():
                if sb.history:
                    all_confidences.extend([t.confidence for t in sb.history])
                if sb.verify_integrity():
                    integrity_count += 1
            
            stats = {
                'total_statebits': len(self.statebits),
                'total_transitions': total_transitions,
                'average_transitions_per_statebit': total_transitions / len(self.statebits),
                'integrity_ratio': integrity_count / len(self.statebits),
                'created_at': self.created_at,
                'age_seconds': time.time() - self.created_at
            }
            
            if all_confidences:
                stats.update({
                    'average_confidence': sum(all_confidences) / len(all_confidences),
                    'min_confidence': min(all_confidences),
                    'max_confidence': max(all_confidences)
                })
            
            return stats
    
    def explain_collection(self, format: str = 'text') -> str:
        """Explain the entire collection"""
        with self._lock:
            if format == 'text':
                explanation = f"Statebits Collection: {self.name}\n"
                explanation += f"Description: {self.description}\n"
                explanation += f"Created: {datetime.fromtimestamp(self.created_at)}\n"
                explanation += f"Total Statebits: {len(self.statebits)}\n\n"
                
                for sb in self.statebits.values():
                    explanation += f"- {sb.identity}: {sb.value} ({len(sb.history)} transitions)\n"
                
                explanation += f"\nCollection Statistics:\n"
                stats = self.get_collection_statistics()
                for key, value in stats.items():
                    explanation += f"  {key}: {value}\n"
                
                return explanation
            
            elif format == 'json':
                return json.dumps({
                    'name': self.name,
                    'description': self.description,
                    'created_at': self.created_at,
                    'statistics': self.get_collection_statistics(),
                    'statebits': {k: v.snapshot() for k, v in self.statebits.items()}
                }, indent=2, default=str)
            
            elif format == 'markdown':
                explanation = f"# Statebits Collection: {self.name}\n\n"
                explanation += f"**Description:** {self.description}\n"
                explanation += f"**Created:** {datetime.fromtimestamp(self.created_at)}\n"
                explanation += f"**Total Statebits:** {len(self.statebits)}\n\n"
                
                explanation += "## Statebits Overview\n\n"
                for sb in self.statebits.values():
                    explanation += f"- **{sb.identity}:** `{sb.value}` ({len(sb.history)} transitions)\n"
                
                explanation += "\n## Collection Statistics\n\n"
                stats = self.get_collection_statistics()
                for key, value in stats.items():
                    explanation += f"- **{key}:** {value}\n"
                
                return explanation
            
            else:
                raise ValueError(f"Unknown format: {format}")
    
    def verify_all_integrity(self) -> Dict[str, bool]:
        """Verify integrity of all Statebits in collection"""
        with self._lock:
            return {identity: sb.verify_integrity() for identity, sb in self.statebits.items()}
    
    def create_snapshot(self) -> Dict[str, Any]:
        """Create a snapshot of the entire collection"""
        with self._lock:
            return {
                'name': self.name,
                'description': self.description,
                'created_at': self.created_at,
                'metadata': deepcopy(self.metadata),
                'statebits': {k: v.snapshot() for k, v in self.statebits.items()}
            }
    
    def restore_snapshot(self, snapshot: Dict[str, Any]) -> None:
        """Restore collection from snapshot"""
        with self._lock:
            self.name = snapshot['name']
            self.description = snapshot['description']
            self.created_at = snapshot['created_at']
            self.metadata = snapshot['metadata']
            
            # Clear existing statebits
            self.statebits.clear()
            
            # Restore statebits
            for identity, sb_snapshot in snapshot['statebits'].items():
                statebit = Statebit()
                statebit.restore_snapshot(sb_snapshot)
                self.statebits[identity] = statebit
    
    def __len__(self) -> int:
        return len(self.statebits)
    
    def __contains__(self, identity: str) -> bool:
        return identity in self.statebits
    
    def __iter__(self):
        return iter(self.statebits.values())
    
    def __getitem__(self, identity: str) -> Statebit:
        return self.statebits[identity]
    
    def __setitem__(self, identity: str, statebit: Statebit) -> None:
        self.statebits[identity] = statebit


class LearningStatebit(Statebit):
    """Self-adapting Statebit with learning capabilities"""
    
    def __init__(self, *args, **kwargs):
        kwargs['statebit_type'] = StatebitType.LEARNING
        super().__init__(*args, **kwargs)
        self.learning_history: List[Dict[str, Any]] = []
        self.adaptation_count = 0
        self.learning_rate = 0.1
        self.confidence_threshold = 0.7
        self.adaptation_strategy = 'gradient'
        self.feedback_buffer: List[Dict[str, Any]] = []
        self.max_buffer_size = 100
    
    def adapt_reasoning(self, feedback: Dict[str, Any]) -> None:
        """
        Adapt reasoning patterns based on feedback.
        
        Args:
            feedback: Dictionary containing feedback information
        """
        with self._lock:
            # Add to feedback buffer
            self.feedback_buffer.append({
                'timestamp': time.time(),
                'feedback': feedback,
                'pre_adaptation_value': deepcopy(self.value)
            })
            
            # Limit buffer size
            if len(self.feedback_buffer) > self.max_buffer_size:
                self.feedback_buffer.pop(0)
            
            # Record learning event
            self.learning_history.append({
                'timestamp': time.time(),
                'feedback': feedback,
                'adaptation_id': self.adaptation_count,
                'pre_adaptation_value': deepcopy(self.value),
                'learning_rate': self.learning_rate,
                'strategy': self.adaptation_strategy
            })
            
            self.adaptation_count += 1
            
            # Calculate adaptation based on strategy
            if self.adaptation_strategy == 'gradient':
                confidence_adjustment = self._calculate_gradient_adjustment(feedback)
            elif self.adaptation_strategy == 'momentum':
                confidence_adjustment = self._calculate_momentum_adjustment(feedback)
            else:
                confidence_adjustment = self._calculate_simple_adjustment(feedback)
            
            # Calculate new confidence
            current_confidence = self.history[-1].confidence if self.history else 0.8
            new_confidence = max(0.1, min(1.0, current_confidence + confidence_adjustment))
            
            # Adapt value if needed
            adapted_value = self._adapt_value(feedback)
            
            # Perform adaptation transition
            self.transition(
                adapted_value,
                f"Learning adaptation #{self.adaptation_count}",
                confidence=new_confidence,
                tags=['learning', 'adaptation'],
                feedback_summary=feedback,
                learning_rate=self.learning_rate,
                adaptation_strategy=self.adaptation_strategy,
                confidence_adjustment=confidence_adjustment
            )
    
    def _calculate_gradient_adjustment(self, feedback: Dict[str, Any]) -> float:
        """Calculate confidence adjustment using gradient-based approach"""
        success_rate = feedback.get('success', 0.5)
        error_magnitude = feedback.get('error_magnitude', 0.5)
        
        # Gradient based on recent performance
        recent_feedback = self.feedback_buffer[-10:] if len(self.feedback_buffer) >= 10 else self.feedback_buffer
        if recent_feedback:
            recent_success_rate = sum(f['feedback'].get('success', 0.5) for f in recent_feedback) / len(recent_feedback)
            gradient = (success_rate - recent_success_rate) * self.learning_rate
        else:
            gradient = (success_rate - 0.5) * self.learning_rate
        
        return gradient * (1 - error_magnitude)
    
    def _calculate_momentum_adjustment(self, feedback: Dict[str, Any]) -> float:
        """Calculate confidence adjustment using momentum-based approach"""
        base_adjustment = self._calculate_simple_adjustment(feedback)
        
        # Add momentum from recent adjustments
        if len(self.learning_history) >= 2:
            recent_adjustments = [
                event.get('confidence_adjustment', 0) 
                for event in self.learning_history[-3:]
            ]
            momentum = sum(recent_adjustments) / len(recent_adjustments) * 0.3
            return base_adjustment + momentum
        
        return base_adjustment
    
    def _calculate_simple_adjustment(self, feedback: Dict[str, Any]) -> float:
        """Calculate simple confidence adjustment"""
        if feedback.get('success', False):
            return self.learning_rate
        else:
            return -self.learning_rate
    
    def _adapt_value(self, feedback: Dict[str, Any]) -> Any:
        """Adapt the value based on feedback"""
        # Override in subclasses for specific adaptation logic
        return self.value
    
    def set_learning_rate(self, rate: float) -> None:
        """Set the learning rate for adaptations"""
        if not 0.0 <= rate <= 1.0:
            raise ValueError("Learning rate must be between 0.0 and 1.0")
        self.learning_rate = rate
    
    def set_adaptation_strategy(self, strategy: str) -> None:
        """Set the adaptation strategy"""
        valid_strategies = ['gradient', 'momentum', 'simple']
        if strategy not in valid_strategies:
            raise ValueError(f"Strategy must be one of: {valid_strategies}")
        self.adaptation_strategy = strategy
    
    def set_confidence_threshold(self, threshold: float) -> None:
        """Set the confidence threshold"""
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("Confidence threshold must be between 0.0 and 1.0")
        self.confidence_threshold = threshold
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Get summary of learning progress"""
        with self._lock:
            recent_performance = []
            if self.feedback_buffer:
                recent_performance = [f['feedback'].get('success', 0.5) for f in self.feedback_buffer[-10:]]
            
            return {
                'total_adaptations': self.adaptation_count,
                'learning_events': len(self.learning_history),
                'learning_rate': self.learning_rate,
                'adaptation_strategy': self.adaptation_strategy,
                'confidence_threshold': self.confidence_threshold,
                'recent_feedback_count': len(self.feedback_buffer),
                'recent_performance': recent_performance,
                'average_recent_performance': sum(recent_performance) / len(recent_performance) if recent_performance else 0.0,
                'recent_feedback': self.learning_history[-3:] if self.learning_history else [],
                'average_confidence': sum(t.confidence for t in self.history) / len(self.history) if self.history else 0.0,
                'is_confident': self.is_confident()
            }
    
    def is_confident(self) -> bool:
        """Check if current state meets confidence threshold"""
        if not self.history:
            return False
        return self.history[-1].confidence >= self.confidence_threshold
    
    def reset_learning(self) -> None:
        """Reset learning history and buffers"""
        with self._lock:
            self.learning_history.clear()
            self.feedback_buffer.clear()
            self.adaptation_count = 0
    
    def get_adaptation_trend(self, window_size: int = 10) -> Dict[str, Any]:
        """Get trend analysis of recent adaptations"""
        with self._lock:
            if len(self.learning_history) < 2:
                return {'trend': 'insufficient_data'}
            
            recent_events = self.learning_history[-window_size:]
            confidences = []
            successes = []
            
            for event in recent_events:
                # Get confidence from corresponding transition
                transitions_at_time = [t for t in self.history if abs(t.timestamp - event['timestamp']) < 1.0]
                if transitions_at_time:
                    confidences.append(transitions_at_time[-1].confidence)
                
                successes.append(event['feedback'].get('success', 0.5))
            
            if not confidences:
                return {'trend': 'no_confidence_data'}
            
            # Calculate trends
            confidence_trend = 'improving' if confidences[-1] > confidences[0] else 'declining'
            success_trend = 'improving' if successes[-1] > successes[0] else 'declining'
            
            return {
                'trend': f"confidence_{confidence_trend}_success_{success_trend}",
                'confidence_change': confidences[-1] - confidences[0],
                'success_rate_change': successes[-1] - successes[0],
                'window_size': len(recent_events),
                'average_confidence': sum(confidences) / len(confidences),
                'average_success_rate': sum(successes) / len(successes)
            }


class TemporalStatebit(Statebit):
    """Statebit with time-based features and temporal reasoning"""
    
    def __init__(self, *args, **kwargs):
        kwargs['statebit_type'] = StatebitType.TEMPORAL
        super().__init__(*args, **kwargs)
        self.temporal_patterns: Dict[str, Any] = {}
        self.time_windows: Dict[str, List[float]] = {}
        self.prediction_horizon = 3600  # 1 hour in seconds
        self.temporal_threshold = 0.1  # Minimum time between transitions
    
    def transition(self, *args, **kwargs):
        """Override transition to add temporal validation"""
        # Check temporal threshold
        if (self.history and 
            time.time() - self.history[-1].timestamp < self.temporal_threshold):
            raise TransitionError("Transition too soon - temporal threshold not met")
        
        result = super().transition(*args, **kwargs)
        self._update_temporal_patterns()
        return result
    
    def _update_temporal_patterns(self):
        """Update temporal patterns based on recent transitions"""
        if len(self.history) < 2:
            return
        
        # Calculate time intervals
        intervals = []
        for i in range(1, len(self.history)):
            interval = self.history[i].timestamp - self.history[i-1].timestamp
            intervals.append(interval)
        
        # Update patterns
        self.temporal_patterns.update({
            'average_interval': sum(intervals) / len(intervals),
            'min_interval': min(intervals),
            'max_interval': max(intervals),
            'recent_intervals': intervals[-10:],
            'last_updated': time.time()
        })
    
    def predict_next_transition(self) -> Dict[str, Any]:
        """Predict when the next transition might occur"""
        if not self.temporal_patterns:
            return {'prediction': 'insufficient_data'}
        
        avg_interval = self.temporal_patterns['average_interval']
        last_transition = self.history[-1].timestamp if self.history else time.time()
        
        predicted_time = last_transition + avg_interval
        confidence = min(1.0, len(self.history) / 10.0)  # More history = more confidence
        
        return {
            'predicted_timestamp': predicted_time,
            'predicted_datetime': datetime.fromtimestamp(predicted_time),
            'confidence': confidence,
            'time_until_prediction': predicted_time - time.time(),
            'based_on_intervals': len(self.temporal_patterns.get('recent_intervals', []))
        }
    
    def get_temporal_summary(self) -> Dict[str, Any]:
        """Get summary of temporal patterns"""
        with self._lock:
            summary = {
                'temporal_threshold': self.temporal_threshold,
                'prediction_horizon': self.prediction_horizon,
                'patterns': deepcopy(self.temporal_patterns),
                'next_transition_prediction': self.predict_next_transition()
            }
            
            if self.history:
                summary.update({
                    'total_time_span': self.history[-1].timestamp - self.history[0].timestamp,
                    'transitions_per_hour': len(self.history) / max(1, (time.time() - self.created_at) / 3600),
                    'most_recent_transition': self.history[-1].timestamp,
                    'time_since_last_transition': time.time() - self.history[-1].timestamp
                })
            
            return summary
    
    def set_temporal_threshold(self, threshold: float) -> None:
        """Set minimum time between transitions"""
        if threshold < 0:
            raise ValueError("Temporal threshold must be non-negative")
        self.temporal_threshold = threshold


class PersistentStatebit(Statebit):
    """Statebit with automatic persistence capabilities"""
    
    def __init__(self, *args, storage_path: Optional[str] = None, **kwargs):
        kwargs['statebit_type'] = StatebitType.PERSISTENT
        super().__init__(*args, **kwargs)
        self.storage_path = storage_path or f"statebit_{self.identity}.json"
        self.auto_save_interval = 60  # Save every minute
        self.last_save_time = time.time()
        self.enable_persistence(self.storage_path)
    
    def _persist_state(self) -> None:
        """Persist current state to storage"""
        try:
            snapshot = self.snapshot()
            with open(self.storage_path, 'w') as f:
                json.dump(snapshot, f, indent=2, default=str)
            self.last_save_time = time.time()
        except Exception as e:
            print(f"Failed to persist state: {e}")
    
    def load_from_storage(self) -> bool:
        """Load state from storage"""
        try:
            with open(self.storage_path, 'r') as f:
                snapshot = json.load(f)
            self.restore_snapshot(snapshot)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            print(f"Failed to load from storage: {e}")
            return False
    
    def should_auto_save(self) -> bool:
        """Check if auto-save should be triggered"""
        return (time.time() - self.last_save_time) >= self.auto_save_interval
    
    def transition(self, *args, **kwargs):
        """Override transition to add auto-save"""
        result = super().transition(*args, **kwargs)
        
        if self.should_auto_save():
            self._persist_state()
        
        return result 