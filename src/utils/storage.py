"""
Storage utility module for handling note data persistence
"""

import json
import os
from datetime import datetime
from pathlib import Path


def get_default_data_path():
    """Get the default data path on Desktop"""
    desktop = Path.home() / "Desktop"
    data_folder = desktop / "AdvancedNotepad"
    data_folder.mkdir(exist_ok=True)
    return str(data_folder)


class StorageManager:
    """Manages all file storage operations for notes"""
    
    def __init__(self, data_dir="data"):
        """
        Initialize storage manager
        
        Args:
            data_dir: Directory where notes will be stored
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.notes_dir = self.data_dir / "notes"
        self.notes_dir.mkdir(exist_ok=True)
        self.index_file = self.data_dir / "index.json"
        self._load_index()
    
    def _load_index(self):
        """Load the notes index from disk"""
        if self.index_file.exists():
            with open(self.index_file, 'r', encoding='utf-8') as f:
                self.index = json.load(f)
        else:
            self.index = {}
            self._save_index()
    
    def _save_index(self):
        """Save the notes index to disk"""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, indent=2, ensure_ascii=False)
    
    def create_note(self, title, content="", tags=None):
        """
        Create a new note
        
        Args:
            title: Note title
            content: Note content
            tags: List of tags
            
        Returns:
            Note ID
        """
        note_id = self._generate_id()
        note_data = {
            "id": note_id,
            "title": title,
            "content": content,
            "created_at": datetime.now().isoformat(),
            "modified_at": datetime.now().isoformat(),
            "tags": tags or [],
            "links": [],
            "subnotes": []
        }
        
        self._save_note(note_id, note_data)
        self.index[note_id] = {
            "title": title,
            "created_at": note_data["created_at"],
            "modified_at": note_data["modified_at"]
        }
        self._save_index()
        
        return note_id
    
    def update_note(self, note_id, content, title=None):
        """
        Update an existing note
        
        Args:
            note_id: Note ID
            content: Updated content
            title: Updated title (optional)
        """
        note_data = self.load_note(note_id)
        if note_data:
            note_data["content"] = content
            if title:
                note_data["title"] = title
            note_data["modified_at"] = datetime.now().isoformat()
            
            self._save_note(note_id, note_data)
            self.index[note_id]["modified_at"] = note_data["modified_at"]
            if title:
                self.index[note_id]["title"] = title
            self._save_index()
    
    def load_note(self, note_id):
        """
        Load a note by ID
        
        Args:
            note_id: Note ID
            
        Returns:
            Note data dictionary
        """
        note_file = self.notes_dir / f"{note_id}.json"
        if note_file.exists():
            with open(note_file, 'r', encoding='utf-8') as f:
                note_data = json.load(f)
                # Ensure backward compatibility: add subnotes list if missing
                if 'subnotes' not in note_data:
                    note_data['subnotes'] = []
                return note_data
        return None
    
    def _save_note(self, note_id, note_data):
        """Save note to disk"""
        note_file = self.notes_dir / f"{note_id}.json"
        with open(note_file, 'w', encoding='utf-8') as f:
            json.dump(note_data, f, indent=2, ensure_ascii=False)
    
    def delete_note(self, note_id):
        """
        Delete a note
        
        Args:
            note_id: Note ID to delete
        """
        note_file = self.notes_dir / f"{note_id}.json"
        if note_file.exists():
            note_file.unlink()
        
        if note_id in self.index:
            del self.index[note_id]
            self._save_index()
    
    def get_all_notes(self):
        """Get all notes metadata"""
        return self.index
    
    def search_notes(self, query):
        """
        Search notes by title or content
        
        Args:
            query: Search query string
            
        Returns:
            List of matching note IDs
        """
        results = []
        query_lower = query.lower()
        
        for note_id, metadata in self.index.items():
            if query_lower in metadata["title"].lower():
                results.append(note_id)
            else:
                note_data = self.load_note(note_id)
                if note_data and query_lower in note_data["content"].lower():
                    results.append(note_id)
        
        return results
    
    def add_link(self, source_id, target_id):
        """
        Add a link from one note to another
        
        Args:
            source_id: Source note ID
            target_id: Target note ID
        """
        note_data = self.load_note(source_id)
        if note_data and target_id not in note_data["links"]:
            note_data["links"].append(target_id)
            self._save_note(source_id, note_data)

    def add_subnote(self, source_id, target_id):
        """
        Embed a note as a sub-note (extension) of another note

        Args:
            source_id: Source note ID
            target_id: Target note ID to embed
        """
        note_data = self.load_note(source_id)
        if note_data:
            if 'subnotes' not in note_data:
                note_data['subnotes'] = []
            if target_id not in note_data['subnotes']:
                note_data['subnotes'].append(target_id)
                self._save_note(source_id, note_data)
    
    def remove_link(self, source_id, target_id):
        """
        Remove a link between notes
        
        Args:
            source_id: Source note ID
            target_id: Target note ID
        """
        note_data = self.load_note(source_id)
        if note_data and target_id in note_data["links"]:
            note_data["links"].remove(target_id)
            self._save_note(source_id, note_data)

    def remove_subnote(self, source_id, target_id):
        """
        Remove an embedded sub-note relationship
        """
        note_data = self.load_note(source_id)
        if note_data and 'subnotes' in note_data and target_id in note_data['subnotes']:
            note_data['subnotes'].remove(target_id)
            self._save_note(source_id, note_data)
    
    def _generate_id(self):
        """Generate a unique note ID"""
        timestamp = str(int(datetime.now().timestamp() * 1000))
        counter = len(self.index)
        return f"note_{timestamp}_{counter}"
