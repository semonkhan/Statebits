# src/statebits/plugins.py
"""
Plugin system for extending Statebits functionality
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import importlib
import inspect
from datetime import datetime

from .core import Statebit, StateTransition


class StatebitsPlugin(ABC):
    """Base class for Statebits plugins"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """Plugin version"""
        pass
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> None:
        """Initialize plugin with configuration"""
        pass
    
    @abstractmethod
    def process_transition(self, statebit: Statebit, 
                          transition: StateTransition) -> Optional[StateTransition]:
        """Process a transition (can modify or block it)"""
        pass
    
    def cleanup(self) -> None:
        """Cleanup plugin resources"""
        pass


class StatebitsPluginManager:
    """Plugin manager for Statebits"""
    
    def __init__(self):
        self.plugins: Dict[str, StatebitsPlugin] = {}
        self.enabled_plugins: List[str] = []
    
    def register_plugin(self, plugin: StatebitsPlugin, 
                       config: Dict[str, Any] = None) -> None:
        """Register a plugin"""
        if config is None:
            config = {}
        
        plugin.initialize(config)
        self.plugins[plugin.name] = plugin
        self.enabled_plugins.append(plugin.name)
    
    def load_plugin_from_module(self, module_name: str, 
                               config: Dict[str, Any] = None) -> None:
        """Load plugin from module"""
        try:
            module = importlib.import_module(module_name)
            
            # Find plugin class
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, StatebitsPlugin) and 
                    obj != StatebitsPlugin):
                    
                    plugin = obj()
                    self.register_plugin(plugin, config)
                    break
            else:
                raise ValueError(f"No plugin class found in {module_name}")
                
        except ImportError as e:
            raise ImportError(f"Failed to load plugin module {module_name}: {e}")
    
    def process_transition(self, statebit: Statebit, 
                          transition: StateTransition) -> Optional[StateTransition]:
        """Process transition through all enabled plugins"""
        current_transition = transition
        
        for plugin_name in self.enabled_plugins:
            if plugin_name in self.plugins:
                plugin = self.plugins[plugin_name]
                current_transition = plugin.process_transition(statebit, current_transition)
                
                if current_transition is None:
                    # Plugin blocked the transition
                    return None
        
        return current_transition
    
    def disable_plugin(self, plugin_name: str) -> None:
        """Disable a plugin"""
        if plugin_name in self.enabled_plugins:
            self.enabled_plugins.remove(plugin_name)
    
    def enable_plugin(self, plugin_name: str) -> None:
        """Enable a plugin"""
        if plugin_name in self.plugins and plugin_name not in self.enabled_plugins:
            self.enabled_plugins.append(plugin_name)
    
    def get_plugin_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all registered plugins"""
        return {
            name: {
                'version': plugin.version,
                'enabled': name in self.enabled_plugins
            }
            for name, plugin in self.plugins.items()
        }


# Example plugins
class LoggingPlugin(StatebitsPlugin):
    """Plugin that logs all transitions"""
    
    @property
    def name(self) -> str:
        return "logging"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    def initialize(self, config: Dict[str, Any]) -> None:
        self.log_file = config.get('log_file', 'statebits.log')
        self.verbose = config.get('verbose', False)
    
    def process_transition(self, statebit: Statebit, 
                          transition: StateTransition) -> Optional[StateTransition]:
        """Log the transition"""
        log_entry = (f"[{datetime.fromtimestamp(transition.timestamp)}] "
                    f"{statebit.identity}: {transition.from_value} -> {transition.to_value} "
                    f"(reason: {transition.reason})")
        
        if self.verbose:
            print(log_entry)
        
        with open(self.log_file, 'a') as f:
            f.write(log_entry + '\n')
        
        return transition


class ValidationPlugin(StatebitsPlugin):
    """Plugin that validates transitions"""
    
    @property
    def name(self) -> str:
        return "validation"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    def initialize(self, config: Dict[str, Any]) -> None:
        self.validators = config.get('validators', {})
        self.strict_mode = config.get('strict_mode', False)
    
    def process_transition(self, statebit: Statebit, 
                          transition: StateTransition) -> Optional[StateTransition]:
        """Validate the transition"""
        # Check confidence threshold
        min_confidence = self.validators.get('min_confidence', 0.0)
        if transition.confidence < min_confidence:
            if self.strict_mode:
                return None  # Block transition
            else:
                # Adjust confidence
                transition.confidence = min_confidence
        
        # Check value types
        expected_type = self.validators.get('value_type')
        if expected_type and not isinstance(transition.to_value, expected_type):
            if self.strict_mode:
                return None  # Block transition
            else:
                # Try to convert
                try:
                    transition.to_value = expected_type(transition.to_value)
                except (ValueError, TypeError):
                    return None
        
        return transition 