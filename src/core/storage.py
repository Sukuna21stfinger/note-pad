"""
Advanced Notepad - Consolidated Utils Module
Combines Storage, Settings, and Configuration
"""

import json
import os
from uuid import uuid4
from datetime import datetime
from pathlib import Path


def get_default_data_path():
    """Get the default data path on Desktop"""
    desktop = Path.home() / "Desktop"
    data_folder = desktop / "AdvancedNotepad"
    data_folder.mkdir(exist_ok=True)
    return str(data_folder)


class StorageManager:
    """Handles JSON-based note persistence"""
    
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.notes_dir = self.data_dir / "notes"
        self.index_file = self.data_dir / "index.json"
        self.settings_file = self.data_dir / "settings.json"
        
        self.data_dir.mkdir(exist_ok=True)
        self.notes_dir.mkdir(exist_ok=True)
        self.index = self._load_index()
    
    def create_note(self, title, content="", tags=None):
        """Create a new note and return ID"""
        note_id = str(uuid4())
        note = {
            'id': note_id,
            'title': title,
            'content': content,
            'tags': tags or [],
            'links': [],
            'created_at': datetime.now().isoformat(),
            'modified_at': datetime.now().isoformat()
        }
        
        self._save_note(note_id, note)
        self.index[note_id] = {
            'title': title,
            'created_at': note['created_at'],
            'modified_at': note['modified_at']
        }
        self._save_index()
        return note_id
    
    def update_note(self, note_id, content, title=None):
        """Update an existing note"""
        note = self.load_note(note_id)
        if note:
            note['content'] = content
            if title:
                note['title'] = title
            note['modified_at'] = datetime.now().isoformat()
            self._save_note(note_id, note)
            self.index[note_id]['modified_at'] = note['modified_at']
            if title:
                self.index[note_id]['title'] = title
            self._save_index()
    
    def delete_note(self, note_id):
        """Delete a note"""
        note_file = self.notes_dir / f"{note_id}.json"
        if note_file.exists():
            note_file.unlink()
        if note_id in self.index:
            del self.index[note_id]
        self._save_index()
    
    def load_note(self, note_id):
        """Load a note by ID"""
        try:
            note_file = self.notes_dir / f"{note_id}.json"
            if note_file.exists():
                with open(note_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error loading note {note_id}: {e}")
        return None
    
    def get_all_notes(self):
        """Get all notes with metadata"""
        notes = []
        for note_id in self.index.keys():
            note = self.load_note(note_id)
            if note:
                notes.append(note)
        return sorted(notes, key=lambda x: x['modified_at'], reverse=True)
    
    def search_notes(self, query):
        """Search notes by title and content"""
        results = []
        query_lower = query.lower()
        
        for note_id in self.index.keys():
            note = self.load_note(note_id)
            if note:
                if (query_lower in note['title'].lower() or 
                    query_lower in note['content'].lower()):
                    results.append(note_id)
        
        return results
    
    def add_link(self, source_id, target_id):
        """Add a link from one note to another"""
        note = self.load_note(source_id)
        if note and target_id not in note['links']:
            note['links'].append(target_id)
            self._save_note(source_id, note)
    
    def remove_link(self, source_id, target_id):
        """Remove a link between notes"""
        note = self.load_note(source_id)
        if note and target_id in note['links']:
            note['links'].remove(target_id)
            self._save_note(source_id, note)
    
    def _save_note(self, note_id, note):
        """Save a note to disk"""
        try:
            note_file = self.notes_dir / f"{note_id}.json"
            with open(note_file, 'w', encoding='utf-8') as f:
                json.dump(note, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving note {note_id}: {e}")
    
    def _load_index(self):
        """Load the index file"""
        try:
            if self.index_file.exists():
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error loading index: {e}")
        return {}
    
    def _save_index(self):
        """Save the index file"""
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.index, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving index: {e}")


class SettingsManager:
    """Manages application settings"""
    
    DEFAULT_SETTINGS = {
        'auto_save_interval': 5000,
        'window_geometry': None,
        'last_opened_note': None,
        'show_markdown_preview': True,
        'theme': 'light',
        'font_size': 11,
        'font_family': 'Courier New',
        'data_path': None  # Will be set to Desktop path if None
    }
    
    def __init__(self, storage_dir="data"):
        self.settings_file = Path(storage_dir) / "settings.json"
        Path(storage_dir).mkdir(exist_ok=True)
        self.settings = self._load_settings()
        
        # Ensure data_path is set
        if not self.settings.get('data_path'):
            self.settings['data_path'] = get_default_data_path()
            self._save_settings()
    
    def get_data_path(self):
        """Get the current data path (Desktop folder by default)"""
        path = self.settings.get('data_path')
        if not path:
            path = get_default_data_path()
            self.settings['data_path'] = path
            self._save_settings()
        return path
    
    def set_data_path(self, path):
        """Set the data path to a custom location"""
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        self.settings['data_path'] = str(p.absolute())
        self._save_settings()
    
    def get(self, key, default=None):
        """Get a setting value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set a setting value"""
        self.settings[key] = value
        self._save_settings()
    
    def get_all(self):
        """Get all settings"""
        return self.settings.copy()
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        self.settings = self.DEFAULT_SETTINGS.copy()
        self._save_settings()
    
    def _load_settings(self):
        """Load settings from file"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error loading settings: {e}")
        return self.DEFAULT_SETTINGS.copy()
    
    def _save_settings(self):
        """Save settings to file"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2)
        except IOError as e:
            print(f"Error saving settings: {e}")
