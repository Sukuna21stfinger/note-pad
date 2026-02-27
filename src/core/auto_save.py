"""
Auto-save functionality for automatic note saving
"""

from PyQt5.QtCore import QTimer, pyqtSignal, QObject
import threading


class AutoSaveManager(QObject):
    """Manages automatic saving of notes"""
    
    save_requested = pyqtSignal(str, str)  # note_id, content
    
    def __init__(self, interval_ms=5000):
        """
        Initialize auto-save manager
        
        Args:
            interval_ms: Auto-save interval in milliseconds (default: 5000ms = 5s)
        """
        super().__init__()
        self.interval_ms = interval_ms
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_save_timer)
        self.pending_changes = {}
        self.current_note_id = None
    
    def set_current_note(self, note_id):
        """Set the currently active note"""
        self.current_note_id = note_id
    
    def mark_dirty(self, note_id, content):
        """
        Mark a note as having unsaved changes
        
        Args:
            note_id: Note ID
            content: Current content
        """
        self.pending_changes[note_id] = content
        
        # Start timer if not already running
        if not self.timer.isActive():
            self.timer.start(self.interval_ms)
    
    def _on_save_timer(self):
        """Handle auto-save timer event"""
        if self.pending_changes:
            # Save the current note if there are changes
            if self.current_note_id in self.pending_changes:
                content = self.pending_changes[self.current_note_id]
                self.save_requested.emit(self.current_note_id, content)
                del self.pending_changes[self.current_note_id]
            
            # Stop timer if no more pending changes
            if not self.pending_changes:
                self.timer.stop()
    
    def force_save(self):
        """Force immediate save of all pending changes"""
        for note_id, content in self.pending_changes.items():
            self.save_requested.emit(note_id, content)
        self.pending_changes.clear()
        self.timer.stop()
    
    def start(self):
        """Start auto-save monitoring"""
        if not self.timer.isActive():
            self.timer.start(self.interval_ms)
    
    def stop(self):
        """Stop auto-save monitoring and save pending changes"""
        self.force_save()
        self.timer.stop()
