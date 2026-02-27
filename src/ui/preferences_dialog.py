"""
Preferences dialog for changing application settings
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QFileDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class PreferencesDialog(QDialog):
    """Dialog for managing application preferences"""
    
    def __init__(self, settings_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Preferences")
        self.setGeometry(100, 100, 600, 400)
        self.settings_manager = settings_manager
        self.new_data_path = None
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
                border: 2px solid #9d6f42;
                border-radius: 6px;
                padding: 8px 16px;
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
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Title
        title = QLabel("⚙️ Application Preferences")
        title_font = QFont("Georgia", 16, QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #a87f4a; margin-bottom: 15px;")
        layout.addWidget(title)
        
        # Section: Data Path
        section_label = QLabel("📁 Data & Storage")
        section_font = QFont("Segoe UI", 12, QFont.Bold)
        section_label.setFont(section_font)
        section_label.setStyleSheet("color: #a87f4a;")
        layout.addWidget(section_label)
        
        # Current data path display
        path_layout = QHBoxLayout()
        path_layout.setSpacing(10)
        
        path_info = QLabel("Save Location:")
        path_info.setFont(QFont("Segoe UI", 11))
        path_layout.addWidget(path_info)
        
        self.path_display = QLineEdit()
        self.path_display.setText(self.settings_manager.get_data_path())
        self.path_display.setReadOnly(True)
        self.path_display.setFont(QFont("Segoe UI", 10))
        path_layout.addWidget(self.path_display)
        
        browse_btn = QPushButton("📂 Browse...")
        browse_btn.setMaximumWidth(120)
        browse_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        browse_btn.clicked.connect(self._on_browse_path)
        path_layout.addWidget(browse_btn)
        
        layout.addLayout(path_layout)
        
        # Info about current path
        info_label = QLabel()
        current_path = self.settings_manager.get_data_path()
        info_label.setText(f"💾 Current location: {current_path}")
        info_label.setFont(QFont("Segoe UI", 10))
        info_label.setStyleSheet("color: #5c5c5c; margin-top: -5px; margin-bottom: 10px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Default path button
        reset_btn = QPushButton("↩️ Reset to Desktop Default")
        reset_btn.setMaximumWidth(200)
        reset_btn.setFont(QFont("Segoe UI", 10))
        reset_btn.clicked.connect(self._on_reset_to_default)
        layout.addWidget(reset_btn)
        
        layout.addSpacing(20)
        
        # Info text
        info_text = QLabel(
            "ℹ️ By default, notes are saved to a folder on your Desktop. "
            "You can change this to any location you prefer. All your notes will be saved there."
        )
        info_text.setFont(QFont("Segoe UI", 10))
        info_text.setStyleSheet("color: #5c5c5c;")
        info_text.setWordWrap(True)
        layout.addWidget(info_text)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_btn = QPushButton("✓ Apply & Close")
        ok_btn.setMinimumWidth(120)
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setMinimumWidth(100)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _on_browse_path(self):
        """Browse for a new data path"""
        path = QFileDialog.getExistingDirectory(
            self, 
            "Select Folder for Saving Notes",
            self.settings_manager.get_data_path()
        )
        
        if path:
            self.new_data_path = path
            self.path_display.setText(path)
            result = QMessageBox.question(
                self,
                "Confirm Path Change",
                f"Change save location to:\n{path}\n\nNote: Existing notes will remain in the old location.",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if result == QMessageBox.Yes:
                self.settings_manager.set_data_path(path)
                QMessageBox.information(
                    self,
                    "Path Changed",
                    f"Save location updated to:\n{path}\n\nYou may need to restart the app to see all notes."
                )
    
    def _on_reset_to_default(self):
        """Reset to default Desktop path"""
        from utils.storage import get_default_data_path
        default_path = get_default_data_path()
        
        result = QMessageBox.question(
            self,
            "Reset to Default",
            f"Reset save location to:\n{default_path}",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if result == QMessageBox.Yes:
            self.settings_manager.set_data_path(default_path)
            self.path_display.setText(default_path)
            QMessageBox.information(
                self,
                "Reset Complete",
                f"Save location reset to:\n{default_path}"
            )
