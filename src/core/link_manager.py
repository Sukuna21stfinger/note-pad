"""
Link management for inter-note references
"""

from PyQt5.QtCore import QObject, pyqtSignal
from utils.storage import StorageManager


class LinkManager(QObject):
    """Manages links between notes"""
    
    link_created = pyqtSignal(str, str)  # source_id, target_id
    link_removed = pyqtSignal(str, str)  # source_id, target_id
    subnote_created = pyqtSignal(str, str)  # source_id, target_id
    subnote_removed = pyqtSignal(str, str)  # source_id, target_id
    
    def __init__(self, storage_manager):
        """
        Initialize link manager
        
        Args:
            storage_manager: StorageManager instance
        """
        super().__init__()
        self.storage = storage_manager
    
    def create_link(self, source_id, target_id):
        """
        Create a link from source note to target note
        
        Args:
            source_id: Source note ID
            target_id: Target note ID
        """
        self.storage.add_link(source_id, target_id)
        self.link_created.emit(source_id, target_id)

    def create_subnote(self, source_id, target_id):
        """
        Create an embedded sub-note relationship (source embeds target)
        """
        self.storage.add_subnote(source_id, target_id)
        self.subnote_created.emit(source_id, target_id)
    
    def remove_link(self, source_id, target_id):
        """
        Remove a link between notes
        
        Args:
            source_id: Source note ID
            target_id: Target note ID
        """
        self.storage.remove_link(source_id, target_id)
        self.link_removed.emit(source_id, target_id)

    def remove_subnote(self, source_id, target_id):
        """
        Remove an embedded sub-note relationship
        """
        self.storage.remove_subnote(source_id, target_id)
        self.subnote_removed.emit(source_id, target_id)
    
    def get_links(self, note_id):
        """
        Get all links from a note
        
        Args:
            note_id: Note ID
            
        Returns:
            List of linked note IDs
        """
        note_data = self.storage.load_note(note_id)
        return note_data["links"] if note_data else []
    
    def get_backlinks(self, note_id):
        """
        Get all notes that link to this note (backlinks)
        
        Args:
            note_id: Note ID
            
        Returns:
            List of note IDs that link to this note
        """
        backlinks = []
        for n_id, metadata in self.storage.get_all_notes().items():
            if n_id != note_id:
                note_data = self.storage.load_note(n_id)
                if note_data and note_id in note_data["links"]:
                    backlinks.append(n_id)
        return backlinks
    
    def get_link_graph(self):
        """
        Get the complete link graph
        
        Returns:
            Dictionary mapping note IDs to their linked note IDs
        """
        graph = {}
        for note_id, metadata in self.storage.get_all_notes().items():
            note_data = self.storage.load_note(note_id)
            if note_data:
                graph[note_id] = {
                    'links': note_data.get('links', []),
                    'subnotes': note_data.get('subnotes', [])
                }
        return graph

    def get_subnotes(self, note_id):
        """Return embedded sub-note IDs for a note"""
        note_data = self.storage.load_note(note_id)
        return note_data.get('subnotes', []) if note_data else []
