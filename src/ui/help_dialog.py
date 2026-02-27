"""
Help dialog with detailed feature documentation
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor


class HelpDialog(QDialog):
    """Comprehensive help dialog showing all features and how to use them"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📚 Advanced Notepad - Help & Features")
        self.setGeometry(100, 100, 700, 700)
        self.setMinimumWidth(700)
        self.setMinimumHeight(750)
        self._setup_style()
        self.init_ui()
    
    def _setup_style(self):
        """Setup dialog styling"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
                border: 1px solid #d9cbbe;
                border-radius: 6px;
            }
            QLabel {
                color: #2c2c2c;
                background: transparent;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 2px solid #9d6f42;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 11px;
                min-height: 35px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
                border: 2px solid #9d6f42;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
        """)
    
    def init_ui(self):
        """Initialize UI components"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QLabel("📚 How to Use Advanced Notepad")
        header_font = QFont("Georgia", 20, QFont.Bold)
        header.setFont(header_font)
        header.setStyleSheet("color: #a87f4a; margin-bottom: 10px;")
        main_layout.addWidget(header)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        scroll_layout.setContentsMargins(15, 15, 15, 15)
        
        # Features sections
        features = [
            {
                "title": "📝 Note Management",
                "items": [
                    "Create New Note: Use the sidebar to create new notes with custom titles and tags",
                    "Open Existing Notes: Click on notes in the sidebar to view or edit them",
                    "Search Notes: Use the search bar at the top to find notes by title or content",
                    "Delete Notes: Right-click on a note in the sidebar to delete it",
                    "Auto-Save: Changes are saved automatically every 5 seconds",
                ]
            },
            {
                "title": "🎨 Text Formatting",
                "items": [
                    "Bold (𝐁): Make selected text bold - Press Ctrl+B or click the Bold button",
                    "Italic (𝘐): Make selected text italic - Press Ctrl+I or click the Italic button",
                    "Underline (𝐔): Underline selected text - Press Ctrl+U or click the Underline button",
                    "Font Selection: Choose from various fonts in the toolbar dropdown",
                    "Font Size: Change text size using the size selector (8pt to 32pt)",
                    "Text Color: Click the color picker to customize text color",
                ]
            },
            {
                "title": "📊 Tables & Math",
                "items": [
                    "Insert Table: Click '📋 Table' button to insert formatted tables",
                    "Table Formatting: Supports multiple columns and rows",
                    "Math Symbols: Click '∑ Math' to access 25+ mathematical symbols",
                    "Available Symbols: Plus/Minus (±), Multiply (×), Pi (π), Sigma (Σ), and more",
                    "Greek Letters: Insert Greek letters (α, β, γ, δ, θ, λ, μ, σ, ω)",
                ]
            },
            {
                "title": "🔗 Links & Connections",
                "items": [
                    "Create Link: Click '🔗 Link' to create a link to another note",
                    "View Links: Click '📎 View Links' to see all links in current note",
                    "Navigate: Click on links in the text to jump to linked notes",
                    "Organize: Use links to create hierarchies and connections between notes",
                ]
            },
            {
                "title": "🔍 Find & Replace",
                "items": [
                    "Open Find Dialog: Click '🔍 Find' button",
                    "Find Text: Enter text to search for in the current note",
                    "Replace: Use the Replace feature to change text",
                    "Navigate Results: Move through search results one by one",
                ]
            },
            {
                "title": "📋 Text Alignment",
                "items": [
                    "Left Align: Align text to the left side",
                    "Center: Center text in the note",
                    "Right Align: Align text to the right side",
                    "Justify: Justify text to fill the entire width",
                ]
            },
            {
                "title": "📊 Statistics & Info",
                "items": [
                    "Character Count: View total characters in the current note",
                    "Word Count: See the number of words typed",
                    "Modified Time: Know when the note was last saved",
                    "Status Bar: Check note status and creation time at the bottom",
                ]
            },
            {
                "title": "💡 Keyboard Shortcuts",
                "items": [
                    "Ctrl+B: Bold selected text",
                    "Ctrl+I: Italic selected text",
                    "Ctrl+U: Underline selected text",
                    "Ctrl+Z: Undo last action",
                    "Ctrl+Y: Redo last action",
                    "Ctrl+A: Select all text",
                ]
            },
            {
                "title": "⚡ Tips & Tricks",
                "items": [
                    "Auto-Save Enabled: Your notes are automatically saved every 5 seconds",
                    "Tags: Organize notes with custom tags for easy categorization",
                    "Plain Text Storage: All notes are stored as plain text, never lose formatting",
                    "Sidebar Organization: Quickly navigate between notes using the sidebar",
                    "Hover for Help: Hover over any button to see a tooltip with usage info",
                ]
            },
        ]
        
        # Add each feature section
        for feature in features:
            section_title = QLabel(feature["title"])
            title_font = QFont("Segoe UI", 13, QFont.Bold)
            section_title.setFont(title_font)
            section_title.setStyleSheet("color: #a87f4a; margin-top: 5px;")
            scroll_layout.addWidget(section_title)
            
            for item in feature["items"]:
                item_label = QLabel(f"• {item}")
                item_font = QFont("Segoe UI", 10)
                item_label.setFont(item_font)
                item_label.setWordWrap(True)
                item_label.setStyleSheet("color: #5c5c5c; line-height: 1.6; margin-left: 15px;")
                scroll_layout.addWidget(item_label)
            
            # Add separator
            separator = QLabel("")
            separator.setStyleSheet("border-top: 1px solid #d9cbbe; margin: 10px 0px;")
            separator.setFixedHeight(15)
            scroll_layout.addWidget(separator)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)
        
        # Close button
        close_btn = QPushButton("✓ Close Help")
        close_btn.setMaximumWidth(150)
        close_btn.clicked.connect(self.accept)
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
