"""
Note management core functionality
"""

from PyQt5.QtCore import QObject, pyqtSignal
from utils.storage import StorageManager


class NoteManager(QObject):
    """Manages note operations and data"""
    
    note_created = pyqtSignal(str)  # note_id
    note_updated = pyqtSignal(str)  # note_id
    note_deleted = pyqtSignal(str)  # note_id
    notes_list_changed = pyqtSignal()
    
    def __init__(self, storage_manager):
        """
        Initialize note manager
        
        Args:
            storage_manager: StorageManager instance
        """
        super().__init__()
        self.storage = storage_manager
    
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
        note_id = self.storage.create_note(title, content, tags)
        self.note_created.emit(note_id)
        self.notes_list_changed.emit()
        return note_id
    
    def update_note(self, note_id, content, title=None):
        """
        Update a note
        
        Args:
            note_id: Note ID
            content: Updated content
            title: Updated title (optional)
        """
        self.storage.update_note(note_id, content, title)
        self.note_updated.emit(note_id)
        self.notes_list_changed.emit()
    
    def delete_note(self, note_id):
        """
        Delete a note
        
        Args:
            note_id: Note ID to delete
        """
        self.storage.delete_note(note_id)
        self.note_deleted.emit(note_id)
        self.notes_list_changed.emit()
    
    def get_note(self, note_id):
        """
        Get a note by ID
        
        Args:
            note_id: Note ID
            
        Returns:
            Note data dictionary
        """
        return self.storage.load_note(note_id)
    
    def get_all_notes(self):
        """Get all notes metadata"""
        return self.storage.get_all_notes()
    
    def search_notes(self, query):
        """
        Search notes
        
        Args:
            query: Search query
            
        Returns:
            List of matching note IDs
        """
        return self.storage.search_notes(query)
    
    def rename_note(self, note_id, new_title):
        """
        Rename a note
        
        Args:
            note_id: Note ID
            new_title: New title
        """
        note_data = self.storage.load_note(note_id)
        if note_data:
            self.update_note(note_id, note_data["content"], new_title)
    
    def get_note_content(self, note_id):
        """Get content of a specific note"""
        note_data = self.storage.load_note(note_id)
        return note_data["content"] if note_data else ""
    
    def get_note_title(self, note_id):
        """Get title of a specific note"""
        note_data = self.storage.load_note(note_id)
        return note_data["title"] if note_data else ""
