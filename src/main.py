"""
Advanced Notepad - Main Entry Point
A feature-rich note-taking application with auto-save and note linking
"""

import sys
import os

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon

from ui.main_window import AdvancedNotepadWindow


def main():
    """Application entry point"""
    app = QApplication(sys.argv)
    
    # Get the icon path - handle both PyInstaller bundle and normal execution
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # Running as PyInstaller executable
        base_path = sys._MEIPASS
        icon_path = os.path.join(base_path, 'data', 'notepad_icon.png')
    else:
        # Running as normal Python script
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'notepad_icon.png')
    
    # Set application properties
    app.setApplicationName("Advanced Notepad")
    app.setApplicationVersion("1.0.0")
    app.setStyle('Fusion')
    
    # Set application icon if it exists
    if os.path.exists(icon_path):
        try:
            icon = QIcon(icon_path)
            if not icon.isNull():
                app.setWindowIcon(icon)
        except Exception as e:
            print(f"Warning: Could not load app icon: {e}")
    
    # Create and show main window
    window = AdvancedNotepadWindow()
    
    # Set window icon if it exists
    if os.path.exists(icon_path):
        try:
            icon = QIcon(icon_path)
            if not icon.isNull():
                window.setWindowIcon(icon)
        except Exception as e:
            print(f"Warning: Could not load window icon: {e}")
    
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
