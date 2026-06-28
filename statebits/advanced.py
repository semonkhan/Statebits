
# src/statebits/advanced.py
"""
Advanced features for Statebits
"""

import threading
import time
from typing import Callable, List, Dict, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
import asyncio
from concurrent.futures import ThreadPoolExecutor

from .core import Statebit, StatebitsCollection, StateTransition
from .exceptions import TransitionError, ValidationError


class StatebitsNetwork:
    """Network of interconnected Statebits"""
    
    def __init__(self):
        self.nodes: Dict[str, Statebit] = {}
        self.connections: Dict[str, List[str]] = {}
        self.propagation_rules: Dict[str, Callable] = {}
    
    def add_node(self, statebit: Statebit) -> None:
        """Add a Statebit to the network"""
        self.nodes[statebit.identity] = statebit
        self.connections[statebit.identity] = []
    
    def connect(self, from_id: str, to_id: str, 
                propagation_rule: Optional[Callable] = None) -> None:
        """Connect two Statebits with optional propagation rule"""
        if from_id not in self.nodes or to_id not in self.nodes:
            raise ValueError("Both nodes must exist in network")
        
        self.connections[from_id].append(to_id)
        
        if propagation_rule:
            self.propagation_rules[f"{from_id}->{to_id}"] = propagation_rule
    
    def propagate_change(self, source_id: str, transition: StateTransition) -> None:
        """Propagate change from source to connected nodes"""
        if source_id not in self.connections:
            return
        
        for target_id in self.connections[source_id]:
            rule_key = f"{source_id}->{target_id}"
            target_node = self.nodes[target_id]
            
            if rule_key in self.propagation_rules:
                # Apply custom rule
                rule = self.propagation_rules[rule_key]
                new_value = rule(target_node.value, transition)
                reason = f"Propagated from {source_id}: {transition.reason}"
                target_node.set(new_value, reason=reason, 
                              confidence=transition.confidence * 0.9)
            else:
                # Default propagation: copy value
                target_node.set(transition.to_value, 
                              reason=f"Propagated from {source_id}",
                              confidence=transition.confidence * 0.8)
    
    def get_network_state(self) -> Dict[str, Any]:
        """Get current state of entire network"""
        return {
            node_id: {
                'value': node.value,
                'last_updated': max([t.timestamp for t in node.history], default=0),
                'connections': self.connections[node_id]
            }
            for node_id, node in self.nodes.items()
        }


class StatebitsScheduler:
    """Scheduler for automated Statebit operations"""
    
    def __init__(self):
        self.tasks: List[Dict[str, Any]] = []
        self.running = False
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    def schedule_periodic(self, statebit: Statebit, 
                         interval: timedelta, 
                         operation: Callable) -> str:
        """Schedule periodic operation on Statebit"""
        task_id = f"periodic_{len(self.tasks)}"
        
        task = {
            'id': task_id,
            'type': 'periodic',
            'statebit': statebit,
            'interval': interval,
            'operation': operation,
            'last_run': datetime.now(),
            'active': True
        }
        
        self.tasks.append(task)
        return task_id
    
    def schedule_conditional(self, statebit: Statebit,
                           condition: Callable,
                           operation: Callable) -> str:
        """Schedule operation based on condition"""
        task_id = f"conditional_{len(self.tasks)}"
        
        task = {
            'id': task_id,
            'type': 'conditional',
            'statebit': statebit,
            'condition': condition,
            'operation': operation,
            'active': True
        }
        
        self.tasks.append(task)
        return task_id
    
    def start(self) -> None:
        """Start scheduler"""
        self.running = True
        self.executor.submit(self._run_scheduler)
    
    def stop(self) -> None:
        """Stop scheduler"""
        self.running = False
    
    def _run_scheduler(self) -> None:
        """Main scheduler loop"""
        while self.running:
            current_time = datetime.now()
            
            for task in self.tasks:
                if not task['active']:
                    continue
                
                try:
                    if task['type'] == 'periodic':
                        if current_time - task['last_run'] >= task['interval']:
                            task['operation'](task['statebit'])
                            task['last_run'] = current_time
                    
                    elif task['type'] == 'conditional':
                        if task['condition'](task['statebit']):
                            task['operation'](task['statebit'])
                
                except Exception as e:
                    print(f"Error in scheduled task {task['id']}: {e}")
            
            time.sleep(1)  # Check every second


class StatebitsML:
    """Machine Learning utilities for Statebits"""
    
    @staticmethod
    def predict_next_state(statebit: Statebit, 
                          method: str = 'markov') -> Dict[str, Any]:
        """Predict next state based on history"""
        if not statebit.history:
            return {'prediction': None, 'confidence': 0.0}
        
        if method == 'markov':
            return StatebitsML._markov_prediction(statebit)
        elif method == 'trend':
            return StatebitsML._trend_prediction(statebit)
        else:
            raise ValueError(f"Unknown prediction method: {method}")
    
    @staticmethod
    def _markov_prediction(statebit: Statebit) -> Dict[str, Any]:
        """Simple Markov chain prediction"""
        if len(statebit.history) < 2:
            return {'prediction': statebit.value, 'confidence': 0.5}
        
        # Count transitions
        transitions = {}
        for i in range(len(statebit.history) - 1):
            current = statebit.history[i].to_value
            next_val = statebit.history[i + 1].to_value
            
            if current not in transitions:
                transitions[current] = {}
            if next_val not in transitions[current]:
                transitions[current][next_val] = 0
            
            transitions[current][next_val] += 1
        
        # Predict based on current state
        current_state = statebit.value
        if current_state not in transitions:
            return {'prediction': current_state, 'confidence': 0.1}
        
        # Find most likely next state
        next_states = transitions[current_state]
        total_transitions = sum(next_states.values())
        
        most_likely = max(next_states, key=next_states.get)
        confidence = next_states[most_likely] / total_transitions
        
        return {
            'prediction': most_likely,
            'confidence': confidence,
            'probabilities': {k: v/total_transitions for k, v in next_states.items()}
        }
    
    @staticmethod
    def _trend_prediction(statebit: Statebit) -> Dict[str, Any]:
        """Trend-based prediction"""
        if len(statebit.history) < 3:
            return {'prediction': statebit.value, 'confidence': 0.5}
        
        # Look at recent trend
        recent_values = [t.to_value for t in statebit.history[-3:]]
        
        if isinstance(recent_values[0], (int, float)):
            # Numeric trend
            diffs = [recent_values[i+1] - recent_values[i] for i in range(len(recent_values)-1)]
            avg_diff = sum(diffs) / len(diffs)
            prediction = recent_values[-1] + avg_diff
            
            # Confidence based on trend consistency
            diff_variance = sum((d - avg_diff)**2 for d in diffs) / len(diffs)
            confidence = max(0.1, 1.0 - diff_variance)
            
            return {'prediction': prediction, 'confidence': confidence}
        else:
            # Non-numeric: use most recent value
            return {'prediction': recent_values[-1], 'confidence': 0.6}
