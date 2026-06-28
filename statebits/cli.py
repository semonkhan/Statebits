#!/usr/bin/env python3
"""
Command-line interface for Statebits
"""

import sys
import argparse
import json
from typing import Optional
from pathlib import Path


def main(args: Optional[list] = None) -> int:
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        prog='statebits',
        description='Statebits - A causal computing framework for transparent state management'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 0.1.1'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Info command
    info_parser = subparsers.add_parser('info', help='Show framework information')
    
    # Example command
    example_parser = subparsers.add_parser('examples', help='Run example demonstrations')
    example_parser.add_argument('--list', action='store_true', help='List available examples')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate a statebit file')
    validate_parser.add_argument('file', help='Path to statebit JSON file')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze a statebit file')
    analyze_parser.add_argument('file', help='Path to statebit JSON file')
    analyze_parser.add_argument('--format', choices=['text', 'json'], default='text', help='Output format')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export statebit data')
    export_parser.add_argument('file', help='Path to statebit JSON file')
    export_parser.add_argument('--format', choices=['csv', 'json', 'markdown'], default='csv', help='Export format')
    export_parser.add_argument('--output', help='Output file path')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Manage configuration')
    config_parser.add_argument('--show', action='store_true', help='Show current configuration')
    config_parser.add_argument('--reset', action='store_true', help='Reset to default configuration')
    config_parser.add_argument('--set', nargs=2, metavar=('KEY', 'VALUE'), help='Set configuration value')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize a new Statebits project')
    init_parser.add_argument('--path', default='.', help='Project directory')
    
    # Parse arguments
    parsed_args = parser.parse_args(args)
    
    if parsed_args.command == 'info':
        print_info()
        return 0
    elif parsed_args.command == 'examples':
        if parsed_args.list:
            list_examples()
        else:
            run_examples()
        return 0
    elif parsed_args.command == 'validate':
        return validate_file(parsed_args.file)
    elif parsed_args.command == 'analyze':
        return analyze_file(parsed_args.file, parsed_args.format)
    elif parsed_args.command == 'export':
        return export_file(parsed_args.file, parsed_args.format, parsed_args.output)
    elif parsed_args.command == 'config':
        return manage_config(parsed_args)
    elif parsed_args.command == 'init':
        return init_project(parsed_args.path)
    else:
        parser.print_help()
        return 0


def print_info():
    """Print framework information"""
    from . import __version__, __author__
    
    print(f"""
Statebits Framework v{__version__}
Author: {__author__}

A causal computing framework for transparent and explainable state management.

Features:
  - Transparent state tracking with full causal history
  - Explainable state transitions with confidence levels
  - Learning capabilities with adaptive reasoning
  - Temporal state management
  - Persistent state with auto-save
  - Network of interconnected statebits
  - ML-based predictions
  - Comprehensive analysis tools

For more information, visit: https://statebits.xyz
    """)


def list_examples():
    """List available examples"""
    print("""
Available Examples:
  1. Basic Usage - Simple state transitions
  2. Confidence Levels - Using predefined confidence levels
  3. Collections - Managing multiple statebits
  4. Forking & Merging - Creating and merging state branches
  5. Learning Statebit - Adaptive state management
  6. Serialization - Saving and loading statebits
  7. Analysis - Analyzing state patterns

Run 'python -m examples.basic_examples' to see all examples in action.
    """)


def run_examples():
    """Run example demonstrations"""
    print("Running examples...")
    try:
        from examples import basic_examples
        basic_examples.main()
    except ImportError:
        print("Examples not found. Please ensure the package is properly installed.")
        return 1


def validate_file(filepath: str) -> int:
    """Validate a statebit file"""
    try:
        from .utils import StatebitsSerializer, StatebitsValidator
        
        with open(filepath, 'r') as f:
            json_data = f.read()
        
        statebit = StatebitsSerializer.from_json(json_data)
        validation = StatebitsValidator.validate_statebit(statebit)
        
        if validation['valid']:
            print(f"✓ File is valid: {filepath}")
            print(f"  Identity: {statebit.identity}")
            print(f"  Transitions: {validation['total_transitions']}")
            print(f"  Integrity: {'✓' if statebit.verify_integrity() else '✗'}")
            return 0
        else:
            print(f"✗ File validation failed: {filepath}")
            for issue in validation['issues']:
                print(f"  - {issue}")
            return 1
    except Exception as e:
        print(f"Error validating file: {e}")
        return 1


def analyze_file(filepath: str, format: str) -> int:
    """Analyze a statebit file"""
    try:
        from .utils import StatebitsSerializer, StatebitsAnalyzer
        
        with open(filepath, 'r') as f:
            json_data = f.read()
        
        statebit = StatebitsSerializer.from_json(json_data)
        analysis = StatebitsAnalyzer.analyze_transitions(statebit)
        
        if format == 'json':
            print(json.dumps(analysis, indent=2, default=str))
        else:
            print(f"\nAnalysis for: {statebit.identity}")
            print("=" * 60)
            for key, value in analysis.items():
                print(f"{key}: {value}")
        
        return 0
    except Exception as e:
        print(f"Error analyzing file: {e}")
        return 1


def export_file(filepath: str, format: str, output: Optional[str]) -> int:
    """Export statebit data"""
    try:
        from .utils import StatebitsSerializer
        
        with open(filepath, 'r') as f:
            json_data = f.read()
        
        statebit = StatebitsSerializer.from_json(json_data)
        
        if output is None:
            output = f"{statebit.identity}_export.{format}"
        
        if format == 'csv':
            StatebitsSerializer.to_csv(statebit, output)
        elif format == 'json':
            with open(output, 'w') as f:
                f.write(StatebitsSerializer.to_json(statebit))
        elif format == 'markdown':
            with open(output, 'w') as f:
                f.write(statebit.explain(format='markdown'))
        
        print(f"✓ Exported to: {output}")
        return 0
    except Exception as e:
        print(f"Error exporting file: {e}")
        return 1


def manage_config(args) -> int:
    """Manage configuration"""
    try:
        from .config import get_config
        
        config = get_config()
        
        if args.show:
            print("\nCurrent Configuration:")
            print("=" * 60)
            for key, value in config.to_dict().items():
                print(f"{key}: {value}")
            return 0
        
        if args.reset:
            config.reset()
            print("✓ Configuration reset to defaults")
            return 0
        
        if args.set:
            key, value = args.set
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                pass
            config.set(key, value)
            print(f"✓ Set {key} = {value}")
            return 0
        
        print("Use --show, --reset, or --set to manage configuration")
        return 0
    except Exception as e:
        print(f"Error managing config: {e}")
        return 1


def init_project(path: str) -> int:
    """Initialize a new Statebits project"""
    try:
        project_path = Path(path)
        project_path.mkdir(exist_ok=True)
        
        # Create config file
        config_file = project_path / 'statebits.json'
        if not config_file.exists():
            with open(config_file, 'w') as f:
                json.dump({
                    'max_history_size': 1000,
                    'default_confidence': 0.8,
                    'enable_logging': True
                }, f, indent=2)
        
        # Create examples directory
        examples_dir = project_path / 'examples'
        examples_dir.mkdir(exist_ok=True)
        
        # Create data directory
        data_dir = project_path / 'data'
        data_dir.mkdir(exist_ok=True)
        
        print(f"✓ Initialized Statebits project at: {project_path}")
        print(f"  - Configuration: {config_file}")
        print(f"  - Examples: {examples_dir}")
        print(f"  - Data: {data_dir}")
        return 0
    except Exception as e:
        print(f"Error initializing project: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
