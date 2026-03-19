"""
Advanced Notepad - Consolidated Core Module
Combines all core functionality: Note Management, Auto-Save, Links, Markdown
"""

import json
import os
from uuid import uuid4
from datetime import datetime
import re
import threading

from PyQt5.QtCore import QObject, pyqtSignal, QTimer


# ==================== MANAGERS ====================

class NoteManager(QObject):
    """Manages note CRUD operations and search"""
    
    note_created = pyqtSignal(str)
    note_updated = pyqtSignal(str)
    note_deleted = pyqtSignal(str)
    notes_list_changed = pyqtSignal()
    
    def __init__(self, storage_manager):
        super().__init__()
        self.storage = storage_manager
    
    def create_note(self, title, content="", tags=None):
        note_id = self.storage.create_note(title, content, tags)
        self.note_created.emit(note_id)
        self.notes_list_changed.emit()
        return note_id
    
    def update_note(self, note_id, content, title=None):
        self.storage.update_note(note_id, content, title)
        self.note_updated.emit(note_id)
        self.notes_list_changed.emit()
    
    def delete_note(self, note_id):
        self.storage.delete_note(note_id)
        self.note_deleted.emit(note_id)
        self.notes_list_changed.emit()
    
    def get_note(self, note_id):
        return self.storage.load_note(note_id)
    
    def get_all_notes(self):
        return self.storage.get_all_notes()
    
    def search_notes(self, query):
        return self.storage.search_notes(query)
    
    def rename_note(self, note_id, new_title):
        note = self.storage.load_note(note_id)
        if note:
            self.update_note(note_id, note['content'], new_title)


class LinkManager(QObject):
    """Manages links between notes"""
    
    link_created = pyqtSignal(str, str)
    link_removed = pyqtSignal(str, str)
    
    def __init__(self, storage_manager):
        super().__init__()
        self.storage = storage_manager
    
    def create_link(self, source_id, target_id):
        self.storage.add_link(source_id, target_id)
        self.link_created.emit(source_id, target_id)
    
    def remove_link(self, source_id, target_id):
        self.storage.remove_link(source_id, target_id)
        self.link_removed.emit(source_id, target_id)
    
    def get_links(self, note_id):
        note = self.storage.load_note(note_id)
        return note.get('links', []) if note else []
    
    def has_link_to(self, source_id, target_id):
        return target_id in self.get_links(source_id)


class AutoSaveManager(QObject):
    """Manages automatic saving of notes"""
    
    save_requested = pyqtSignal(str, str)
    
    def __init__(self, interval_ms=5000):
        super().__init__()
        self.interval_ms = interval_ms
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_save_timer)
        self.pending_changes = {}
        self.current_note_id = None
    
    def set_current_note(self, note_id):
        self.current_note_id = note_id
    
    def mark_dirty(self, note_id, content):
        self.pending_changes[note_id] = content
        if not self.timer.isActive():
            self.timer.start(self.interval_ms)
    
    def _on_save_timer(self):
        if self.pending_changes and self.current_note_id in self.pending_changes:
            self.save_requested.emit(self.current_note_id, self.pending_changes[self.current_note_id])
            del self.pending_changes[self.current_note_id]
        
        if not self.pending_changes:
            self.timer.stop()
    
    def force_save(self):
        for note_id, content in list(self.pending_changes.items()):
            self.save_requested.emit(note_id, content)
        self.pending_changes.clear()
        self.timer.stop()


# ==================== MARKDOWN & FORMATTING ====================

class MarkdownProcessor:
    """Converts markdown to HTML"""
    
    @staticmethod
    def markdown_to_html(text):
        if not text:
            return text
        
        html = MarkdownProcessor._escape_html(text)
        code_blocks = []
        html = MarkdownProcessor._save_code_blocks(html, code_blocks)
        
        # Inline code
        html = re.sub(r'`([^`]+)`', 
                     r'<code style="background: #f0e6d2; padding: 2px 4px; border-radius: 3px;">\1</code>', 
                     html)
        
        # Headings
        html = re.sub(r'^### (.+)$', r'<h3 style="color: #a87f4a; margin: 12px 0;">\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2 style="color: #a87f4a; margin: 15px 0;">\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.+)$', r'<h1 style="color: #a87f4a; margin: 18px 0;">\1</h1>', html, flags=re.MULTILINE)
        
        # Bold & Italic
        html = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html)
        html = re.sub(r'__(.+?)__', r'<b>\1</b>', html)
        html = re.sub(r'\*(.+?)\*', r'<i>\1</i>', html)
        html = re.sub(r'_(.+?)_', r'<i>\1</i>', html)
        html = re.sub(r'~~(.+?)~~', r'<strike>\1</strike>', html)
        
        # Links
        html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2" style="color: #d4a574;">\1</a>', html)
        
        # Blockquotes
        html = re.sub(r'^> (.+)$', 
                     r'<div style="border-left: 4px solid #d4a574; padding: 8px; color: #5a5a5a;">\1</div>', 
                     html, flags=re.MULTILINE)
        
        # Lists
        html = re.sub(r'^[\*\-] (.+)$', r'<div style="margin-left: 20px;">• \1</div>', html, flags=re.MULTILINE)
        html = re.sub(r'^\d+\. (.+)$', r'<div style="margin-left: 20px;">\g<0></div>', html, flags=re.MULTILINE)
        
        # Restore code blocks
        for i, block in enumerate(code_blocks):
            html = html.replace(f'<!-- BLOCK_{i} -->', MarkdownProcessor._format_code_block(block))
        
        return html
    
    @staticmethod
    def _escape_html(text):
        return (text.replace('&', '&amp;').replace('<', '&lt;')
                   .replace('>', '&gt;').replace('"', '&quot;'))
    
    @staticmethod
    def _save_code_blocks(html, code_blocks):
        pattern = r'```[\s\S]*?```'
        matches = list(re.finditer(pattern, html))
        
        for i, match in enumerate(reversed(matches)):
            code_blocks.insert(0, match.group())
            html = html[:match.start()] + f'<!-- BLOCK_{i} -->' + html[match.end():]
        
        return html
    
    @staticmethod
    def _format_code_block(block):
        lang_match = re.match(r'```(\w*)\n([\s\S]*)\n```', block)
        if lang_match:
            lang = lang_match.group(1) or 'text'
            code = lang_match.group(2)
        else:
            lang = 'text'
            code = block[3:-3]
        
        return f'<pre style="background: #f5f5f5; padding: 12px; border-radius: 4px; overflow-x: auto;"><code class="language-{lang}">{code}</code></pre>'


class SyntaxHighlighter:
    """Basic syntax highlighting patterns"""
    
    PATTERNS = {
        'keyword': (r'\b(def|class|import|from|if|else|for|while|return)\b', '#0066cc'),
        'string': (r'"[^"]*"|\'[^\']*\'', '#dd4444'),
        'comment': (r'#.*$', '#888888'),
        'number': (r'\b\d+\b', '#dd7700'),
    }


class TableSupport:
    """Markdown table support"""
    
    @staticmethod
    def parse_table(markdown_text):
        """Parse markdown table format"""
        lines = markdown_text.strip().split('\n')
        if len(lines) < 2:
            return None
        
        header = [cell.strip() for cell in lines[0].split('|')[1:-1]]
        rows = []
        
        for line in lines[2:]:
            if line.strip():
                row = [cell.strip() for cell in line.split('|')[1:-1]]
                rows.append(row)
        
        return {'header': header, 'rows': rows}
