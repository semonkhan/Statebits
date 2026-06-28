#!/usr/bin/env python3
"""
Advanced Features Examples for Statebits Framework
Demonstrates logging, configuration, performance monitoring, and error handling
"""

import time
from statebits import (
    Statebit,
    LearningStatebit,
    get_logger,
    set_log_level,
    configure,
    get_setting,
    get_monitor,
    monitor_performance,
    ErrorCode,
)
import logging


def example_logging():
    """Example: Using the logging system"""
    print("\n" + "="*60)
    print("Example: Logging System")
    print("="*60)
    
    # Get logger
    logger = get_logger()
    
    # Set log level
    set_log_level(logging.DEBUG)
    
    # Create statebit with logging
    sb = Statebit(initial_value=10, identity="logged_statebit")
    logger.info(f"Created statebit: {sb.identity}")
    
    # Make transitions
    sb.transition(20, "First change", confidence=0.9)
    logger.info(f"Transitioned to: {sb.value}")
    
    sb.transition(30, "Second change", confidence=0.95)
    logger.info(f"Transitioned to: {sb.value}")
    
    print(f"Current value: {sb.value}")
    print("Check console for log messages")


def example_configuration():
    """Example: Using configuration system"""
    print("\n" + "="*60)
    print("Example: Configuration System")
    print("="*60)
    
    # Configure settings
    configure(
        max_history_size=500,
        default_confidence=0.85,
        enable_logging=True
    )
    
    # Get settings
    max_history = get_setting('max_history_size')
    default_conf = get_setting('default_confidence')
    
    print(f"Max history size: {max_history}")
    print(f"Default confidence: {default_conf}")
    
    # Create statebit with configured defaults
    sb = Statebit(initial_value=0, identity="configured_sb")
    sb.transition(1, "Using default confidence")
    
    print(f"Transition confidence: {sb.history[-1].confidence}")


def example_performance_monitoring():
    """Example: Performance monitoring"""
    print("\n" + "="*60)
    print("Example: Performance Monitoring")
    print("="*60)
    
    # Get monitor
    monitor = get_monitor()
    
    # Create monitored function
    @monitor_performance("custom_operation")
    def slow_operation():
        time.sleep(0.1)
        return "completed"
    
    # Run operations
    sb = Statebit(initial_value=0, identity="perf_test")
    
    for i in range(5):
        sb.transition(i, f"Change {i}", confidence=0.9)
        slow_operation()
    
    # Print performance report
    monitor.print_report()
    
    # Get specific stats
    stats = monitor.get_stats("custom_operation")
    print(f"\nCustom operation stats:")
    print(f"  Average time: {stats['avg_time']:.4f}s")
    print(f"  Total calls: {stats['count']}")


def example_error_handling():
    """Example: Enhanced error handling"""
    print("\n" + "="*60)
    print("Example: Error Handling with Codes")
    print("="*60)
    
    sb = Statebit(initial_value=10, identity="error_test")
    
    # Freeze the statebit
    sb.freeze()
    
    try:
        # This will fail with a descriptive error
        sb.transition(20, "This will fail")
    except Exception as e:
        print(f"Caught error: {e}")
        print(f"Error type: {type(e).__name__}")
    
    # Unfreeze and continue
    sb.unfreeze()
    sb.transition(20, "Now it works", confidence=0.9)
    print(f"Successfully transitioned to: {sb.value}")


def example_learning_with_monitoring():
    """Example: Learning statebit with performance monitoring"""
    print("\n" + "="*60)
    print("Example: Learning with Monitoring")
    print("="*60)
    
    # Create learning statebit
    learning = LearningStatebit(initial_value=0.5, identity="monitored_learning")
    learning.set_learning_rate(0.15)
    
    # Simulate learning iterations
    for i in range(10):
        new_value = 0.5 + (i * 0.05)
        learning.transition(new_value, f"Training iteration {i+1}", confidence=0.7 + (i * 0.02))
        
        # Provide feedback
        success = new_value > learning.history[-2].to_value if len(learning.history) > 1 else True
        learning.adapt_reasoning({
            'success': success,
            'error_magnitude': 0.1 - (i * 0.01)
        })
    
    # Get learning summary
    summary = learning.get_learning_summary()
    print(f"Final value: {learning.value:.3f}")
    print(f"Total adaptations: {summary['total_adaptations']}")
    print(f"Average performance: {summary['average_recent_performance']:.3f}")
    print(f"Is confident: {summary['is_confident']}")
    
    # Get performance stats
    monitor = get_monitor()
    print("\nPerformance Statistics:")
    stats = monitor.get_stats()
    if stats:
        for op, data in list(stats.items())[:3]:
            if data:
                print(f"  {op}: {data['count']} calls, avg {data['avg_time']:.4f}s")


def example_batch_operations():
    """Example: Batch operations with monitoring"""
    print("\n" + "="*60)
    print("Example: Batch Operations")
    print("="*60)
    
    sb = Statebit(initial_value=0, identity="batch_test")
    
    # Prepare batch transitions
    transitions = [
        {'new_value': i, 'reason': f'Batch change {i}', 'confidence': 0.8 + (i * 0.01)}
        for i in range(1, 11)
    ]
    
    # Execute batch
    start_time = time.time()
    sb.batch_transition(transitions)
    duration = time.time() - start_time
    
    print(f"Executed {len(transitions)} transitions in {duration:.4f}s")
    print(f"Average per transition: {duration/len(transitions):.4f}s")
    print(f"Final value: {sb.value}")
    print(f"Total transitions: {len(sb.history)}")


def main():
    """Run all advanced examples"""
    print("\n" + "="*60)
    print("STATEBITS - ADVANCED FEATURES EXAMPLES")
    print("="*60)
    
    examples = [
        example_logging,
        example_configuration,
        example_performance_monitoring,
        example_error_handling,
        example_learning_with_monitoring,
        example_batch_operations,
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"\nError in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("All advanced examples completed!")
    print("="*60)


if __name__ == "__main__":
    main()
