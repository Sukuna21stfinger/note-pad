"""
Plugin architecture module for extending app functionality
Allows loading and managing plugins dynamically
"""

import os
import sys
import importlib.util
import json
from typing import Dict, List, Optional, Callable, Any
from pathlib import Path


class PluginInterface:
    """Base interface for all plugins"""
    
    def __init__(self):
        self.name = "Unknown Plugin"
        self.version = "1.0.0"
        self.description = "A plugin"
        self.enabled = True
    
    def on_load(self):
        """Called when plugin is loaded"""
        pass
    
    def on_unload(self):
        """Called when plugin is unloaded"""
        pass
    
    def get_commands(self) -> Dict[str, Callable]:
        """Return dictionary of command name to callable"""
        return {}
    
    def get_metadata(self) -> Dict:
        """Return plugin metadata"""
        return {
            'name': self.name,
            'version': self.version,
            'description': self.description,
            'enabled': self.enabled
        }


class PluginManager:
    """Manages plugin loading and execution"""
    
    def __init__(self, plugins_path: str = "plugins"):
        """
        Initialize plugin manager
        
        Args:
            plugins_path: Path to plugins directory
        """
        self.plugins_path = plugins_path
        self.plugins: Dict[str, PluginInterface] = {}
        self.plugin_commands: Dict[str, Callable] = {}
        self.plugin_metadata_file = os.path.join(plugins_path, "registry.json")
        
        os.makedirs(plugins_path, exist_ok=True)
        self.load_plugin_registry()
    
    def load_plugin_registry(self):
        """Load plugin registry from file"""
        if os.path.exists(self.plugin_metadata_file):
            try:
                with open(self.plugin_metadata_file, 'r', encoding='utf-8') as f:
                    self.plugin_metadata = json.load(f)
            except Exception:
                self.plugin_metadata = {'plugins': []}
        else:
            self.plugin_metadata = {'plugins': []}
    
    def save_plugin_registry(self):
        """Save plugin registry to file"""
        try:
            with open(self.plugin_metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.plugin_metadata, f, indent=2)
        except Exception as e:
            print(f"Error saving plugin registry: {e}")
    
    def discover_plugins(self) -> List[str]:
        """
        Discover available plugins
        
        Returns:
            List of plugin names
        """
        if not os.path.exists(self.plugins_path):
            return []
        
        plugin_names = []
        for item in os.listdir(self.plugins_path):
            item_path = os.path.join(self.plugins_path, item)
            if os.path.isdir(item_path):
                # Check for plugin.py file
                plugin_file = os.path.join(item_path, "plugin.py")
                if os.path.exists(plugin_file):
                    plugin_names.append(item)
        
        return plugin_names
    
    def load_plugin(self, plugin_name: str) -> bool:
        """
        Load a plugin
        
        Args:
            plugin_name: Name of the plugin to load
            
        Returns:
            True if successful
        """
        if plugin_name in self.plugins:
            print(f"Plugin {plugin_name} already loaded")
            return True
        
        plugin_dir = os.path.join(self.plugins_path, plugin_name)
        plugin_file = os.path.join(plugin_dir, "plugin.py")
        
        if not os.path.exists(plugin_file):
            print(f"Plugin file not found: {plugin_file}")
            return False
        
        try:
            # Load module
            spec = importlib.util.spec_from_file_location(f"plugin_{plugin_name}", plugin_file)
            if spec is None or spec.loader is None:
                return False
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[f"plugin_{plugin_name}"] = module
            spec.loader.exec_module(module)
            
            # Create plugin instance
            if hasattr(module, 'Plugin'):
                plugin_instance = module.Plugin()
                self.plugins[plugin_name] = plugin_instance
                
                # Call on_load
                plugin_instance.on_load()
                
                # Register commands
                commands = plugin_instance.get_commands()
                for cmd_name, cmd_func in commands.items():
                    self.plugin_commands[f"{plugin_name}:{cmd_name}"] = cmd_func
                
                # Update registry
                self.plugin_metadata['plugins'].append({
                    'name': plugin_name,
                    'metadata': plugin_instance.get_metadata(),
                    'loaded': True
                })
                self.save_plugin_registry()
                
                print(f"Plugin '{plugin_name}' loaded successfully")
                return True
            else:
                print(f"Plugin module missing 'Plugin' class: {plugin_name}")
                return False
        
        except Exception as e:
            print(f"Error loading plugin '{plugin_name}': {e}")
            return False
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """
        Unload a plugin
        
        Args:
            plugin_name: Name of the plugin to unload
            
        Returns:
            True if successful
        """
        if plugin_name not in self.plugins:
            return False
        
        try:
            plugin = self.plugins[plugin_name]
            plugin.on_unload()
            
            # Remove commands
            commands_to_remove = [
                cmd for cmd in self.plugin_commands.keys()
                if cmd.startswith(f"{plugin_name}:")
            ]
            for cmd in commands_to_remove:
                del self.plugin_commands[cmd]
            
            # Remove plugin
            del self.plugins[plugin_name]
            
            # Update registry
            self.plugin_metadata['plugins'] = [
                p for p in self.plugin_metadata['plugins']
                if p['name'] != plugin_name
            ]
            self.save_plugin_registry()
            
            print(f"Plugin '{plugin_name}' unloaded successfully")
            return True
        
        except Exception as e:
            print(f"Error unloading plugin '{plugin_name}': {e}")
            return False
    
    def execute_command(self, command: str, *args, **kwargs) -> Any:
        """
        Execute a plugin command
        
        Args:
            command: Full command name (plugin_name:command_name)
            args: Positional arguments
            kwargs: Keyword arguments
            
        Returns:
            Command result
        """
        if command not in self.plugin_commands:
            print(f"Command not found: {command}")
            return None
        
        try:
            return self.plugin_commands[command](*args, **kwargs)
        except Exception as e:
            print(f"Error executing command '{command}': {e}")
            return None
    
    def get_plugin_info(self, plugin_name: str) -> Optional[Dict]:
        """
        Get information about a plugin
        
        Args:
            plugin_name: Name of the plugin
            
        Returns:
            Plugin information
        """
        if plugin_name not in self.plugins:
            return None
        
        plugin = self.plugins[plugin_name]
        return {
            'name': plugin_name,
            'metadata': plugin.get_metadata(),
            'commands': list(cmd for cmd in self.plugin_commands.keys()
                           if cmd.startswith(f"{plugin_name}:"))
        }
    
    def list_plugins(self) -> List[Dict]:
        """
        List all loaded plugins
        
        Returns:
            List of plugin info dictionaries
        """
        return [self.get_plugin_info(name) for name in self.plugins.keys()]
    
    def list_commands(self) -> Dict[str, str]:
        """
        List all available commands
        
        Returns:
            Dictionary of command names to their descriptions
        """
        return {
            cmd: f"Command from {cmd.split(':')[0]} plugin"
            for cmd in self.plugin_commands.keys()
        }


