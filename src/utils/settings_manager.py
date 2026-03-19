"""
Settings manager for application preferences
"""

import json
from pathlib import Path


def get_default_data_path():
    """Get the default data path on Desktop"""
    desktop = Path.home() / "Desktop"
    data_folder = desktop / "AdvancedNotepad"
    data_folder.mkdir(exist_ok=True)
    return str(data_folder)


class SettingsManager:
    """Manage application settings and preferences"""
    
    DEFAULT_SETTINGS = {
        'theme': 'light',
        'auto_save_interval': 5000,
        'markdown_enabled': True,
        'syntax_highlight_enabled': True,
        'font_size': 12,
        'font_family': 'Segoe UI',
        'data_path': None,
        'pinned_notes': [],
    }
    
    def __init__(self, settings_file='data/settings.json'):
        """
        Initialize settings manager
        
        Args:
            settings_file: Path to settings file
        """
        self.settings_file = Path(settings_file).resolve()
        self.settings_file.parent.mkdir(parents=True, exist_ok=True)
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Load settings from file"""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    settings = self.DEFAULT_SETTINGS.copy()
                    settings.update(loaded)
                    return settings
            except Exception:
                pass
        
        return self.DEFAULT_SETTINGS.copy()
    
    def save_settings(self):
        """Save settings to file"""
        try:
            # Ensure parent directory exists
            self.settings_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Warning: Could not save settings file {self.settings_file}: {e}")
            # Continue without saving - settings will use defaults on next run
    
    def get(self, key, default=None):
        """
        Get a setting value
        
        Args:
            key: Setting key
            default: Default value if not found
            
        Returns:
            Setting value
        """
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """
        Set a setting value
        
        Args:
            key: Setting key
            value: Setting value
        """
        self.settings[key] = value
        self.save_settings()
    
    def get_theme(self):
        """Get current theme (light or dark)"""
        return self.get('theme', 'light')

    def set_theme(self, theme):
        """Set theme"""
        self.set('theme', theme)

    def is_dark_mode(self):
        """Check if dark mode is enabled"""
        return self.get_theme() == 'dark'

    def get_pinned_notes(self):
        """Get list of pinned note IDs"""
        return self.get('pinned_notes', [])

    def pin_note(self, note_id):
        """Pin a note"""
        pinned = self.get_pinned_notes()
        if note_id not in pinned:
            pinned.append(note_id)
            self.set('pinned_notes', pinned)

    def unpin_note(self, note_id):
        """Unpin a note"""
        pinned = self.get_pinned_notes()
        if note_id in pinned:
            pinned.remove(note_id)
            self.set('pinned_notes', pinned)
    
    def get_auto_save_interval(self):
        """Get auto-save interval in milliseconds"""
        return self.get('auto_save_interval', 5000)
    
    def set_auto_save_interval(self, interval_ms):
        """Set auto-save interval"""
        self.set('auto_save_interval', interval_ms)
    
    def is_markdown_enabled(self):
        """Check if markdown is enabled"""
        return self.get('markdown_enabled', True)
    
    def set_markdown_enabled(self, enabled):
        """Set markdown enabled"""
        self.set('markdown_enabled', enabled)
    
    def is_syntax_highlight_enabled(self):
        """Check if syntax highlighting is enabled"""
        return self.get('syntax_highlight_enabled', True)
    
    def set_syntax_highlight_enabled(self, enabled):
        """Set syntax highlighting enabled"""
        self.set('syntax_highlight_enabled', enabled)
    
    def get_data_path(self):
        """Get the current data path (Desktop folder by default)"""
        path = self.get('data_path')
        if not path:
            path = get_default_data_path()
            self.set('data_path', path)
        return path
    
    def set_data_path(self, path):
        """Set the data path to a custom location"""
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        self.set('data_path', str(p.absolute()))
