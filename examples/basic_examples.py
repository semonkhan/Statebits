#!/usr/bin/env python3
"""
Statebits Framework - Examples and Usage Demonstrations

This file contains comprehensive examples showing how to use the Statebits framework
for transparent and explainable state management.
"""

from statebits import (
    Statebit,
    StateTransition,
    ConfidenceLevel,
    StatebitsCollection,
    LearningStatebit,
    TemporalStatebit,
    PersistentStatebit,
    StatebitsSerializer,
    StatebitsAnalyzer,
    StatebitsNetwork,
    StatebitsScheduler,
    StatebitsML,
    create_statebit,
    create_collection,
)


def example_1_basic_usage():
    """Example 1: Basic Statebit usage"""
    print("\n" + "="*60)
    print("Example 1: Basic Statebit Usage")
    print("="*60)
    
    # Create a Statebit
    mood = Statebit(initial_value="neutral", identity="user_mood")
    
    # Make state transitions with explanations
    mood.transition("happy", "User received good news", confidence=0.9)
    mood.transition("excited", "User won a prize", confidence=0.95)
    mood.transition("calm", "User took a break", confidence=0.7)
    
    # Get current state
    print(f"Current mood: {mood.value}")
    print(f"Total transitions: {len(mood.history)}")
    
    # Explain the state history
    print("\n" + mood.explain(format='text'))


def example_2_confidence_levels():
    """Example 2: Using confidence levels"""
    print("\n" + "="*60)
    print("Example 2: Confidence Levels")
    print("="*60)
    
    temperature = Statebit(initial_value=20.0, identity="room_temp")
    
    # Use predefined confidence levels
    temperature.transition(22.0, "Heater turned on", confidence=ConfidenceLevel.HIGH)
    temperature.transition(23.5, "Temperature rising", confidence=ConfidenceLevel.MEDIUM)
    temperature.transition(25.0, "Target reached", confidence=ConfidenceLevel.VERY_HIGH)
    
    # Query transitions by confidence
    high_confidence = temperature.get_transitions_by_confidence(0.8)
    print(f"High confidence transitions: {len(high_confidence)}")
    
    # Get statistics
    stats = temperature.get_statistics()
    print(f"\nStatistics:")
    print(f"  Average confidence: {stats['average_confidence']:.2f}")
    print(f"  Total transitions: {stats['total_transitions']}")


def example_3_collections():
    """Example 3: Working with collections"""
    print("\n" + "="*60)
    print("Example 3: Statebit Collections")
    print("="*60)
    
    # Create a collection
    sensors = StatebitsCollection(name="IoT_Sensors")
    
    # Add multiple statebits
    temp_sensor = Statebit(initial_value=20.0, identity="temp_sensor_1")
    humidity_sensor = Statebit(initial_value=45.0, identity="humidity_sensor_1")
    pressure_sensor = Statebit(initial_value=1013.0, identity="pressure_sensor_1")
    
    sensors.add(temp_sensor)
    sensors.add(humidity_sensor)
    sensors.add(pressure_sensor)
    
    # Update all sensors
    temp_sensor.transition(22.0, "Temperature increased")
    humidity_sensor.transition(50.0, "Humidity increased")
    pressure_sensor.transition(1015.0, "Pressure increased")
    
    # Get collection statistics
    stats = sensors.get_collection_statistics()
    print(f"Collection: {sensors.name}")
    print(f"Total Statebits: {stats['total_statebits']}")
    print(f"Total Transitions: {stats['total_transitions']}")
    print(f"Average Confidence: {stats.get('average_confidence', 0):.2f}")


def example_4_forking_and_merging():
    """Example 4: Forking and merging statebits"""
    print("\n" + "="*60)
    print("Example 4: Forking and Merging")
    print("="*60)
    
    # Create original statebit
    original = Statebit(initial_value=100, identity="account_balance")
    original.transition(150, "Deposit received", confidence=0.9)
    
    # Fork for simulation
    simulation = original.fork(reason="Testing withdrawal scenario")
    simulation.transition(100, "Simulated withdrawal", confidence=0.8)
    simulation.transition(80, "Simulated fee", confidence=0.7)
    
    print(f"Original balance: {original.value}")
    print(f"Simulated balance: {simulation.value}")
    
    # Merge back if simulation is successful
    # original.merge(simulation, strategy='latest')
    print(f"\nSimulation completed without merging")


