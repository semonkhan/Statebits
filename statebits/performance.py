"""
Performance monitoring and optimization utilities
"""

import time
import functools
from typing import Callable, Dict, Any, Optional
from collections import defaultdict
from threading import Lock


class PerformanceMonitor:
    """Monitor performance metrics for Statebits operations"""
    
    def __init__(self):
        self.metrics: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'count': 0,
            'total_time': 0.0,
            'min_time': float('inf'),
            'max_time': 0.0,
            'errors': 0
        })
        self._lock = Lock()
    
    def record(self, operation: str, duration: float, error: bool = False):
        """Record an operation metric"""
        with self._lock:
            m = self.metrics[operation]
            m['count'] += 1
            m['total_time'] += duration
            m['min_time'] = min(m['min_time'], duration)
            m['max_time'] = max(m['max_time'], duration)
            if error:
                m['errors'] += 1
    
    def get_stats(self, operation: Optional[str] = None) -> Dict[str, Any]:
        """Get performance statistics"""
        with self._lock:
            if operation:
                if operation not in self.metrics:
                    return {}
                m = self.metrics[operation]
                return {
                    'operation': operation,
                    'count': m['count'],
                    'total_time': m['total_time'],
                    'avg_time': m['total_time'] / m['count'] if m['count'] > 0 else 0,
                    'min_time': m['min_time'] if m['min_time'] != float('inf') else 0,
                    'max_time': m['max_time'],
                    'errors': m['errors'],
                    'error_rate': m['errors'] / m['count'] if m['count'] > 0 else 0
                }
            else:
                return {
                    op: self.get_stats(op)
                    for op in self.metrics.keys()
                }
    
    def reset(self, operation: Optional[str] = None):
        """Reset metrics"""
        with self._lock:
            if operation:
                if operation in self.metrics:
                    del self.metrics[operation]
            else:
                self.metrics.clear()
    
    def print_report(self):
        """Print performance report"""
        stats = self.get_stats()
        if not stats:
            print("No performance data collected")
            return
        
        print("\n" + "="*80)
        print("PERFORMANCE REPORT")
        print("="*80)
        
        for operation, data in sorted(stats.items()):
            if not data:
                continue
            print(f"\n{operation}:")
            print(f"  Count: {data['count']}")
            print(f"  Total Time: {data['total_time']:.4f}s")
            print(f"  Avg Time: {data['avg_time']:.4f}s")
            print(f"  Min Time: {data['min_time']:.4f}s")
            print(f"  Max Time: {data['max_time']:.4f}s")
            print(f"  Errors: {data['errors']} ({data['error_rate']:.1%})")


# Global monitor instance
_monitor = PerformanceMonitor()


def get_monitor() -> PerformanceMonitor:
    """Get global performance monitor"""
    return _monitor


def monitor_performance(operation_name: Optional[str] = None):
    """Decorator to monitor function performance"""
    def decorator(func: Callable) -> Callable:
        op_name = operation_name or f"{func.__module__}.{func.__name__}"
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            error = False
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                error = True
                raise
            finally:
                duration = time.time() - start_time
                _monitor.record(op_name, duration, error)
        
        return wrapper
    return decorator


class SimpleCache:
    """Simple LRU cache for Statebits"""
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.cache: Dict[str, Any] = {}
        self.access_order: list = []
        self._lock = Lock()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        with self._lock:
            if key in self.cache:
                # Move to end (most recently used)
                self.access_order.remove(key)
                self.access_order.append(key)
                return self.cache[key]
            return None
    
    def set(self, key: str, value: Any):
        """Set value in cache"""
        with self._lock:
            if key in self.cache:
                self.access_order.remove(key)
            elif len(self.cache) >= self.max_size:
                # Remove least recently used
                lru_key = self.access_order.pop(0)
                del self.cache[lru_key]
            
            self.cache[key] = value
            self.access_order.append(key)
    
    def clear(self):
        """Clear cache"""
        with self._lock:
            self.cache.clear()
            self.access_order.clear()
    
    def size(self) -> int:
        """Get cache size"""
        return len(self.cache)
    
    def stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'utilization': len(self.cache) / self.max_size if self.max_size > 0 else 0
        }
