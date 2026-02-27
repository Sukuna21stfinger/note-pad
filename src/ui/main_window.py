"""
Main application window with notebook-style interface
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QTreeWidget, QTreeWidgetItem, QTextEdit, QPushButton, QToolBar,
    QComboBox, QSpinBox, QColorDialog, QMessageBox, QStatusBar,
    QLabel, QLineEdit, QMenu, QScrollArea, QFrame, QCheckBox,
    QShortcut, QApplication
)
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QTimer, QUrl, QUrlQuery
from PyQt5.QtGui import (
    QIcon, QFont, QColor, QTextCharFormat, QTextCursor, 
    QPalette, QBrush, QLinearGradient, QKeySequence, QTextDocument
)
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog

from core.note_manager import NoteManager
from core.auto_save import AutoSaveManager
from core.link_manager import LinkManager
from core.syntax_highlighter import CodeHighlighter
from core.table_support import TableGenerator
from utils.storage import StorageManager, get_default_data_path
from utils.settings_manager import SettingsManager
from ui.dialogs import (
    NewNoteDialog, LinkNoteDialog, RenameNoteDialog, 
    FindAndReplaceDialog, StartupDialog, TableSizeDialog
)
from ui.help_dialog import HelpDialog
from ui.preferences_dialog import PreferencesDialog


class LinkTextEdit(QTextEdit):
    """Custom QTextEdit that handles link clicks"""
    
    link_clicked = pyqtSignal(str)  # Emits note ID when link is clicked
    
    def __init__(self, parent=None):
        super().__init__(parent)
    
    def mousePressEvent(self, e):
        """Handle mouse press to detect link clicks"""
        if e.button() == Qt.LeftButton:
            cursor = self.cursorForPosition(e.pos())
            cursor.select(QTextCursor.WordUnderCursor)
            
            # Check if cursor is on an anchor/link
            char_format = cursor.charFormat()
            anchor = char_format.anchorHref()
            
            if anchor and anchor.startswith('note://'):
                # Extract note ID from the anchor
                note_id = anchor.replace('note://', '')
                self.link_clicked.emit(note_id)
                return
        
        super().mousePressEvent(e)


class AdvancedNotepadWindow(QMainWindow):
    """Main application window with notebook-style design"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📓 Advanced Notepad - Auto-Save Note Taking")
        self.setGeometry(100, 100, 1400, 800)
        
        # Initialize settings first to determine data path
        self.settings = SettingsManager("data/settings.json")
        data_path = self.settings.get_data_path()
        
        # Initialize managers with the data path from settings
        self.storage = StorageManager(data_path)
        self.note_manager = NoteManager(self.storage)
        self.auto_save = AutoSaveManager()
        self.link_manager = LinkManager(self.storage)
        self.table_generator = TableGenerator()
        
        # Current note tracking
        self.current_note_id = None
        self.notes_map = {}
        # Dark mode removed — always use light theme
        self.is_dark_mode = False
        self.has_valid_note_open = False  # Track if user has created/opened a note
        
        # Setup custom style
        self._setup_styles()
        
        # Setup UI
        self.init_ui()
        
        # Initialize status bar BEFORE startup dialog to prevent AttributeError
        self._setup_status_bar()
        
        self.setup_signals()
        self.load_notes_tree()
        
        # Show startup dialog - mandatory before user can edit
        self._show_startup_dialog()
        
        # Start auto-save
        self.auto_save.save_requested.connect(self._on_auto_save)
        self.auto_save.start()
        
        self.auto_save_label = QLabel("✓ Auto-save: Ready")
        self.auto_save_label.setFont(QFont("Segoe UI", 10))
        self.auto_save_label.setStyleSheet("""
            color: #27ae60;
            font-weight: bold;
            padding: 0px 10px;
        """)
        self.status_bar.addWidget(self.auto_save_label)
    
    def _setup_status_bar(self):
        """Setup status bar with word count and auto-save indicators"""
        # Status bar
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #f0ebe2, stop:1 #e8e0d5);
                color: #2c2c2c;
                border-top: 1px solid #d9cbbe;
                padding: 3px;
            }
        """)
        self.setStatusBar(self.status_bar)
        
        self.word_count_label = QLabel("Words: 0 | Characters: 0")
        self.word_count_label.setFont(QFont("Segoe UI", 10))
        self.word_count_label.setStyleSheet("""
            color: #a87f4a;
            font-weight: 500;
            padding: 0px 10px;
        """)
        self.status_bar.addPermanentWidget(self.word_count_label)
        
        self.auto_save_label = QLabel("✓ Auto-save: Ready")
        self.auto_save_label.setFont(QFont("Segoe UI", 10))
        self.auto_save_label.setStyleSheet("""
            color: #27ae60;
            font-weight: bold;
            padding: 0px 10px;
        """)
        self.status_bar.addWidget(self.auto_save_label)
    
    def _setup_styles(self):
        """Setup application-wide styles with dark mode support"""
        if self.is_dark_mode:
            self._setup_dark_theme()
        else:
            self._setup_light_theme()
    
    def _setup_light_theme(self):
        """Setup light theme colors with enhanced modern design"""
        # Enhanced notebook-inspired color scheme
        notebook_palette = QPalette()
        
        # Modern sophisticated colors
        cream_color = QColor("#f8f6f1")
        dark_text = QColor("#2c2c2c")
        accent_gold = QColor("#d4a574")
        
        notebook_palette.setColor(QPalette.Window, cream_color)
        notebook_palette.setColor(QPalette.Base, cream_color)
        notebook_palette.setColor(QPalette.AlternateBase, QColor("#f0ebe2"))
        notebook_palette.setColor(QPalette.Text, dark_text)
        notebook_palette.setColor(QPalette.ButtonText, dark_text)
        notebook_palette.setColor(QPalette.Button, QColor("#e8e0d5"))
        
        self.setPalette(notebook_palette)
        
        # Global stylesheet with enhanced styling
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
            }
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #faf8f3, stop:1 #f0ebe2);
                color: #2c2c2c;
            }
            QTreeWidget {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 2px solid #d4c5b0;
                border-radius: 8px;
                padding: 10px;
                outline: none;
                font-size: 11px;
                show-decoration-selected: 1;
                font-weight: 500;
            }
            QTreeWidget::item {
                padding: 6px;
                border-radius: 4px;
                background: transparent;
            }
            QTreeWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #e8dcc5, stop:1 #dfd0b5);
                color: #2c2c2c;
                border: 1px solid #d4a574;
                font-weight: 600;
                border-radius: 4px;
            }
            QTreeWidget::item:selected:focus {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #e8dcc5, stop:1 #dfd0b5);
            }
            QTreeWidget::item:hover {
                background-color: #f5ead8;
                border-radius: 4px;
            }
            QTextEdit {
                background-color: #fffbf7;
                color: #2c2c2c;
                border: 2px solid #d9cbbe;
                border-radius: 8px;
                padding: 18px;
                font-family: 'Segoe UI', serif;
                font-size: 12px;
                line-height: 1.8;
                margin: 5px;
            }
            QTextEdit:focus {
                border: 2px solid #d4a574;
                background-color: #fffbf7;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 11px;
                min-height: 32px;
                max-height: 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
            QPushButton:focus {
                outline: none;
                border: none;
            }
            QToolBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #f0e8dc, stop:1 #e2d5c3);
                border-bottom: 2px solid #c9bba8;
                padding: 8px;
                border-radius: 6px;
                margin: 5px 5px 0px 5px;
            }
            QLabel {
                color: #2c2c2c;
                background: transparent;
            }
            QComboBox {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 5px;
                padding: 6px 8px;
                font-size: 11px;
                font-weight: 500;
            }
            QComboBox:hover {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QComboBox::drop-down {
                border: none;
                background: transparent;
            }
            QComboBox QAbstractItemView {
                background-color: #fef9f3;
                color: #2c2c2c;
                selection-background-color: #e8dcc5;
                border: 1px solid #d9cbbe;
            }
            QLineEdit {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 5px;
                padding: 7px 10px;
                font-size: 11px;
                selection-background-color: #d4a574;
            }
            QLineEdit:focus {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QStatusBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #f0ebe2, stop:1 #e8dfd5);
                color: #2c2c2c;
                border-top: 1px solid #d9cbbe;
                font-weight: 500;
                padding: 3px;
            }
            QSpinBox {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
                padding: 4px;
                font-size: 11px;
            }
            QSpinBox:focus {
                border: 1.5px solid #d4a574;
            }
            QMenu {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1px solid #d9cbbe;
                border-radius: 4px;
            }
            QMenu::item:hover {
                background-color: #f0ebe2;
            }
            QMenu::item:selected {
                background-color: #e8dcc5;
            }
        """)
    
    def _setup_dark_theme(self):
        """Setup dark theme colors - professional dark mode with white text"""
        # Dark theme palette
        dark_palette = QPalette()
        
        dark_bg = QColor("#1a1a1a")
        dark_grey = QColor("#2d2d2d")
        darker_grey = QColor("#1f1f1f")
        light_text = QColor("#ffffff")
        
        dark_palette.setColor(QPalette.Window, dark_bg)
        dark_palette.setColor(QPalette.Base, dark_grey)
        dark_palette.setColor(QPalette.WindowText, light_text)
        dark_palette.setColor(QPalette.Text, light_text)
        dark_palette.setColor(QPalette.Button, dark_grey)
        dark_palette.setColor(QPalette.ButtonText, light_text)
        self.setPalette(dark_palette)
        
        dark_stylesheet = """
            QWidget {
                background-color: #1a1a1a;
                color: #ffffff;
            }
            QMainWindow {
                background-color: #1a1a1a;
            }
            QTextEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 4px;
                padding: 6px;
                font-size: 12px;
            }
            QTreeWidget {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 4px;
                gridline-color: #404040;
                show-decoration-selected: 1;
            }
            QTreeWidget::item {
                padding: 5px;
                border-radius: 4px;
            }
            QTreeWidget::item:selected {
                background-color: transparent;
                color: #ffffff;
                border: none;
                font-weight: normal;
            }
            QTreeWidget::item:selected:focus {
                background-color: transparent;
            }
            QTreeWidget::item:hover {
                background-color: #383838;
            }
            QToolBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #f0e8dc, stop:1 #e2d5c3);
                border-bottom: 2px solid #c9bba8;
                padding: 8px;
                spacing: 8px;
            }
            QToolBar QLabel {
                color: #2c2c2c;
            }
            QToolBar QComboBox {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1px solid #c9bba8;
                border-radius: 3px;
                padding: 6px 8px;
                min-height: 32px;
                max-height: 32px;
                min-width: 60px;
            }
            QToolBar QComboBox::drop-down {
                border: none;
                background-color: #fef9f3;
            }
            QPushButton {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 2px solid #505050;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 11px;
                min-height: 32px;
                max-height: 32px;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
                border: 2px solid #707070;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
                border: 2px solid #505050;
            }
            QComboBox {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #d9cbbe;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
            }
            QComboBox:hover {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QComboBox::drop-down {
                border: none;
                background-color: #fef9f3;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #ffffff;
                selection-background-color: #404040;
                border: 2px solid #505050;
            }
            QLineEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 2px solid #505050;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border: 2px solid #707070;
                background-color: #3d3d3d;
            }
            QStatusBar {
                background-color: #252525;
                color: #ffffff;
                border-top: 2px solid #404040;
            }
            QMenu {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 2px solid #505050;
            }
            QMenu::item:selected {
                background-color: #404040;
            }
            QLabel {
                color: #ffffff;
            }
            QScrollBar:vertical {
                background-color: #2d2d2d;
                width: 12px;
                border: none;
            }
            QScrollBar::handle:vertical {
                background-color: #505050;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #707070;
            }
            QScrollBar:horizontal {
                background-color: #2d2d2d;
                height: 12px;
                border: none;
            }
            QScrollBar::handle:horizontal {
                background-color: #505050;
                border-radius: 6px;
            }
            QScrollBar::handle:horizontal:hover {
                background-color: #707070;
            }
        """
        self.setStyleSheet(dark_stylesheet)
    def init_ui(self):
        """Initialize user interface with notebook design"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Set background based on theme
        if self.is_dark_mode:
            central_widget.setStyleSheet("background-color: #1a1a1a;")
        else:
            central_widget.setStyleSheet("background-color: #fefbf3;")
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)
        
        # ===== LEFT SIDEBAR =====
        left_panel = QVBoxLayout()
        
        # Title with icon
        title_layout = QHBoxLayout()
        title_label = QLabel("📚 MY NOTES")
        title_label.setFont(QFont("Georgia", 15, QFont.Bold))
        if self.is_dark_mode:
            title_label.setStyleSheet("""
                color: #ffffff;
                background-color: transparent;
                margin-bottom: 5px;
                padding: 5px 0px;
                font-family: Georgia;
                font-weight: bold;
            """)
        else:
            title_label.setStyleSheet("""
                color: #a87f4a;
                background-color: transparent;
                margin-bottom: 5px;
                padding: 5px 0px;
                font-family: Georgia;
                font-weight: bold;
            """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        left_panel.addLayout(title_layout)
        
        # Notes tree with decorative border
        self.notes_tree = QTreeWidget()
        self.notes_tree.setHeaderLabel("All Notes")
        self.notes_tree.itemClicked.connect(self._on_note_selected)
        self.notes_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.notes_tree.customContextMenuRequested.connect(self._on_tree_context_menu)
        self.notes_tree.setFont(QFont("Segoe UI", 11))
        left_panel.addWidget(self.notes_tree)
        
        # Left panel buttons with better styling
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        new_note_btn = QPushButton("✎ New Note")
        new_note_btn.setMinimumHeight(38)
        new_note_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        new_note_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: 1px solid #9d6f42;
                border-radius: 5px;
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
        new_note_btn.clicked.connect(self._on_new_note)
        
        delete_note_btn = QPushButton("🗑️ Delete")
        delete_note_btn.setMinimumHeight(38)
        delete_note_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        delete_note_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d16d62, stop:1 #b85a4f);
                color: white;
                border: 1px solid #8b4039;
                border-radius: 5px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #df7b71, stop:1 #c77062);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #b85a4f, stop:1 #8b4039);
            }
        """)
        delete_note_btn.clicked.connect(self._on_delete_note)
        
        button_layout.addWidget(new_note_btn, 1)
        button_layout.addWidget(delete_note_btn, 1)
        left_panel.addLayout(button_layout)
        
        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        left_widget.setMaximumWidth(320)
        left_widget.setMinimumWidth(250)
        
        # ===== RIGHT PANEL (EDITOR) =====
        right_panel = QVBoxLayout()
        right_panel.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar with formatting options
        toolbar = QToolBar("Formatting")
        toolbar.setIconSize(QSize(20, 20))
        toolbar.setMovable(False)
        
        # Title display
        self.note_title_label = QLabel("No note selected")
        self.note_title_label.setFont(QFont("Georgia", 18, QFont.Bold))
        if self.is_dark_mode:
            self.note_title_label.setStyleSheet("""
                color: #ffffff;
                background-color: transparent;
                margin: 15px 0px 10px 0px;
                padding: 5px 0px;
                font-family: Georgia;
                font-weight: bold;
            """)
        else:
            self.note_title_label.setStyleSheet("""
                color: #a87f4a;
                background-color: transparent;
                margin: 15px 0px 10px 0px;
                padding: 5px 0px;
                font-family: Georgia;
                font-weight: bold;
            """)
        right_panel.addWidget(self.note_title_label)
        
        self.addToolBar(toolbar)
        
        # Formatting toolbar - same styling for both light and dark modes
        toolbar.setStyleSheet("""
            QToolBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #f0e8dc, stop:1 #e2d5c3);
                border: 1px solid #d9cbbe;
                border-radius: 8px;
                padding: 10px;
                margin: 0px;
                spacing: 4px;
                min-height: 50px;
            }
            QToolBar QLabel {
                color: #a87f4a;
                font-weight: bold;
                margin: 0px 3px;
            }
            QToolBar QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #d4a574, stop:1 #b8895f);
                color: white;
                border: none;
                border-radius: 5px;
                padding: 6px 12px;
                font-weight: bold;
                min-height: 32px;
                max-height: 32px;
                min-width: 40px;
            }
            QToolBar QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #dab080, stop:1 #c0945b);
                border: none;
            }
            QToolBar QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #c89560, stop:1 #a8743f);
            }
            QToolBar QPushButton:checked {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #b8895f, stop:1 #9d6f42);
                border: 1px solid #7a5030;
            }
            QToolBar QComboBox {
                background-color: #fef9f3;
                color: #2c2c2c;
                border: 1.5px solid #c9bba8;
                border-radius: 4px;
                padding: 6px 8px;
                min-height: 32px;
                max-height: 32px;
                min-width: 60px;
                font-weight: 500;
            }
            QToolBar QComboBox:hover {
                border: 1.5px solid #d4a574;
                background-color: #fffbf7;
            }
            QToolBar QComboBox::drop-down {
                border: none;
                background-color: transparent;
            }
            QToolBar QComboBox QAbstractItemView {
                background-color: #fef9f3;
                color: #2c2c2c;
                selection-background-color: #e8dcc5;
                border: 1px solid #c9bba8;
            }
        """)
        
        # Bold button
        self.bold_btn = QPushButton("𝐁")
        self.bold_btn.setMaximumWidth(45)
        self.bold_btn.setMinimumHeight(32)
        self.bold_btn.setMaximumHeight(32)
        self.bold_btn.setCheckable(True)
        self.bold_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.bold_btn.setToolTip("Make text bold (Ctrl+B)")
        self.bold_btn.clicked.connect(self._on_bold)
        toolbar.addWidget(self.bold_btn)
        
        # Italic button
        self.italic_btn = QPushButton("𝘐")
        self.italic_btn.setMaximumWidth(45)
        self.italic_btn.setMinimumHeight(32)
        self.italic_btn.setMaximumHeight(32)
        self.italic_btn.setCheckable(True)
        self.italic_btn.setFont(QFont("Segoe UI", 12))
        self.italic_btn.setToolTip("Make text italic (Ctrl+I)")
        self.italic_btn.clicked.connect(self._on_italic)
        toolbar.addWidget(self.italic_btn)
        
        # Underline button
        self.underline_btn = QPushButton("𝐔")
        self.underline_btn.setMaximumWidth(45)
        self.underline_btn.setMinimumHeight(32)
        self.underline_btn.setMaximumHeight(32)
        self.underline_btn.setCheckable(True)
        self.underline_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.underline_btn.setToolTip("Underline text (Ctrl+U)")
        self.underline_btn.clicked.connect(self._on_underline)
        toolbar.addWidget(self.underline_btn)
        
        # Alignment buttons
        self.align_left_btn = QPushButton("⮜")
        self.align_left_btn.setMaximumWidth(45)
        self.align_left_btn.setMinimumHeight(32)
        self.align_left_btn.setToolTip("Align text left")
        self.align_left_btn.clicked.connect(self._on_align_left)
        toolbar.addWidget(self.align_left_btn)

        self.align_center_btn = QPushButton("↔")
        self.align_center_btn.setMaximumWidth(45)
        self.align_center_btn.setMinimumHeight(32)
        self.align_center_btn.setToolTip("Align text center")
        self.align_center_btn.clicked.connect(self._on_align_center)
        toolbar.addWidget(self.align_center_btn)

        self.align_right_btn = QPushButton("⮞")
        self.align_right_btn.setMaximumWidth(45)
        self.align_right_btn.setMinimumHeight(32)
        self.align_right_btn.setToolTip("Align text right")
        self.align_right_btn.clicked.connect(self._on_align_right)
        toolbar.addWidget(self.align_right_btn)

        toolbar.addSeparator()
        
        # Font size
        size_label = QLabel("  Size: ")
        # Keep the same dark text color for both themes since ribbon is golden
        size_label.setStyleSheet("color: #2c2c2c; font-weight: bold;")
        toolbar.addWidget(size_label)
        self.font_size_combo = QComboBox()
        self.font_size_combo.addItems(['8', '10', '12', '14', '16', '18', '20', '24', '28', '32'])
        self.font_size_combo.setCurrentText("12")
        self.font_size_combo.setMaximumWidth(75)
        self.font_size_combo.setMinimumHeight(32)
        self.font_size_combo.setMaximumHeight(32)
        # Apply consistent styling for both light and dark modes
        if self.is_dark_mode:
            self.font_size_combo.setStyleSheet("""
                QComboBox {
                    background-color: #fef9f3;
                    color: #2c2c2c;
                    border: 1px solid #c9bba8;
                    border-radius: 3px;
                    padding: 6px 8px;
                }
                QComboBox::drop-down {
                    border: none;
                    background-color: #fef9f3;
                }
                QComboBox QAbstractItemView {
                    background-color: #f5f5f5;
                    color: #2c2c2c;
                    selection-background-color: #d4a574;
                    border: 1px solid #c9bba8;
                }
            """)
        else:
            self.font_size_combo.setStyleSheet("""
                QComboBox {
                    background-color: #fef9f3;
                    color: #2c2c2c;
                    border: 1px solid #c9bba8;
                    border-radius: 3px;
                    padding: 6px 8px;
                }
                QComboBox::drop-down {
                    border: none;
                    background-color: #fef9f3;
                }
                QComboBox QAbstractItemView {
                    background-color: #f5f5f5;
                    color: #2c2c2c;
                    selection-background-color: #d4a574;
                    border: 1px solid #c9bba8;
                }
            """)
        self.font_size_combo.currentTextChanged.connect(self._on_font_size_changed)
        toolbar.addWidget(self.font_size_combo)
        
        toolbar.addSeparator()
        
        # Color button
        color_btn = QPushButton("🎨 Color")
        color_btn.setMaximumWidth(90)
        color_btn.setMinimumHeight(32)
        color_btn.setMaximumHeight(32)
        color_btn.setToolTip("Change text color")
        color_btn.clicked.connect(self._on_color_picker)
        toolbar.addWidget(color_btn)
        
        toolbar.addSeparator()
        
        # Link button
        link_btn = QPushButton("🔗 Link")
        link_btn.setMaximumWidth(85)
        link_btn.setMinimumHeight(32)
        link_btn.setMaximumHeight(32)
        link_btn.setToolTip("Create a link to another note")
        link_btn.clicked.connect(self._on_link_note)
        toolbar.addWidget(link_btn)
        
        # View Links button
        view_links_btn = QPushButton("📎 View Links")
        view_links_btn.setMaximumWidth(110)
        view_links_btn.setMinimumHeight(32)
        view_links_btn.setMaximumHeight(32)
        view_links_btn.setToolTip("Show all links in this note")
        view_links_btn.clicked.connect(self._on_view_current_note_links)
        toolbar.addWidget(view_links_btn)
        self.view_links_btn = view_links_btn
        
        # Find/Replace
        find_btn = QPushButton("🔍 Find")
        find_btn.setMaximumWidth(85)
        find_btn.setMinimumHeight(32)
        find_btn.setMaximumHeight(32)
        find_btn.setToolTip("Find and replace text")
        find_btn.clicked.connect(self._on_find_replace)
        toolbar.addWidget(find_btn)
        
        toolbar.addSeparator()
        
        # Table button
        table_btn = QPushButton("📋 Table")
        table_btn.setMaximumWidth(95)
        table_btn.setMinimumHeight(32)
        table_btn.setMaximumHeight(32)
        table_btn.setToolTip("Insert a table into the note")
        table_btn.clicked.connect(self._on_insert_table)
        toolbar.addWidget(table_btn)
        
        # Math symbols menu button
        math_btn = QPushButton("∑ Math")
        math_btn.setMaximumWidth(95)
        math_btn.setMinimumHeight(32)
        math_btn.setMaximumHeight(32)
        math_btn.setToolTip("Insert mathematical symbols and expressions")
        
        # Create context menu for math symbols
        math_menu = QMenu(self)
        math_symbols = {
            "Plus/Minus": "± ",
            "Multiply": "× ",
            "Divide": "÷ ",
            "Infinity": "∞ ",
            "Pi": "π ",
            "Sigma": "Σ ",
            "Square Root": "√ ",
            "Integral": "∫ ",
            "Summation": "∑ ",
            "Product": "∏ ",
            "Less/Equal": "≤ ",
            "Greater/Equal": "≥ ",
            "Not Equal": "≠ ",
            "Approximately": "≈ ",
            "Superscript 2": "² ",
            "Superscript 3": "³ ",
            "Fraction (1/2)": "½ ",
            "Fraction (1/4)": "¼ ",
            "Greek Alpha": "α ",
            "Greek Beta": "β ",
            "Greek Gamma": "γ ",
            "Greek Delta": "δ ",
            "Greek Theta": "θ ",
            "Greek Lambda": "λ ",
            "Greek Mu": "μ ",
            "Greek Sigma": "σ ",
            "Greek Omega": "ω ",
        }
        
        for label, symbol in math_symbols.items():
            action = math_menu.addAction(label)
            action.triggered.connect(lambda checked=False, s=symbol: self._insert_math_symbol(s))
        
        math_btn.setMenu(math_menu)
        toolbar.addWidget(math_btn)
        
        # Separator before help button
        toolbar.addSeparator()
        
        # Help button
        help_btn = QPushButton("❓ Help")
        help_btn.setMaximumWidth(85)
        help_btn.setMinimumHeight(32)
        help_btn.setMaximumHeight(32)
        help_btn.setToolTip("View comprehensive guide and feature documentation")
        help_btn.clicked.connect(self._on_help)
        toolbar.addWidget(help_btn)
        
        # Preferences button
        prefs_btn = QPushButton("⚙️ Prefs")
        prefs_btn.setMaximumWidth(95)
        prefs_btn.setMinimumHeight(32)
        prefs_btn.setMaximumHeight(32)
        prefs_btn.setToolTip("Open preferences and settings")
        prefs_btn.clicked.connect(self._on_preferences)
        toolbar.addWidget(prefs_btn)
        
        # Dark mode removed — no theme toggle displayed
        
        # Text editor with notebook styling
        self.text_editor = LinkTextEdit()
        self.text_editor.setPlaceholderText("👉 First, create a new note or open an existing one from the sidebar.\n\nAfter selecting a note, you can start typing here.\nAuto-saves every 5 seconds.\nSupports markdown with enabled markdown mode.")
        self.text_editor.textChanged.connect(self._on_text_changed)
        self.text_editor.link_clicked.connect(self._on_link_clicked)
        self.text_editor.setFont(QFont("Segoe UI", 12))
        self.text_editor.setEnabled(False)  # Disabled until user creates/opens a note
        right_panel.addWidget(self.text_editor)

        # Keyboard shortcuts for formatting
        try:
            QShortcut(QKeySequence("Ctrl+B"), self).activated.connect(self._shortcut_bold)
            QShortcut(QKeySequence("Ctrl+I"), self).activated.connect(self._shortcut_italic)
            QShortcut(QKeySequence("Ctrl+U"), self).activated.connect(self._shortcut_underline)
        except Exception:
            pass
        
        # Stats
        stats_layout = QHBoxLayout()
        self.stats_label = QLabel("No note selected")
        self.stats_label.setFont(QFont("Segoe UI", 10))
        if self.is_dark_mode:
            self.stats_label.setStyleSheet("""
                color: #ffffff;
                font-weight: 500;
                background-color: #2d2d2d;
                padding: 6px 12px;
                border-radius: 4px;
                border: 2px solid #505050;
            """)
        else:
            self.stats_label.setStyleSheet("""
                color: #a87f4a;
                font-weight: 500;
                background-color: #f5ead8;
                padding: 6px 12px;
                border-radius: 4px;
                border: 1px solid #d9cbbe;
            """)
        stats_layout.addWidget(self.stats_label)
        stats_layout.addStretch()
        right_panel.addLayout(stats_layout)
        
        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        
        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setCollapsible(0, False)
        
        main_layout.addWidget(splitter)
    
    def setup_signals(self):
        """Setup signal connections"""
        self.note_manager.note_created.connect(self._on_note_manager_changed)
        self.note_manager.note_updated.connect(self._on_note_manager_changed)
        self.note_manager.note_deleted.connect(self._on_note_manager_changed)
        self.note_manager.notes_list_changed.connect(self._on_notes_list_changed)
    
    def load_notes_tree(self):
        """Load all notes into the tree view"""
        self.notes_tree.clear()
        self.notes_map.clear()
        
        notes = self.note_manager.get_all_notes()
        for note_id, metadata in sorted(notes.items(), key=lambda x: x[1]["title"]):
            # Display title without checkmark initially
            item = QTreeWidgetItem([metadata["title"]])
            item.setData(0, Qt.UserRole, note_id)
            self.notes_tree.addTopLevelItem(item)
    
    def _update_tree_checkmarks(self):
        """Update tree items to show checkmark for selected note"""
        for i in range(self.notes_tree.topLevelItemCount()):
            item = self.notes_tree.topLevelItem(i)
            note_id = item.data(0, Qt.UserRole)
            
            # Get original title from note manager
            note_data = self.note_manager.get_note(note_id)
            if note_data:
                title = note_data["title"]
                if note_id == self.current_note_id:
                    # Add checkmark for selected note
                    item.setText(0, f"✓ {title}")
                else:
                    # Remove checkmark for non-selected notes
                    item.setText(0, title)
    
    def _on_note_selected(self, item, column=0):
        """Handle note selection from tree"""
        self.current_note_id = item.data(0, Qt.UserRole)
        
        if self.current_note_id:
            note_data = self.note_manager.get_note(self.current_note_id)
            if note_data:
                # Enable text editor when valid note is selected
                if not self.has_valid_note_open:
                    self.text_editor.setEnabled(True)
                    self.has_valid_note_open = True
                
                # Update checkmarks in tree
                self._update_tree_checkmarks()
                
                # Block text changed signal temporarily
                self.text_editor.blockSignals(True)
                
                # Get content and display as plain text
                content = note_data.get("content", "")
                
                # Extract plain text from any stored HTML if present
                if content.strip().startswith(('<', '&lt;')) or '<!DOCTYPE' in content:
                    # Content is HTML, extract plain text
                    temp_editor = QTextEdit()
                    temp_editor.setHtml(content)
                    plain_text = temp_editor.toPlainText()
                else:
                    plain_text = content
                
                # Display as plain text
                self.text_editor.setPlainText(plain_text)
                self.text_editor.blockSignals(False)
                
                # Update title label
                self.note_title_label.setText(f"✎ {note_data['title']}")
                
                # Update auto-save
                self.auto_save.set_current_note(self.current_note_id)
                
                # Update stats
                self._update_stats()
                self.stats_label.setText(f"Modified: {note_data.get('modified_at', 'N/A')[:10]}")

    
    def _on_new_note(self):
        """Handle new note creation"""
        dialog = NewNoteDialog(self)
        if dialog.exec_() == NewNoteDialog.Accepted:
            title = dialog.get_title()
            tags = dialog.get_tags()
            
            if title:
                note_id = self.note_manager.create_note(title, "", tags)
                self.load_notes_tree()
                # Select the new note
                for i in range(self.notes_tree.topLevelItemCount()):
                    item = self.notes_tree.topLevelItem(i)
                    if item.data(0, Qt.UserRole) == note_id:
                        self.notes_tree.setCurrentItem(item)
                        self._on_note_selected(item)
            else:
                QMessageBox.warning(self, "Invalid Input", "Please enter a note title")
    
    def _on_delete_note(self):
        """Handle note deletion"""
        if self.current_note_id:
            reply = QMessageBox.question(
                self, "Delete Note",
                f"Are you sure you want to delete this note?\n(This cannot be undone)",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.note_manager.delete_note(self.current_note_id)
                self.current_note_id = None
                self.text_editor.clear()
                self.load_notes_tree()
        else:
            QMessageBox.information(self, "No Selection", "Please select a note to delete")
    
    def _on_text_changed(self):
        """Handle text editor changes"""
        if self.current_note_id:
            # Always save plain text, never save rendered HTML
            # This ensures content is stored in original form and can be rendered differently
            plain_text = self.text_editor.toPlainText()
            
            # Store plain text directly - rendering will be done on load based on markdown setting
            self.auto_save.mark_dirty(self.current_note_id, plain_text)
            self._update_stats()
            self.auto_save_label.setText("⏱ Auto-save: Pending...")
            self.auto_save_label.setStyleSheet("color: #f39c12;")
    
    def _update_stats(self):
        """Update word and character count"""
        text = self.text_editor.toPlainText()
        words = len(text.split()) if text.strip() else 0
        chars = len(text)
        self.word_count_label.setText(f"Words: {words} | Characters: {chars}")
    
    def _on_auto_save(self, note_id, content):
        """Handle auto-save"""
        self.note_manager.update_note(note_id, content)
        self.auto_save_label.setText("✓ Auto-save: Saved")
        self.auto_save_label.setStyleSheet("color: #2ecc71;")
    
    def _on_bold(self):
        """Toggle bold formatting"""
        fmt = QTextCharFormat()
        fmt.setFontWeight(700 if self.bold_btn.isChecked() else 400)
        self.text_editor.mergeCurrentCharFormat(fmt)
    
    def _on_italic(self):
        """Toggle italic formatting"""
        fmt = QTextCharFormat()
        fmt.setFontItalic(self.italic_btn.isChecked())
        self.text_editor.mergeCurrentCharFormat(fmt)
    
    def _on_underline(self):
        """Toggle underline formatting"""
        fmt = QTextCharFormat()
        fmt.setFontUnderline(self.underline_btn.isChecked())
        self.text_editor.mergeCurrentCharFormat(fmt)
    
    def _on_font_size_changed(self, size_str):
        """Handle font size change"""
        try:
            size = int(size_str)
            fmt = QTextCharFormat()
            fmt.setFontPointSize(size)
            self.text_editor.mergeCurrentCharFormat(fmt)
        except ValueError:
            pass
    
    def _on_color_picker(self):
        """Open color picker"""
        color = QColorDialog.getColor(Qt.black, self, "Choose Text Color")
        if color.isValid():
            fmt = QTextCharFormat()
            fmt.setForeground(color)
            self.text_editor.mergeCurrentCharFormat(fmt)
    
    def _insert_math_symbol(self, symbol):
        """Insert a mathematical symbol into the text editor"""
        cursor = self.text_editor.textCursor()
        cursor.insertText(symbol)
        self.text_editor.setTextCursor(cursor)
        self._on_text_changed()

    def _on_align_left(self):
        """Align current paragraph left"""
        try:
            self.text_editor.setAlignment(Qt.AlignLeft)
        except Exception:
            pass

    def _on_align_center(self):
        """Align current paragraph center"""
        try:
            self.text_editor.setAlignment(Qt.AlignHCenter)
        except Exception:
            pass

    def _on_align_right(self):
        """Align current paragraph right"""
        try:
            self.text_editor.setAlignment(Qt.AlignRight)
        except Exception:
            pass

    def _shortcut_bold(self):
        """Toggle bold via shortcut"""
        try:
            # Toggle button state to keep UI in sync
            self.bold_btn.toggle()
            self._on_bold()
        except Exception:
            pass

    def _shortcut_italic(self):
        """Toggle italic via shortcut"""
        try:
            self.italic_btn.toggle()
            self._on_italic()
        except Exception:
            pass

    def _shortcut_underline(self):
        """Toggle underline via shortcut"""
        try:
            self.underline_btn.toggle()
            self._on_underline()
        except Exception:
            pass
    
    def _on_link_note(self):
        """Handle note linking"""
        if not self.current_note_id:
            QMessageBox.information(self, "No Selection", "Please select a note first")
            return
        
        notes_data = self.note_manager.get_all_notes()
        if len(notes_data) < 2:
            QMessageBox.information(self, "Not Enough Notes", "You need at least 2 notes to create links")
            return
        
        dialog = LinkNoteDialog(self.current_note_id, notes_data, self)
        if dialog.exec_() == LinkNoteDialog.Accepted:
            target_id = dialog.get_selected_note_id()
            mode = dialog.get_mode() if hasattr(dialog, 'get_mode') else 'Reference'
            if target_id:
                target_title = self.note_manager.get_note_title(target_id)
                if mode == 'Embed as Sub-note':
                    self.link_manager.create_subnote(self.current_note_id, target_id)
                    QMessageBox.information(self, "Sub-note Embedded", "Sub-note embedded successfully!")
                else:
                    self.link_manager.create_link(self.current_note_id, target_id)
                    # Insert clickable link into text editor
                    cursor = self.text_editor.textCursor()
                    cursor.movePosition(QTextCursor.End)
                    
                    # Create link format
                    link_format = QTextCharFormat()
                    link_format.setAnchor(True)
                    link_format.setAnchorHref(f"note://{target_id}")
                    link_format.setForeground(QColor("#d4a574"))
                    link_format.setFontUnderline(True)
                    
                    cursor.insertText(f"🔗 {target_title}", link_format)
                    cursor.insertText("\n")
                    
                    self.text_editor.setTextCursor(cursor)
                    self._on_text_changed()
                    
                    QMessageBox.information(self, "Link Created", f"Link to '{target_title}' inserted into note!")
    
    def _on_find_replace(self):
        """Handle find and replace"""
        dialog = FindAndReplaceDialog(self)
        if dialog.exec_() == FindAndReplaceDialog.Accepted:
            find_text = dialog.get_find_text()
            replace_text = dialog.get_replace_text()
            
            if find_text:
                doc = self.text_editor.document()
                cursor = QTextCursor(doc)
                
                count = 0
                while True:
                    cursor = doc.find(find_text, cursor)
                    if cursor.isNull():
                        break
                    count += 1
                
                if hasattr(dialog, 'replace_all') and dialog.replace_all:
                    cursor = QTextCursor(doc)
                    while True:
                        cursor = doc.find(find_text, cursor)
                        if cursor.isNull():
                            break
                        cursor.insertText(replace_text)
                    
                    self._on_text_changed()
                    QMessageBox.information(self, "Replace Complete", f"Replaced {count} occurrence(s)")
                else:
                    QMessageBox.information(self, "Find Complete", f"Found {count} occurrence(s)")
    
    def _on_tree_context_menu(self, position):
        """Handle right-click context menu on tree"""
        item = self.notes_tree.itemAt(position)
        if not item:
            return
        
        menu = QMenu()
        rename_action = menu.addAction("Rename")
        view_action = menu.addAction("View Links")
        delete_action = menu.addAction("Delete")
        
        action = menu.exec_(self.notes_tree.mapToGlobal(position))
        
        if action == rename_action:
            self._rename_note(item)
        elif action == view_action:
            self._view_links(item)
        elif action == delete_action:
            self._on_delete_note()
    
    def _rename_note(self, item):
        """Rename a note"""
        note_id = item.data(0, Qt.UserRole)
        current_title = item.text(0)
        
        dialog = RenameNoteDialog(current_title, self)
        if dialog.exec_() == RenameNoteDialog.Accepted:
            new_title = dialog.get_new_title()
            if new_title:
                self.note_manager.rename_note(note_id, new_title)
                self.load_notes_tree()
    
    def _view_links(self, item):
        """View links for a note"""
        note_id = item.data(0, Qt.UserRole)
        links = self.link_manager.get_links(note_id)
        backlinks = self.link_manager.get_backlinks(note_id)
        
        message = "Links from this note:\n"
        if links:
            for link_id in links:
                link_title = self.note_manager.get_note_title(link_id)
                message += f"  → {link_title}\n"
        else:
            message += "  (none)\n"
        
        message += "\nLinks to this note:\n"
        if backlinks:
            for backlink_id in backlinks:
                backlink_title = self.note_manager.get_note_title(backlink_id)
                message += f"  ← {backlink_title}\n"
        else:
            message += "  (none)\n"
        
        QMessageBox.information(self, "Note Links", message)
    
    def _on_link_clicked(self, note_id):
        """Handle link click in text editor"""
        # Find and select the linked note
        for i in range(self.notes_tree.topLevelItemCount()):
            item = self.notes_tree.topLevelItem(i)
            if item.data(0, Qt.UserRole) == note_id:
                self.notes_tree.setCurrentItem(item)
                self._on_note_selected(item)
                return
        
        QMessageBox.warning(self, "Link Not Found", "The linked note could not be found.")
    
    def _on_view_current_note_links(self):
        """View links for the current note"""
        if not self.current_note_id:
            QMessageBox.information(self, "No Selection", "Please select a note first")
            return
        
        links = self.link_manager.get_links(self.current_note_id)
        backlinks = self.link_manager.get_backlinks(self.current_note_id)
        
        message = "📌 Links from this note:\n"
        if links:
            for link_id in links:
                link_title = self.note_manager.get_note_title(link_id)
                message += f"  → {link_title}\n"
        else:
            message += "  (none)\n"
        
        message += "\n📌 Links to this note (Backlinks):\n"
        if backlinks:
            for backlink_id in backlinks:
                backlink_title = self.note_manager.get_note_title(backlink_id)
                message += f"  ← {backlink_title}\n"
        else:
            message += "  (none)\n"
        
        QMessageBox.information(self, "Note Links (" + self.note_manager.get_note_title(self.current_note_id) + ")", message)
    
    def _on_note_manager_changed(self):
        """Handle note manager changes"""
        pass
    
    def _on_notes_list_changed(self):
        """Handle notes list changes"""
        self.load_notes_tree()
    
    
    def _on_insert_table(self):
        """Insert a table into the note"""
        # Show table size dialog
        dialog = TableSizeDialog(self)
        if dialog.exec_() == TableSizeDialog.Accepted:
            rows, cols = dialog.get_table_size()
            table_html = self.table_generator.create_table(rows=rows, cols=cols)
            cursor = self.text_editor.textCursor()
            cursor.insertHtml(table_html)
            QMessageBox.information(self, "Table Inserted", f"Table ({rows}x{cols}) created! Click on cells to edit.")
            self._on_text_changed()
    
    def _on_help(self):
        """Show help dialog with feature documentation"""
        help_dialog = HelpDialog(self)
        help_dialog.exec_()
    
    def _on_preferences(self):
        """Show preferences dialog"""
        prefs_dialog = PreferencesDialog(self.settings, self)
        if prefs_dialog.exec_() == PreferencesDialog.Accepted:
            # Reload notes if data path changed
            self.load_notes_tree()
    
    def _show_startup_dialog(self):
        """Load existing notes on startup - no auto-creation"""
        try:
            all_notes = self.note_manager.get_all_notes()
            
            # Ensure all_notes is a list
            if not isinstance(all_notes, list):
                all_notes = []
            
            # If notes exist, auto-load first one
            if all_notes and len(all_notes) > 0:
                first_note_id = all_notes[0]['id']
                for i in range(self.notes_tree.topLevelItemCount()):
                    item = self.notes_tree.topLevelItem(i)
                    if item.data(0, Qt.UserRole) == first_note_id:
                        self.notes_tree.setCurrentItem(item)
                        self._on_note_selected(item)
                        break
            # If no notes exist, don't create one - let user manually create via "New Note" button
        except Exception as e:
            pass  # Silently ignore errors on startup
    
    def _create_startup_note(self):
        """Create a new note from startup dialog"""
        dialog = NewNoteDialog(self)
        if dialog.exec_() == NewNoteDialog.Accepted:
            title = dialog.get_title()
            tags = dialog.get_tags()
            
            if title:
                note_id = self.note_manager.create_note(title, "", tags)
                self.load_notes_tree()
                # Select the newly created note
                for i in range(self.notes_tree.topLevelItemCount()):
                    item = self.notes_tree.topLevelItem(i)
                    if item.data(0, Qt.UserRole) == note_id:
                        self.notes_tree.setCurrentItem(item)
                        self._on_note_selected(item)
                        break
            else:
                QMessageBox.warning(self, "Invalid Input", "Please enter a note title")
                # Show startup dialog again if no title entered
                self._show_startup_dialog()
    def closeEvent(self, event):
        """Handle application close"""
        self.auto_save.force_save()
        event.accept()
