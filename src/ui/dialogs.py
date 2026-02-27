"""
Custom dialogs for the application with notebook styling
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QListWidget, QListWidgetItem, QPushButton, QMessageBox,
    QComboBox, QTextEdit, QSpinBox, QFileDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor, QPalette


class NewNoteDialog(QDialog):
    """Dialog for creating a new note"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📝 Create New Note")
        self.setGeometry(100, 100, 450, 250)
        self._setup_style()
        self.init_ui()
    
    def _setup_style(self):
        """Setup dialog style"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QLabel {
                color: #2c2c2c;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 4px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
        """)
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Title input
        title_label = QLabel("📌 Note Title:")
        layout.addWidget(title_label)
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter note title...")
        layout.addWidget(self.title_input)
        
        # Tags input
        tags_label = QLabel("🏷️  Tags (comma-separated):")
        layout.addWidget(tags_label)
        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("e.g., work, important, urgent")
        layout.addWidget(self.tags_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        create_btn = QPushButton("✓ Create")
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #d86c5f;
            }
            QPushButton:hover {
                background-color: #c85c4f;
            }
        """)
        
        create_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(create_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_title(self):
        """Get entered title"""
        return self.title_input.text()
    
    def get_tags(self):
        """Get entered tags"""
        tags_str = self.tags_input.text()
        return [tag.strip() for tag in tags_str.split(',') if tag.strip()]


class LinkNoteDialog(QDialog):
    """Dialog for linking notes"""
    
    def __init__(self, current_note_id, notes_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔗 Link Note")
        self.setGeometry(100, 100, 450, 400)
        self.current_note_id = current_note_id
        self.notes_data = notes_data
        self.selected_note_id = None
        self._setup_style()
        self.init_ui()
    
    def _setup_style(self):
        """Setup dialog style"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QLabel {
                color: #2c2c2c;
                font-weight: bold;
            }
            QListWidget {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 #d4a574, stop:1 #c89560);
                color: white;
            }
            QListWidget::item:hover {
                background-color: #f5ead8;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 4px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
        """)
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Select a note to link:"))
        
        # Notes list
        self.notes_list = QListWidget()
        for note_id, metadata in self.notes_data.items():
            if note_id != self.current_note_id:
                item = QListWidgetItem(metadata["title"])
                item.setData(Qt.UserRole, note_id)
                self.notes_list.addItem(item)
        
        self.notes_list.itemClicked.connect(self._on_note_selected)
        layout.addWidget(self.notes_list)

        # Link mode selection (Reference or Embed as Sub-note)
        layout.addWidget(QLabel("Link Mode:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Reference", "Embed as Sub-note"])
        layout.addWidget(self.mode_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        link_btn = QPushButton("✓ Link")
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #d86c5f;
            }
            QPushButton:hover {
                background-color: #c85c4f;
            }
        """)
        
        link_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        link_btn.setEnabled(False)
        
        self.link_btn = link_btn
        button_layout.addWidget(link_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _on_note_selected(self, item):
        """Handle note selection"""
        self.selected_note_id = item.data(Qt.UserRole)
        self.link_btn.setEnabled(True)
    
    def get_selected_note_id(self):
        """Get selected note ID"""
        return self.selected_note_id

    def get_mode(self):
        """Get selected link mode"""
        return self.mode_combo.currentText()


class RenameNoteDialog(QDialog):
    """Dialog for renaming a note"""
    
    def __init__(self, current_title, parent=None):
        super().__init__(parent)
        self.setWindowTitle("✏️  Rename Note")
        self.setGeometry(100, 100, 450, 180)
        self.current_title = current_title
        self._setup_style()
        self.init_ui()
    
    def _setup_style(self):
        """Setup dialog style"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QLabel {
                color: #2c2c2c;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 4px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
        """)
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        layout.addWidget(QLabel("New Title:"))
        self.title_input = QLineEdit()
        self.title_input.setText(self.current_title)
        self.title_input.selectAll()
        layout.addWidget(self.title_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        rename_btn = QPushButton("✓ Rename")
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #d86c5f;
            }
            QPushButton:hover {
                background-color: #c85c4f;
            }
        """)
        
        rename_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(rename_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_new_title(self):
        """Get new title"""
        return self.title_input.text()


class FindAndReplaceDialog(QDialog):
    """Dialog for finding and replacing text"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔍 Find and Replace")
        self.setGeometry(100, 100, 500, 280)
        self._setup_style()
        self.init_ui()
    
    def _setup_style(self):
        """Setup dialog style"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QLabel {
                color: #2c2c2c;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 4px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
        """)
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Find
        layout.addWidget(QLabel("🔎 Find:"))
        self.find_input = QLineEdit()
        layout.addWidget(self.find_input)
        
        # Replace
        layout.addWidget(QLabel("✎ Replace with:"))
        self.replace_input = QLineEdit()
        layout.addWidget(self.replace_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        find_btn = QPushButton("Find All")
        replace_btn = QPushButton("Replace All")
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #d86c5f;
            }
            QPushButton:hover {
                background-color: #c85c4f;
            }
        """)
        
        find_btn.clicked.connect(self.accept)
        replace_btn.clicked.connect(self._on_replace_all)
        close_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(find_btn)
        button_layout.addWidget(replace_btn)
        button_layout.addWidget(close_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _on_replace_all(self):
        """Handle replace all action"""
        self.replace_all = True
        self.accept()
    
    def get_find_text(self):
        """Get find text"""
        return self.find_input.text()
    
    def get_replace_text(self):
        """Get replace text"""
        return self.replace_input.text()


class TableSizeDialog(QDialog):
    """Dialog for selecting table size"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📋 Create Table")
        self.setGeometry(100, 100, 400, 220)
        self.rows = 3
        self.cols = 3
        self._setup_style()
        self.init_ui()
    
    def _setup_style(self):
        """Setup dialog style"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QLabel {
                color: #2c2c2c;
                font-weight: bold;
            }
            QSpinBox {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                min-height: 32px;
            }
            QSpinBox:focus {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 4px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
        """)
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Title
        title = QLabel("📋 Select Table Size:")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)
        
        # Rows selection
        rows_layout = QHBoxLayout()
        rows_label = QLabel("Number of Rows:")
        rows_label.setMinimumWidth(120)
        self.rows_spinbox = QSpinBox()
        self.rows_spinbox.setMinimum(1)
        self.rows_spinbox.setMaximum(20)
        self.rows_spinbox.setValue(3)
        self.rows_spinbox.setMinimumWidth(80)
        rows_layout.addWidget(rows_label)
        rows_layout.addWidget(self.rows_spinbox)
        rows_layout.addStretch()
        layout.addLayout(rows_layout)
        
        # Columns selection
        cols_layout = QHBoxLayout()
        cols_label = QLabel("Number of Columns:")
        cols_label.setMinimumWidth(120)
        self.cols_spinbox = QSpinBox()
        self.cols_spinbox.setMinimum(1)
        self.cols_spinbox.setMaximum(20)
        self.cols_spinbox.setValue(3)
        self.cols_spinbox.setMinimumWidth(80)
        cols_layout.addWidget(cols_label)
        cols_layout.addWidget(self.cols_spinbox)
        cols_layout.addStretch()
        layout.addLayout(cols_layout)
        
        layout.addSpacing(10)
        
        # Buttons
        button_layout = QHBoxLayout()
        create_btn = QPushButton("✓ Create")
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #d86c5f;
            }
            QPushButton:hover {
                background-color: #c85c4f;
            }
        """)
        
        create_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(create_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_table_size(self):
        """Get selected table size (rows, cols)"""
        return self.rows_spinbox.value(), self.cols_spinbox.value()


class StartupDialog(QDialog):
    """Mandatory startup dialog to choose between creating or opening a note"""
    
    def __init__(self, has_existing_notes, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📓 Advanced Notepad - Get Started")
        self.setGeometry(200, 200, 500, 350)
        self.has_existing_notes = has_existing_notes
        self.choice = None
        self._setup_style()
        self.init_ui()
        # Make dialog modal and prevent closing with X button
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowCloseButtonHint)
        self.setModal(True)
    
    def _setup_style(self):
        """Setup dialog style"""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QLabel {
                color: #2c2c2c;
                font-weight: bold;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 8px;
                padding: 15px 30px;
                font-weight: bold;
                font-size: 13px;
                min-height: 50px;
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
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Welcome to Advanced Notepad!")
        title.setFont(QFont("Georgia", 18, QFont.Bold))
        title.setStyleSheet("color: #a87f4a; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Description
        description = QLabel("""
To get started, you need to either create a new note or open an existing one.

Please choose one of the options below to continue:
        """)
        description.setFont(QFont("Segoe UI", 11))
        description.setStyleSheet("color: #5c5c5c; line-height: 1.6;")
        description.setWordWrap(True)
        layout.addWidget(description)
        
        layout.addSpacing(10)
        
        # Buttons
        new_note_btn = QPushButton("✎ Create New Note")
        new_note_btn.setMinimumHeight(55)
        new_note_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        new_note_btn.setCursor(Qt.PointingHandCursor)
        new_note_btn.clicked.connect(lambda: self._on_choice("new"))
        layout.addWidget(new_note_btn)
        
        if self.has_existing_notes:
            open_note_btn = QPushButton("📖 Open Existing Note")
            open_note_btn.setMinimumHeight(55)
            open_note_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
            open_note_btn.setCursor(Qt.PointingHandCursor)
            open_note_btn.clicked.connect(lambda: self._on_choice("open"))
            layout.addWidget(open_note_btn)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def _on_choice(self, choice):
        """Handle choice selection"""
        self.choice = choice
        self.accept()
    
    def get_choice(self):
        """Get user's choice"""
        return self.choice
