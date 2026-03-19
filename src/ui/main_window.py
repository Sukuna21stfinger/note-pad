"""
Main application window with notebook-style interface
"""

import os

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QTreeWidget, QTreeWidgetItem, QTextEdit, QPushButton, QToolBar,
    QComboBox, QSpinBox, QColorDialog, QMessageBox, QStatusBar,
    QLabel, QLineEdit, QMenu, QScrollArea, QFrame, QCheckBox, QFileDialog,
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
    checkbox_toggled = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)

    def _toggle_checkbox_at_cursor(self, cursor):
        """Toggle checkbox marker at the beginning of a checklist line."""
        block = cursor.block()
        if not block.isValid():
            return False

        block_text = block.text()
        if not (block_text.startswith("☐ ") or block_text.startswith("✅ ")):
            return False

        # Only toggle when click occurs on/near the checkbox marker.
        char_offset = cursor.position() - block.position()
        if char_offset > 1:
            return False

        block_cursor = QTextCursor(block)
        block_cursor.movePosition(QTextCursor.StartOfBlock)
        block_cursor.movePosition(QTextCursor.Right, QTextCursor.KeepAnchor, 1)
        marker = block_cursor.selectedText()
        if marker == "☐":
            block_cursor.insertText("✅")
            self.checkbox_toggled.emit()
            return True
        if marker == "✅":
            block_cursor.insertText("☐")
            self.checkbox_toggled.emit()
            return True

        return False
    
    def mousePressEvent(self, e):
        """Handle mouse press to detect link clicks"""
        if e.button() == Qt.LeftButton:
            cursor = self.cursorForPosition(e.pos())

            if self._toggle_checkbox_at_cursor(cursor):
                return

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
        # Load theme preference from settings
        self.is_dark_mode = self.settings.is_dark_mode()
        self.has_valid_note_open = False  # Track if user has created/opened a note
        self.shortcuts_initialized = False
        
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
    
    def _setup_status_bar(self):
        """Setup status bar with word count and auto-save indicators"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.word_count_label = QLabel("Words: 0 | Characters: 0")
        self.word_count_label.setFont(QFont("Segoe UI", 10))
        self.status_bar.addPermanentWidget(self.word_count_label)

        self.auto_save_label = QLabel()
        self.auto_save_label.setFont(QFont("Segoe UI", 10))
        self.status_bar.addWidget(self.auto_save_label)

        self._auto_save_state = "ready"
        self._apply_status_bar_theme()

    def _apply_status_bar_theme(self):
        """Apply status bar colors for the current theme."""
        tokens = self._get_theme_tokens()
        self.status_bar.setStyleSheet(f"""
            QStatusBar {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {tokens['status_bg_top']}, stop:1 {tokens['status_bg_bottom']});
                color: {tokens['status_text']};
                border-top: 1px solid {tokens['status_border']};
                padding: 3px;
            }}
        """)
        self.word_count_label.setStyleSheet(f"""
            color: {tokens['word_count']};
            font-weight: 600;
            padding: 0px 10px;
        """)
        self._set_auto_save_state(self._auto_save_state)

    def _set_auto_save_state(self, state):
        """Apply auto-save label text and color."""
        if not hasattr(self, "auto_save_label"):
            return

        tokens = self._get_theme_tokens()
        self._auto_save_state = state

        labels = {
            "ready": "\u2713 Auto-save: Ready",
            "pending": "\u23F1 Auto-save: Pending...",
            "saved": "\u2713 Auto-save: Saved",
            "error": "\u26A0 Auto-save: Error",
        }
        colors = {
            "ready": tokens["auto_ready"],
            "pending": tokens["auto_pending"],
            "saved": tokens["auto_saved"],
            "error": tokens["auto_error"],
        }

        self.auto_save_label.setText(labels.get(state, labels["ready"]))
        self.auto_save_label.setStyleSheet(f"""
            color: {colors.get(state, tokens['auto_ready'])};
            font-weight: bold;
            padding: 0px 10px;
        """)

    def _setup_styles(self):
        """Setup application-wide styles using centralized theme tokens."""
        tokens = self._get_theme_tokens()

        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(tokens["window_bottom"]))
        palette.setColor(QPalette.Base, QColor(tokens["editor_bg"]))
        palette.setColor(QPalette.AlternateBase, QColor(tokens["panel_bg"]))
        palette.setColor(QPalette.Text, QColor(tokens["text"]))
        palette.setColor(QPalette.WindowText, QColor(tokens["text"]))
        palette.setColor(QPalette.Button, QColor(tokens["panel_bg"]))
        palette.setColor(QPalette.ButtonText, QColor(tokens["text"]))
        palette.setColor(QPalette.Highlight, QColor(tokens["accent"]))
        self.setPalette(palette)

        self.setStyleSheet(self._build_main_stylesheet(tokens))

    def _get_theme_tokens(self):
        """Return visual tokens for the active theme."""
        if self.is_dark_mode:
            return {
                "window_top": "#1c1f24",
                "window_bottom": "#21262d",
                "central_bg": "#1e2229",
                "panel_bg": "#252b33",
                "panel_border": "#3a434f",
                "text": "#d7dbe2",
                "muted_text": "#9aa3af",
                "accent": "#9f7e58",
                "accent_hover": "#b08d63",
                "accent_pressed": "#8b6d4d",
                "toolbar_bg_top": "#232a33",
                "toolbar_bg_bottom": "#1f252e",
                "toolbar_border": "#394451",
                "toolbar_label": "#c9b08f",
                "input_bg": "#2a313b",
                "input_border": "#404b58",
                "input_hover": "#556375",
                "tree_hover": "#303946",
                "tree_selected_top": "#3b342c",
                "tree_selected_bottom": "#312b24",
                "editor_bg": "#262d37",
                "editor_border": "#3d4756",
                "status_bg_top": "#232a33",
                "status_bg_bottom": "#1d232c",
                "status_border": "#394450",
                "status_text": "#d6dbe3",
                "word_count": "#c7ad8a",
                "title_text": "#d9c1a0",
                "stats_bg": "#2a313b",
                "stats_border": "#404b58",
                "stats_text": "#ced5de",
                "menu_bg": "#2a313b",
                "menu_border": "#404b58",
                "menu_selected": "#36404d",
                "scroll_track": "#232a33",
                "scroll_handle": "#556273",
                "scroll_handle_hover": "#68788d",
                "auto_ready": "#6fbf90",
                "auto_pending": "#d0ad69",
                "auto_saved": "#6fbf90",
                "auto_error": "#c47a72",
            }

        return {
            "window_top": "#fbf8f2",
            "window_bottom": "#eee4d5",
            "central_bg": "#f8f2e8",
            "panel_bg": "#fffaf2",
            "panel_border": "#dbc7aa",
            "text": "#2f2a24",
            "muted_text": "#6f5f4b",
            "accent": "#c18a53",
            "accent_hover": "#ce9a66",
            "accent_pressed": "#ab7443",
            "toolbar_bg_top": "#f2e5d2",
            "toolbar_bg_bottom": "#e2d1bb",
            "toolbar_border": "#cdb89c",
            "toolbar_label": "#765433",
            "input_bg": "#fff9f0",
            "input_border": "#cdb79f",
            "input_hover": "#c18a53",
            "tree_hover": "#f5e6d1",
            "tree_selected_top": "#ead5b5",
            "tree_selected_bottom": "#dfc39b",
            "editor_bg": "#fffdfa",
            "editor_border": "#dac7ab",
            "status_bg_top": "#f1e6d8",
            "status_bg_bottom": "#e6d8c8",
            "status_border": "#d1bba0",
            "status_text": "#2f2a24",
            "word_count": "#9a6837",
            "title_text": "#9a6837",
            "stats_bg": "#f7e8d2",
            "stats_border": "#dbc7aa",
            "stats_text": "#8d6034",
            "menu_bg": "#fff8ee",
            "menu_border": "#d8c2a4",
            "menu_selected": "#ead6b8",
            "scroll_track": "#efe2cd",
            "scroll_handle": "#c49a69",
            "scroll_handle_hover": "#ad8150",
            "auto_ready": "#2f9d5a",
            "auto_pending": "#d8942f",
            "auto_saved": "#2f9d5a",
            "auto_error": "#b84e45",
        }

    def _build_main_stylesheet(self, t):
        """Build main window stylesheet from theme tokens."""
        return f"""
            QMainWindow {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['window_top']}, stop:1 {t['window_bottom']});
            }}
            QWidget#MainCentralWidget {{
                background-color: {t['central_bg']};
            }}
            QWidget#LeftPanelContainer, QWidget#RightPanelContainer {{
                background: transparent;
            }}
            QLabel {{
                color: {t['text']};
                background: transparent;
            }}
            QLabel#SidebarTitleLabel, QLabel#NoteTitleLabel {{
                color: {t['title_text']};
                background-color: transparent;
                font-family: Georgia;
                font-weight: bold;
            }}
            QLabel#ToolbarContextLabel {{
                color: {t['toolbar_label']};
                font-weight: 700;
            }}
            QLabel#StatsLabel {{
                color: {t['stats_text']};
                font-weight: 600;
                background-color: {t['stats_bg']};
                padding: 6px 12px;
                border-radius: 6px;
                border: 1px solid {t['stats_border']};
            }}
            QTreeWidget {{
                background-color: {t['panel_bg']};
                color: {t['text']};
                border: 1px solid {t['panel_border']};
                border-radius: 8px;
                padding: 8px;
                outline: none;
                font-size: 11px;
                show-decoration-selected: 1;
                font-weight: 500;
            }}
            QHeaderView::section {{
                background-color: transparent;
                color: {t['muted_text']};
                border: none;
                padding: 0px 0px 6px 0px;
                font-weight: 600;
            }}
            QTreeWidget::item {{
                padding: 6px;
                border-radius: 4px;
                background: transparent;
            }}
            QTreeWidget::item:selected {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['tree_selected_top']}, stop:1 {t['tree_selected_bottom']});
                color: {t['text']};
                border: 1px solid {t['accent']};
                font-weight: 600;
                border-radius: 4px;
            }}
            QTreeWidget::item:selected:focus {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['tree_selected_top']}, stop:1 {t['tree_selected_bottom']});
            }}
            QTreeWidget::item:hover {{
                background-color: {t['tree_hover']};
                border-radius: 4px;
            }}
            QTextEdit {{
                background-color: {t['editor_bg']};
                color: {t['text']};
                border: 1px solid {t['editor_border']};
                border-radius: 8px;
                padding: 14px;
                font-family: 'Segoe UI';
                font-size: 12px;
                margin: 4px 0px;
            }}
            QTextEdit:focus {{
                border: 1px solid {t['accent']};
            }}
            QPushButton {{
                background-color: {t['panel_bg']};
                color: {t['text']};
                border: 1px solid {t['panel_border']};
                border-radius: 6px;
                padding: 8px 14px;
                font-weight: 600;
                font-size: 11px;
                min-height: 32px;
                max-height: 32px;
            }}
            QPushButton:hover {{
                border: 1px solid {t['input_hover']};
            }}
            QPushButton:pressed {{
                background-color: {t['input_bg']};
            }}
            QPushButton:disabled {{
                color: {t['muted_text']};
                border-color: {t['panel_border']};
            }}
            QToolBar {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['toolbar_bg_top']}, stop:1 {t['toolbar_bg_bottom']});
                border: 1px solid {t['toolbar_border']};
                border-radius: 9px;
                padding: 6px;
                margin: 2px 5px 0px 5px;
                spacing: 5px;
                min-height: 48px;
            }}
            QToolBar::separator {{
                background-color: {t['toolbar_border']};
                width: 1px;
                margin: 6px 4px;
            }}
            QToolBar QLabel {{
                color: {t['toolbar_label']};
                font-weight: 700;
                background: transparent;
            }}
            QToolBar QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['accent_hover']}, stop:1 {t['accent']});
                color: #ffffff;
                border: 1px solid {t['accent_pressed']};
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: 700;
                min-height: 32px;
                max-height: 32px;
            }}
            QToolBar QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['accent_hover']}, stop:1 {t['accent_hover']});
            }}
            QToolBar QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['accent_pressed']}, stop:1 {t['accent_pressed']});
            }}
            QToolBar QPushButton:checked {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 {t['accent_pressed']}, stop:1 {t['accent_pressed']});
            }}
            QComboBox {{
                background-color: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['input_border']};
                border-radius: 5px;
                padding: 6px 8px;
                font-size: 11px;
                font-weight: 500;
            }}
            QComboBox:hover {{
                border: 1px solid {t['input_hover']};
            }}
            QComboBox::drop-down {{
                border: none;
                background: transparent;
            }}
            QComboBox QAbstractItemView {{
                background-color: {t['panel_bg']};
                color: {t['text']};
                selection-background-color: {t['menu_selected']};
                border: 1px solid {t['input_border']};
            }}
            QToolBar QComboBox {{
                min-height: 32px;
                max-height: 32px;
                min-width: 60px;
            }}
            QLineEdit {{
                background-color: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['input_border']};
                border-radius: 5px;
                padding: 7px 10px;
                font-size: 11px;
                selection-background-color: {t['accent']};
            }}
            QLineEdit:focus {{
                border: 1px solid {t['accent']};
            }}
            QSpinBox {{
                background-color: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['input_border']};
                border-radius: 4px;
                padding: 4px;
                font-size: 11px;
            }}
            QSpinBox:focus {{
                border: 1px solid {t['accent']};
            }}
            QMenu {{
                background-color: {t['menu_bg']};
                color: {t['text']};
                border: 1px solid {t['menu_border']};
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {t['menu_selected']};
            }}
            QMessageBox {{
                background-color: {t['panel_bg']};
                color: {t['text']};
            }}
            QMessageBox QLabel {{
                color: {t['text']};
                background: transparent;
            }}
            QMessageBox QPushButton {{
                background-color: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['input_border']};
                border-radius: 6px;
                min-width: 80px;
                padding: 6px 12px;
                font-weight: 600;
            }}
            QMessageBox QPushButton:hover {{
                border: 1px solid {t['input_hover']};
            }}
            QMessageBox QPushButton:pressed {{
                background-color: {t['panel_bg']};
            }}
            QInputDialog, QColorDialog {{
                background-color: {t['panel_bg']};
                color: {t['text']};
            }}
            QInputDialog QLabel, QColorDialog QLabel {{
                color: {t['text']};
                background: transparent;
            }}
            QInputDialog QLineEdit,
            QInputDialog QComboBox,
            QColorDialog QLineEdit,
            QColorDialog QSpinBox {{
                background-color: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['input_border']};
                border-radius: 5px;
                padding: 4px 8px;
            }}
            QInputDialog QLineEdit:focus,
            QInputDialog QComboBox:focus,
            QColorDialog QLineEdit:focus,
            QColorDialog QSpinBox:focus {{
                border: 1px solid {t['accent']};
            }}
            QInputDialog QPushButton, QColorDialog QPushButton {{
                background-color: {t['input_bg']};
                color: {t['text']};
                border: 1px solid {t['input_border']};
                border-radius: 6px;
                min-width: 80px;
                padding: 6px 12px;
                font-weight: 600;
            }}
            QInputDialog QPushButton:hover, QColorDialog QPushButton:hover {{
                border: 1px solid {t['input_hover']};
            }}
            QInputDialog QPushButton:pressed, QColorDialog QPushButton:pressed {{
                background-color: {t['panel_bg']};
            }}
            QScrollBar:vertical {{
                background-color: {t['scroll_track']};
                width: 11px;
                border: none;
            }}
            QScrollBar::handle:vertical {{
                background-color: {t['scroll_handle']};
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {t['scroll_handle_hover']};
            }}
            QScrollBar:horizontal {{
                background-color: {t['scroll_track']};
                height: 11px;
                border: none;
            }}
            QScrollBar::handle:horizontal {{
                background-color: {t['scroll_handle']};
                border-radius: 5px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background-color: {t['scroll_handle_hover']};
            }}
        """

    def _setup_light_theme(self):
        """Backward-compatible wrapper for legacy theme setup."""
        self.is_dark_mode = False
        self._setup_styles()

    def _setup_dark_theme(self):
        """Backward-compatible wrapper for legacy theme setup."""
        self.is_dark_mode = True
        self._setup_styles()

    def init_ui(self):
        """Initialize user interface with notebook design"""
        # Central widget
        central_widget = QWidget()
        central_widget.setObjectName("MainCentralWidget")
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)
        
        # ===== LEFT SIDEBAR =====
        left_panel = QVBoxLayout()
        
        # Title with icon
        title_layout = QHBoxLayout()
        title_label = QLabel("📚 MY NOTES")
        title_label.setFont(QFont("Georgia", 15, QFont.Bold))
        title_label.setObjectName("SidebarTitleLabel")
        self.sidebar_title_label = title_label
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        left_panel.addLayout(title_layout)
        
        self.sidebar_search = QLineEdit()
        self.sidebar_search.setPlaceholderText("Search notes...")
        self.sidebar_search.textChanged.connect(self._on_sidebar_search_changed)
        left_panel.addWidget(self.sidebar_search)
        
        # Notes tree with decorative border
        self.notes_tree = QTreeWidget()
        self.notes_tree.setObjectName("NotesTree")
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
        left_widget.setObjectName("LeftPanelContainer")
        left_widget.setLayout(left_panel)
        left_widget.setMaximumWidth(320)
        left_widget.setMinimumWidth(250)
        
        # ===== RIGHT PANEL (EDITOR) =====
        right_panel = QVBoxLayout()
        right_panel.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar row 1: formatting
        self.formatting_toolbar = QToolBar("Formatting")
        self.formatting_toolbar.setIconSize(QSize(20, 20))
        self.formatting_toolbar.setMovable(False)

        # Toolbar row 2: new features
        self.features_toolbar = QToolBar("Features")
        self.features_toolbar.setIconSize(QSize(20, 20))
        self.features_toolbar.setMovable(False)
        toolbar = self.formatting_toolbar
        toolbar2 = self.features_toolbar
        
        # Title display
        self.note_title_label = QLabel("No note selected")
        self.note_title_label.setFont(QFont("Georgia", 18, QFont.Bold))
        self.note_title_label.setObjectName("NoteTitleLabel")
        right_panel.addWidget(self.note_title_label)
        
        self.addToolBar(toolbar)
        self.addToolBarBreak()
        self.addToolBar(toolbar2)
        
        # Toolbar styles are applied by the global tokenized stylesheet.

        # ── Toolbar 2: new feature buttons ──
        self.features_label = QLabel("  Features: ")
        self.features_label.setObjectName("ToolbarContextLabel")
        toolbar2.addWidget(self.features_label)

        highlight_btn2 = QPushButton("🎨 Highlight")
        highlight_btn2.setMinimumHeight(32)
        highlight_btn2.setMaximumHeight(32)
        highlight_btn2.setToolTip("Highlight selected text with a background color")
        highlight_btn2.clicked.connect(self._on_highlight_text)
        toolbar2.addWidget(highlight_btn2)

        checklist_btn2 = QPushButton("☑ Checklist")
        checklist_btn2.setMinimumHeight(32)
        checklist_btn2.setMaximumHeight(32)
        checklist_btn2.setToolTip("Insert a checklist item (Ctrl+Shift+L)")
        checklist_btn2.clicked.connect(self._on_insert_checklist_item)
        toolbar2.addWidget(checklist_btn2)

        self.pin_btn = QPushButton("📌 Pin")
        self.pin_btn.setMinimumHeight(32)
        self.pin_btn.setMaximumHeight(32)
        self.pin_btn.setToolTip("Pin/unpin current note to top of sidebar")
        self.pin_btn.clicked.connect(self._on_toggle_current_note_pin)
        toolbar2.addWidget(self.pin_btn)

        export_btn2 = QPushButton("📤 Export")
        export_btn2.setMinimumHeight(32)
        export_btn2.setMaximumHeight(32)
        export_btn2.setToolTip("Export current note as .txt or .html")
        export_btn2.clicked.connect(self._on_export_note)
        toolbar2.addWidget(export_btn2)

        self.theme_toggle_btn = QPushButton("🌙 Dark Mode" if not self.is_dark_mode else "☀ Light Mode")
        self.theme_toggle_btn.setMinimumHeight(32)
        self.theme_toggle_btn.setMaximumHeight(32)
        self.theme_toggle_btn.setToolTip("Toggle dark/light theme")
        self.theme_toggle_btn.clicked.connect(self._on_toggle_theme)
        toolbar2.addWidget(self.theme_toggle_btn)

        toolbar2.addSeparator()

        prefs_btn2 = QPushButton("⚙️ Prefs")
        prefs_btn2.setMinimumHeight(32)
        prefs_btn2.setMaximumHeight(32)
        prefs_btn2.setToolTip("Open preferences and settings")
        prefs_btn2.clicked.connect(self._on_preferences)
        toolbar2.addWidget(prefs_btn2)

        help_btn2 = QPushButton("❓ Help")
        help_btn2.setMinimumHeight(32)
        help_btn2.setMaximumHeight(32)
        help_btn2.setToolTip("View comprehensive guide and feature documentation")
        help_btn2.clicked.connect(self._on_help)
        toolbar2.addWidget(help_btn2)

        # ── Toolbar 1: formatting buttons ──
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
        self.size_label = QLabel("  Size: ")
        self.size_label.setObjectName("ToolbarContextLabel")
        toolbar.addWidget(self.size_label)
        self.font_size_combo = QComboBox()
        self.font_size_combo.addItems(['8', '10', '12', '14', '16', '18', '20', '24', '28', '32'])
        self.font_size_combo.setCurrentText("12")
        self.font_size_combo.setMaximumWidth(75)
        self.font_size_combo.setMinimumHeight(32)
        self.font_size_combo.setMaximumHeight(32)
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
        

        
        # Text editor with notebook styling
        self.text_editor = LinkTextEdit()
        self.text_editor.setObjectName("EditorText")
        self.text_editor.setPlaceholderText("👉 First, create a new note or open an existing one from the sidebar.\n\nAfter selecting a note, you can start typing here.\nAuto-saves every 5 seconds.\nSupports markdown with enabled markdown mode.")
        self.text_editor.textChanged.connect(self._on_text_changed)
        self.text_editor.link_clicked.connect(self._on_link_clicked)
        self.text_editor.setFont(QFont("Segoe UI", 12))
        self.text_editor.setEnabled(False)  # Disabled until user creates/opens a note
        right_panel.addWidget(self.text_editor)

        # Keyboard shortcuts for formatting
        if not self.shortcuts_initialized:
            try:
                QShortcut(QKeySequence("Ctrl+B"), self).activated.connect(self._shortcut_bold)
                QShortcut(QKeySequence("Ctrl+I"), self).activated.connect(self._shortcut_italic)
                QShortcut(QKeySequence("Ctrl+U"), self).activated.connect(self._shortcut_underline)
                QShortcut(QKeySequence("Ctrl+Shift+L"), self).activated.connect(self._on_insert_checklist_item)
                self.shortcuts_initialized = True
            except Exception:
                pass
        
        # Stats
        stats_layout = QHBoxLayout()
        self.stats_label = QLabel("No note selected")
        self.stats_label.setFont(QFont("Segoe UI", 10))
        self.stats_label.setObjectName("StatsLabel")
        stats_layout.addWidget(self.stats_label)
        stats_layout.addStretch()
        right_panel.addLayout(stats_layout)
        
        right_widget = QWidget()
        right_widget.setObjectName("RightPanelContainer")
        right_widget.setLayout(right_panel)
        
        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setCollapsible(0, False)
        
        main_layout.addWidget(splitter)
        self._apply_theme_to_runtime_widgets()
        self._sync_pin_button()
    
    def setup_signals(self):
        """Setup signal connections"""
        self.note_manager.note_created.connect(self._on_note_manager_changed)
        self.note_manager.note_updated.connect(self._on_note_manager_changed)
        self.note_manager.note_deleted.connect(self._on_note_manager_changed)
        self.note_manager.notes_list_changed.connect(self._on_notes_list_changed)
    
    def _get_pinned_notes(self):
        """Return pinned note IDs from settings."""
        return [note_id for note_id in self.settings.get_pinned_notes() if note_id]

    def _set_pinned_notes(self, pinned_ids):
        """Persist pinned notes list."""
        self.settings.set("pinned_notes", pinned_ids)

    def _cleanup_pinned_notes(self, valid_note_ids):
        """Remove deleted/missing notes from pinned list."""
        existing = self._get_pinned_notes()
        cleaned = [note_id for note_id in existing if note_id in valid_note_ids]
        if cleaned != existing:
            self._set_pinned_notes(cleaned)
        return set(cleaned)

    def _is_note_pinned(self, note_id):
        """Check if note is pinned."""
        return note_id in set(self._get_pinned_notes())

    def _format_tree_title(self, note_id, title):
        """Build tree title with selected/pinned markers."""
        markers = []
        if note_id == self.current_note_id:
            markers.append("✓")
        if self._is_note_pinned(note_id):
            markers.append("📌")
        if markers:
            return f"{' '.join(markers)} {title}"
        return title

    def load_notes_tree(self, query_text=None):
        """Load notes into the sidebar with pin sorting and optional filter."""
        if query_text is None and hasattr(self, "sidebar_search"):
            query_text = self.sidebar_search.text()
        query_text = (query_text or "").strip().lower()

        self.notes_tree.clear()
        self.notes_map.clear()

        notes = self.note_manager.get_all_notes()
        pinned_set = self._cleanup_pinned_notes(set(notes.keys()))
        sorted_notes = sorted(
            notes.items(),
            key=lambda x: (0 if x[0] in pinned_set else 1, x[1].get("title", "").lower())
        )

        for note_id, metadata in sorted_notes:
            title = metadata.get("title", "Untitled")
            if query_text and query_text not in title.lower():
                continue
            item = QTreeWidgetItem([self._format_tree_title(note_id, title)])
            item.setData(0, Qt.UserRole, note_id)
            self.notes_tree.addTopLevelItem(item)
            self.notes_map[note_id] = item

        if self.current_note_id and self.current_note_id in self.notes_map:
            self.notes_tree.setCurrentItem(self.notes_map[self.current_note_id])

        self._sync_pin_button()

    def _select_note_in_tree(self, note_id):
        """Select a note in the tree if present and load it."""
        item = self.notes_map.get(note_id)
        if item is None:
            return False
        self.notes_tree.setCurrentItem(item)
        self._on_note_selected(item)
        return True
    
    def _update_tree_checkmarks(self):
        """Update tree items to reflect selected and pinned markers."""
        for i in range(self.notes_tree.topLevelItemCount()):
            item = self.notes_tree.topLevelItem(i)
            note_id = item.data(0, Qt.UserRole)
            note_data = self.note_manager.get_note(note_id)
            if note_data:
                title = note_data.get("title", "Untitled")
                item.setText(0, self._format_tree_title(note_id, title))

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
                self._sync_pin_button()
                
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

    def _on_sidebar_search_changed(self, text):
        """Filter sidebar notes by search text."""
        self.load_notes_tree(text)
        self._update_tree_checkmarks()

    def _sync_pin_button(self):
        """Sync the pin button label/state for current note."""
        if not hasattr(self, "pin_btn"):
            return

        has_note = bool(self.current_note_id)
        self.pin_btn.setEnabled(has_note)
        if not has_note:
            self.pin_btn.setText("📌 Pin")
            return

        self.pin_btn.setText("📌 Unpin" if self._is_note_pinned(self.current_note_id) else "📌 Pin")

    def _on_toggle_current_note_pin(self):
        """Pin/unpin current note."""
        if not self.current_note_id:
            QMessageBox.information(self, "No Selection", "Please select a note first")
            return
        self._toggle_note_pin(self.current_note_id)

    def _toggle_note_pin(self, note_id):
        """Toggle pin state for a note and refresh tree."""
        pinned = self._get_pinned_notes()
        if note_id in pinned:
            pinned = [nid for nid in pinned if nid != note_id]
        else:
            pinned.append(note_id)
        self._set_pinned_notes(pinned)

        search_text = self.sidebar_search.text() if hasattr(self, "sidebar_search") else ""
        self.load_notes_tree(search_text)
        self._update_tree_checkmarks()
        self._sync_pin_button()

    def _update_theme_toggle_button(self):
        """Set theme toggle button text."""
        if hasattr(self, "theme_toggle_btn"):
            self.theme_toggle_btn.setText("\u2600 Light Mode" if self.is_dark_mode else "\U0001F319 Dark Mode")

    def _apply_theme_to_runtime_widgets(self):
        """Update non-global widget styles after theme change."""
        if hasattr(self, "status_bar"):
            self._apply_status_bar_theme()

        # Re-polish widgets after stylesheet refresh so object-name selectors apply instantly.
        for widget in [self, self.centralWidget(), getattr(self, "formatting_toolbar", None), getattr(self, "features_toolbar", None)]:
            if widget and widget.style():
                widget.style().unpolish(widget)
                widget.style().polish(widget)

        self._update_theme_toggle_button()

    def _on_toggle_theme(self):
        """Toggle dark/light theme and persist preference."""
        self.is_dark_mode = not self.is_dark_mode
        self.settings.set_theme("dark" if self.is_dark_mode else "light")
        self._setup_styles()
        self._apply_theme_to_runtime_widgets()

    
    def _on_new_note(self):
        """Handle new note creation"""
        dialog = NewNoteDialog(self)
        if dialog.exec_() == NewNoteDialog.Accepted:
            title = dialog.get_title()
            tags = dialog.get_tags()
            
            if title:
                note_id = self.note_manager.create_note(title, "", tags)
                self.load_notes_tree()
                if not self._select_note_in_tree(note_id):
                    # New note may be filtered out by current search query.
                    if hasattr(self, "sidebar_search"):
                        self.sidebar_search.clear()
                    self.load_notes_tree()
                    self._select_note_in_tree(note_id)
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
                deleted_note_id = self.current_note_id
                self.note_manager.delete_note(self.current_note_id)
                if self._is_note_pinned(deleted_note_id):
                    self._toggle_note_pin(deleted_note_id)
                self.current_note_id = None
                self.has_valid_note_open = False
                self.text_editor.clear()
                self.text_editor.setEnabled(False)
                self.note_title_label.setText("No note selected")
                self.stats_label.setText("No note selected")
                self.load_notes_tree()
                self._sync_pin_button()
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
            self._set_auto_save_state("pending")
    
    def _update_stats(self):
        """Update word and character count"""
        text = self.text_editor.toPlainText()
        words = len(text.split()) if text.strip() else 0
        chars = len(text)
        self.word_count_label.setText(f"Words: {words} | Characters: {chars}")
    
    def _on_auto_save(self, note_id, content):
        """Handle auto-save"""
        self.note_manager.update_note(note_id, content)
        self._set_auto_save_state("saved")
    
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
        color = QColorDialog.getColor(
            Qt.black,
            self,
            "Choose Text Color",
            options=QColorDialog.DontUseNativeDialog,
        )
        if color.isValid():
            fmt = QTextCharFormat()
            fmt.setForeground(color)
            self.text_editor.mergeCurrentCharFormat(fmt)

    def _on_highlight_text(self):
        """Highlight selected text with background color."""
        if not self.current_note_id:
            QMessageBox.information(self, "No Selection", "Please select a note first")
            return

        cursor = self.text_editor.textCursor()
        if not cursor.hasSelection():
            QMessageBox.information(self, "Highlight Text", "Select text to highlight first.")
            return

        color = QColorDialog.getColor(
            QColor("#fff59d"),
            self,
            "Choose Highlight Color",
            options=QColorDialog.DontUseNativeDialog,
        )
        if color.isValid():
            fmt = QTextCharFormat()
            fmt.setBackground(color)
            cursor.mergeCharFormat(fmt)
            self.text_editor.mergeCurrentCharFormat(fmt)
            self._on_text_changed()

    def _on_insert_checklist_item(self):
        """Insert a checklist item at the cursor."""
        if not self.current_note_id:
            QMessageBox.information(self, "No Selection", "Please select a note first")
            return

        cursor = self.text_editor.textCursor()
        if cursor.positionInBlock() != 0:
            cursor.insertText("\n")
        cursor.insertText("☐ ")
        self.text_editor.setTextCursor(cursor)
        self._on_text_changed()

    def _on_export_note(self):
        """Export current note as .txt or .html."""
        if not self.current_note_id:
            QMessageBox.information(self, "No Selection", "Please select a note first")
            return

        note_data = self.note_manager.get_note(self.current_note_id)
        if not note_data:
            QMessageBox.warning(self, "Export Failed", "Could not load note data.")
            return

        title = note_data.get("title", "note").strip() or "note"
        safe_name = "".join(ch for ch in title if ch not in '<>:/\\|?*"').strip() or "note"
        default_path = os.path.join(self.settings.get_data_path(), f"{safe_name}.txt")
        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export Note",
            default_path,
            "Text File (*.txt);;HTML File (*.html)"
        )
        if not file_path:
            return

        lower_path = file_path.lower()
        if not lower_path.endswith((".txt", ".html", ".htm")):
            if "HTML" in selected_filter:
                file_path += ".html"
            else:
                file_path += ".txt"
            lower_path = file_path.lower()

        try:
            if lower_path.endswith((".html", ".htm")):
                html_content = self.text_editor.toHtml()
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(html_content)
            else:
                text_content = self.text_editor.toPlainText()
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text_content)
            QMessageBox.information(self, "Export Complete", f"Note exported to:\n{file_path}")
        except Exception as exc:
            QMessageBox.warning(self, "Export Failed", f"Could not export note:\n{exc}")
    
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
                
                if hasattr(dialog, 'replace_all') and dialog.replace_all:
                    cursor = QTextCursor(doc)
                    count = 0
                    while True:
                        cursor = doc.find(find_text, cursor)
                        if cursor.isNull():
                            break
                        cursor.insertText(replace_text)
                        count += 1
                    self._on_text_changed()
                    QMessageBox.information(self, "Replace Complete", f"Replaced {count} occurrence(s)")
                else:
                    cursor = QTextCursor(doc)
                    count = 0
                    while True:
                        cursor = doc.find(find_text, cursor)
                        if cursor.isNull():
                            break
                        count += 1
                    QMessageBox.information(self, "Find Complete", f"Found {count} occurrence(s)")
    
    def _on_tree_context_menu(self, position):
        """Handle right-click context menu on tree"""
        item = self.notes_tree.itemAt(position)
        if not item:
            return
        
        note_id = item.data(0, Qt.UserRole)
        self.notes_tree.setCurrentItem(item)
        self.current_note_id = note_id
        self._sync_pin_button()

        menu = QMenu()
        pin_action = menu.addAction("Unpin" if self._is_note_pinned(note_id) else "Pin")
        rename_action = menu.addAction("Rename")
        view_action = menu.addAction("View Links")
        delete_action = menu.addAction("Delete")
        
        action = menu.exec_(self.notes_tree.mapToGlobal(position))
        
        if action == pin_action:
            self._toggle_note_pin(note_id)
        elif action == rename_action:
            self._rename_note(item)
        elif action == view_action:
            self._view_links(item)
        elif action == delete_action:
            self._on_delete_note()
    
    def _rename_note(self, item):
        """Rename a note"""
        note_id = item.data(0, Qt.UserRole)
        note_data = self.note_manager.get_note(note_id)
        current_title = note_data["title"] if note_data else item.text(0)
        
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
        if self._select_note_in_tree(note_id):
            return

        # Note may be hidden by sidebar filter.
        if hasattr(self, "sidebar_search"):
            self.sidebar_search.clear()
        self.load_notes_tree()
        if self._select_note_in_tree(note_id):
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
            if self.notes_tree.topLevelItemCount() > 0:
                first_item = self.notes_tree.topLevelItem(0)
                self.notes_tree.setCurrentItem(first_item)
                self._on_note_selected(first_item)
        except Exception:
            pass
    
    def _create_startup_note(self):
        """Create a new note from startup dialog"""
        dialog = NewNoteDialog(self)
        if dialog.exec_() == NewNoteDialog.Accepted:
            title = dialog.get_title()
            tags = dialog.get_tags()
            
            if title:
                note_id = self.note_manager.create_note(title, "", tags)
                self.load_notes_tree()
                if not self._select_note_in_tree(note_id):
                    if hasattr(self, "sidebar_search"):
                        self.sidebar_search.clear()
                    self.load_notes_tree()
                    self._select_note_in_tree(note_id)
            else:
                QMessageBox.warning(self, "Invalid Input", "Please enter a note title")
                # Show startup dialog again if no title entered
                self._show_startup_dialog()

    def closeEvent(self, event):
        """Handle application close"""
        self.auto_save.force_save()
        event.accept()