def example_5_learning_statebit():
    """Example 5: Learning Statebit with adaptation"""
    print("\n" + "="*60)
    print("Example 5: Learning Statebit")
    print("="*60)
    
    # Create a learning statebit
    model_accuracy = LearningStatebit(initial_value=0.75, identity="ml_model_accuracy")
    
    # Simulate training iterations with feedback
    model_accuracy.transition(0.78, "Training iteration 1", confidence=0.7)
    model_accuracy.adapt_reasoning({'success': True, 'error_magnitude': 0.1})
    
    model_accuracy.transition(0.82, "Training iteration 2", confidence=0.75)
    model_accuracy.adapt_reasoning({'success': True, 'error_magnitude': 0.05})
    
    model_accuracy.transition(0.85, "Training iteration 3", confidence=0.8)
    model_accuracy.adapt_reasoning({'success': True, 'error_magnitude': 0.03})
    
    # Get learning summary
    summary = model_accuracy.get_learning_summary()
    print(f"Current accuracy: {model_accuracy.value}")
    print(f"Total adaptations: {summary['total_adaptations']}")
    print(f"Average recent performance: {summary['average_recent_performance']:.2f}")
    print(f"Is confident: {summary['is_confident']}")


def example_6_serialization():
    """Example 6: Serialization and deserialization"""
    print("\n" + "="*60)
    print("Example 6: Serialization")
    print("="*60)
    
    # Create and populate a statebit
    counter = Statebit(initial_value=0, identity="page_views")
    counter.transition(10, "First batch of views", confidence=0.9)
    counter.transition(25, "More views", confidence=0.85)
    counter.transition(50, "Viral content", confidence=0.95, tags=['milestone'])
    
    # Serialize to JSON
    json_data = StatebitsSerializer.to_json(counter)
    print("Serialized to JSON:")
    print(json_data[:200] + "...")
    
    # Deserialize from JSON
    restored = StatebitsSerializer.from_json(json_data)
    print(f"\nRestored statebit: {restored.identity}")
    print(f"Restored value: {restored.value}")
    print(f"Restored transitions: {len(restored.history)}")


def example_7_analysis():
    """Example 7: Analyzing statebits"""
    print("\n" + "="*60)
    print("Example 7: Analysis")
    print("="*60)
    
    # Create a statebit with varied transitions
    system_load = Statebit(initial_value=0.2, identity="cpu_load")
    
    system_load.transition(0.4, "Load increased", confidence=0.8)
    system_load.transition(0.7, "High load", confidence=0.85, tags=['warning'])
    system_load.transition(0.9, "Critical load", confidence=0.9, tags=['critical'])
    system_load.transition(0.6, "Load decreased", confidence=0.8)
    system_load.transition(0.3, "Normal load", confidence=0.85)
    
    # Analyze transitions
    analysis = StatebitsAnalyzer.analyze_transitions(system_load)
    print(f"Analysis Results:")
    print(f"  Total transitions: {analysis['total_transitions']}")
    print(f"  Average confidence: {analysis['average_confidence']:.2f}")
    print(f"  Min confidence: {analysis['min_confidence']:.2f}")
    print(f"  Max confidence: {analysis['max_confidence']:.2f}")
    print(f"  Tag distribution: {analysis['tag_distribution']}")


def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("STATEBITS FRAMEWORK - COMPREHENSIVE EXAMPLES")
    print("="*60)
    
    examples = [
        example_1_basic_usage,
        example_2_confidence_levels,
        example_3_collections,
        example_4_forking_and_merging,
        example_5_learning_statebit,
        example_6_serialization,
        example_7_analysis,
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"\nError in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60)


if __name__ == "__main__":
    main()
