
# src/statebits/utils.py
"""
Utility classes and functions for the Statebits library.
"""

import json
import pickle
import csv
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta
import hashlib
import statistics

from .core import Statebit, StatebitsCollection, StateTransition
from .exceptions import SerializationError


class StatebitsSerializer:
    """Serialization utilities for Statebits"""
    
    @staticmethod
    def to_json(obj: Union[Statebit, StatebitsCollection]) -> str:
        """Serialize Statebit or Collection to JSON"""
        try:
            if isinstance(obj, Statebit):
                return json.dumps(obj.snapshot(), indent=2, default=str)
            elif isinstance(obj, StatebitsCollection):
                return obj.explain_collection(format='json')
            else:
                raise ValueError("Object must be Statebit or StatebitsCollection")
        except Exception as e:
            raise SerializationError(f"Failed to serialize to JSON: {e}")
    
    @staticmethod
    def from_json(json_str: str) -> Statebit:
        """Deserialize Statebit from JSON"""
        try:
            data = json.loads(json_str)
            statebit = Statebit(identity=data['identity'])
            statebit.restore_snapshot(data)
            return statebit
        except Exception as e:
            raise SerializationError(f"Failed to deserialize from JSON: {e}")
    
    @staticmethod
    def to_pickle(obj: Union[Statebit, StatebitsCollection], filepath: str) -> None:
        """Serialize object to pickle file"""
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(obj, f)
        except Exception as e:
            raise SerializationError(f"Failed to serialize to pickle: {e}")
    
    @staticmethod
    def from_pickle(filepath: str) -> Union[Statebit, StatebitsCollection]:
        """Deserialize object from pickle file"""
        try:
            with open(filepath, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            raise SerializationError(f"Failed to deserialize from pickle: {e}")
    
    @staticmethod
    def to_csv(obj: Union[Statebit, StatebitsCollection], filepath: str) -> None:
        """Export transition history to CSV"""
        try:
            with open(filepath, 'w', newline='') as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow([
                    'statebit_identity', 'transition_id', 'from_value', 'to_value',
                    'reason', 'confidence', 'timestamp', 'source', 'tags', 'metadata'
                ])
                
                # Write data
                if isinstance(obj, Statebit):
                    statebits = [obj]
                else:
                    statebits = list(obj)
                
                for sb in statebits:
                    for transition in sb.history:
                        writer.writerow([
                            sb.identity,
                            transition.transition_id,
                            transition.from_value,
                            transition.to_value,
                            transition.reason,
                            transition.confidence,
                            transition.timestamp,
                            transition.source,
                            ','.join(transition.tags),
                            json.dumps(transition.metadata)
                        ])
        except Exception as e:
            raise SerializationError(f"Failed to export to CSV: {e}")


class StatebitsAnalyzer:
    """Analysis utilities for Statebits"""
    
    @staticmethod
    def analyze_transitions(statebit: Statebit) -> Dict[str, Any]:
        """Analyze transition patterns in a Statebit"""
        if not statebit.history:
            return {'error': 'No transitions to analyze'}
        
        confidences = [t.confidence for t in statebit.history]
        timestamps = [t.timestamp for t in statebit.history]
        
        # Calculate time intervals
        intervals = []
        for i in range(1, len(timestamps)):
            intervals.append(timestamps[i] - timestamps[i-1])
        
        # Count tags
        tag_counts = {}
        for t in statebit.history:
            for tag in t.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        return {
            'total_transitions': len(statebit.history),
            'average_confidence': sum(confidences) / len(confidences),
            'min_confidence': min(confidences),
            'max_confidence': max(confidences),
            'average_interval': sum(intervals) / len(intervals) if intervals else 0,
            'tag_distribution': tag_counts,
            'integrity_score': 1.0 if statebit.verify_integrity() else 0.0,
            'creation_to_now': datetime.now().timestamp() - statebit.created_at
        }
    
    @staticmethod
    def analyze_collection(collection: StatebitsCollection) -> Dict[str, Any]:
        """Analyze patterns across a collection of Statebits"""
        if not collection:
            return {'error': 'Empty collection'}
        
        all_transitions = []
        identity_stats = {}
        
        for sb in collection:
            analysis = StatebitsAnalyzer.analyze_transitions(sb)
            if 'error' not in analysis:
                identity_stats[sb.identity] = analysis
                all_transitions.extend(sb.history)
        
        if not all_transitions:
            return {'error': 'No valid transitions found'}
        
        # Global statistics
        all_confidences = [t.confidence for t in all_transitions]
        all_timestamps = [t.timestamp for t in all_transitions]
        
        return {
            'collection_size': len(collection),
            'total_transitions': len(all_transitions),
            'global_confidence_avg': statistics.mean(all_confidences),
            'global_confidence_stdev': statistics.stdev(all_confidences) if len(all_confidences) > 1 else 0,
            'time_span': max(all_timestamps) - min(all_timestamps),
            'individual_stats': identity_stats,
            'most_active_statebit': max(identity_stats.keys(), key=lambda x: identity_stats[x]['total_transitions'])
        }
    
    @staticmethod
    def find_patterns(statebit: Statebit, pattern_type: str = 'cycles') -> List[Dict[str, Any]]:
        """Find patterns in transition history"""
        if pattern_type == 'cycles':
            return StatebitsAnalyzer._find_cycles(statebit)
        elif pattern_type == 'frequent_transitions':
            return StatebitsAnalyzer._find_frequent_transitions(statebit)
        elif pattern_type == 'confidence_trends':
            return StatebitsAnalyzer._analyze_confidence_trends(statebit)
        else:
            return []
    
    @staticmethod
    def _find_cycles(statebit: Statebit) -> List[Dict[str, Any]]:
        """Find cyclical patterns in state transitions"""
        cycles = []
        values = [t.to_value for t in statebit.history]
        
        for cycle_length in range(2, min(len(values) // 2, 10)):
            for start in range(len(values) - cycle_length * 2):
                pattern = values[start:start + cycle_length]
                next_segment = values[start + cycle_length:start + cycle_length * 2]
                
                if pattern == next_segment:
                    cycles.append({
                        'pattern': pattern,
                        'length': cycle_length,
                        'start_index': start,
                        'occurrences': 2
                    })
        
        return cycles
    
    @staticmethod
    def _find_frequent_transitions(statebit: Statebit) -> List[Dict[str, Any]]:
        """Find most frequent state transitions"""
        transition_counts = {}
        
        for t in statebit.history:
            key = f"{t.from_value} -> {t.to_value}"
            if key not in transition_counts:
                transition_counts[key] = {
                    'count': 0,
                    'avg_confidence': 0,
                    'reasons': []
                }
            
            transition_counts[key]['count'] += 1
            transition_counts[key]['avg_confidence'] += t.confidence
            transition_counts[key]['reasons'].append(t.reason)
        
        # Calculate averages
        for key in transition_counts:
            transition_counts[key]['avg_confidence'] /= transition_counts[key]['count']
        
        # Sort by frequency
        sorted_transitions = sorted(transition_counts.items(), 
                                  key=lambda x: x[1]['count'], 
                                  reverse=True)
        
        return [{'transition': k, **v} for k, v in sorted_transitions[:10]]
    
    @staticmethod
    def _analyze_confidence_trends(statebit: Statebit) -> List[Dict[str, Any]]:
        """Analyze confidence trends over time"""
        if len(statebit.history) < 3:
            return []
        
        confidences = [t.confidence for t in statebit.history]
        trends = []
        
        # Simple trend analysis
        for i in range(len(confidences) - 2):
            window = confidences[i:i+3]
            if all(window[j] <= window[j+1] for j in range(len(window)-1)):
                trends.append({
                    'type': 'increasing',
                    'start_index': i,
                    'values': window
                })
            elif all(window[j] >= window[j+1] for j in range(len(window)-1)):
                trends.append({
                    'type': 'decreasing',
                    'start_index': i,
                    'values': window
                })
        
        return trends


class StatebitsValidator:
    """Validation utilities for Statebits"""
    
    @staticmethod
    def validate_transition(transition: StateTransition) -> bool:
        """Validate a single transition"""
        try:
            # Check required fields
            if not hasattr(transition, 'from_value') or not hasattr(transition, 'to_value'):
                return False
            
            # Check confidence range
            if not 0 <= transition.confidence <= 1:
                return False
            
            # Check timestamp
            if transition.timestamp < 0:
                return False
            
            # Check transition_id format
            if not isinstance(transition.transition_id, str) or len(transition.transition_id) == 0:
                return False
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def validate_statebit(statebit: Statebit) -> Dict[str, Any]:
        """Validate a Statebit and return validation report"""
        issues = []
        
        # Check identity
        if not statebit.identity or not isinstance(statebit.identity, str):
            issues.append("Invalid or missing identity")
        
        # Check creation timestamp
        if statebit.created_at <= 0:
            issues.append("Invalid creation timestamp")
        
        # Validate each transition
        invalid_transitions = []
        for i, transition in enumerate(statebit.history):
            if not StatebitsValidator.validate_transition(transition):
                invalid_transitions.append(i)
        
        if invalid_transitions:
            issues.append(f"Invalid transitions at indices: {invalid_transitions}")
        
        # Check integrity
        if not statebit.verify_integrity():
            issues.append("Integrity verification failed")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'total_transitions': len(statebit.history),
            'invalid_transitions': len(invalid_transitions)
        }


class StatebitsComparator:
    """Comparison utilities for Statebits"""
    
    @staticmethod
    def compare_statebits(sb1: Statebit, sb2: Statebit) -> Dict[str, Any]:
        """Compare two Statebits"""
        return {
            'same_identity': sb1.identity == sb2.identity,
            'same_current_value': sb1.value == sb2.value,
            'history_length_diff': len(sb1.history) - len(sb2.history),
            'creation_time_diff': sb1.created_at - sb2.created_at,
            'common_tags': StatebitsComparator._find_common_tags(sb1, sb2),
            'similarity_score': StatebitsComparator._calculate_similarity(sb1, sb2)
        }
    
    @staticmethod
    def _find_common_tags(sb1: Statebit, sb2: Statebit) -> List[str]:
        """Find common tags between two Statebits"""
        tags1 = set()
        tags2 = set()
        
        for t in sb1.history:
            tags1.update(t.tags)
        
        for t in sb2.history:
            tags2.update(t.tags)
        
        return list(tags1.intersection(tags2))
    
    @staticmethod
    def _calculate_similarity(sb1: Statebit, sb2: Statebit) -> float:
        """Calculate similarity score between two Statebits (0-1)"""
        if not sb1.history or not sb2.history:
            return 0.0
        
        # Compare transition patterns
        transitions1 = [(t.from_value, t.to_value) for t in sb1.history]
        transitions2 = [(t.from_value, t.to_value) for t in sb2.history]
        
        # Use Jaccard similarity
        set1 = set(transitions1)
        set2 = set(transitions2)
        
        if not set1 and not set2:
            return 1.0
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0