def create_plugin_template(plugin_name: str, plugins_path: str = "plugins"):
    """
    Create a template plugin directory
    
    Args:
        plugin_name: Name of the new plugin
        plugins_path: Path to plugins directory
    """
    plugin_dir = os.path.join(plugins_path, plugin_name)
    os.makedirs(plugin_dir, exist_ok=True)
    
    template_code = '''"""
Example plugin for Advanced Notepad
"""

from core.managers import PluginInterface


class Plugin(PluginInterface):
    """Example plugin"""
    
    def __init__(self):
        super().__init__()
        self.name = "''' + plugin_name + '''"
        self.version = "1.0.0"
        self.description = "An example plugin"
    
    def on_load(self):
        """Called when plugin is loaded"""
        print(f"Plugin {self.name} loaded!")
    
    def on_unload(self):
        """Called when plugin is unloaded"""
        print(f"Plugin {self.name} unloaded!")
    
    def get_commands(self):
        """Return available commands"""
        return {
            "hello": self.hello_command,
            "process": self.process_command
        }
    
    def hello_command(self):
        """Hello command"""
        return f"Hello from {self.name}!"
    
    def process_command(self, data):
        """Process command"""
        return f"Processing: {data}"
'''
    
    with open(os.path.join(plugin_dir, "plugin.py"), 'w', encoding='utf-8') as f:
        f.write(template_code)
    
    print(f"Plugin template created at {plugin_dir}")

