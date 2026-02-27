"""
Script to create an application icon for Advanced Notepad
"""

import os
from PyQt5.QtCore import QSize, Qt
from PyQt5.QtGui import QIcon, QPainter, QColor, QPen, QFont, QPixmap
from PyQt5.QtWidgets import QApplication


def create_notepad_icon(size=256):
    """Create a notepad icon"""
    # Create a pixmap with the specified size
    pixmap = QPixmap(size, size)
    pixmap.fill(QColor("#f8f6f1"))  # Cream background
    
    # Create painter
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    
    # Draw outer notebook border
    border_color = QColor("#a87f4a")  # Gold color
    painter.setPen(QPen(border_color, max(1, size // 64)))
    painter.drawRect(size // 8, size // 8, size - size // 4, size - size // 4)
    
    # Draw notebook spiral binding on left
    binding_color = QColor("#8b6f47")
    painter.setPen(QPen(binding_color, max(2, size // 32)))
    for i in range(4):
        y = int(size // 6 + i * size // 6.5)
        painter.drawEllipse(int(size // 5), int(y - size // 128), int(size // 16), int(size // 64))
    
    # Draw ruled lines (like notebook paper)
    line_color = QColor("#d4a574")
    painter.setPen(QPen(line_color, max(1, size // 128)))
    line_y_start = int(size // 5.5)
    for i in range(5):
        line_y = int(line_y_start + i * size / 7.5)
        if line_y < size - size // 8:
            painter.drawLine(
                int(size // 4.5), line_y,
                int(size - size // 8), line_y
            )
    
    # Draw a pen stroke (checkmark or line)
    pen_color = QColor("#d4a574")
    painter.setPen(QPen(pen_color, max(2, size // 32)))
    painter.drawLine(
        int(size // 3.5), int(size * 0.45),
        int(size * 0.65), int(size * 0.65)
    )
    painter.drawLine(
        int(size * 0.65), int(size * 0.65),
        int(size * 0.8), int(size * 0.35))
    
    # Draw title text (simulated)
    title_color = QColor("#8b6f47")
    painter.setPen(title_color)
    font = QFont("Segoe UI", max(4, size // 32), QFont.Bold)
    painter.setFont(font)
    painter.drawText(int(size // 4.5), int(size // 4.2), "NOTE")
    
    painter.end()
    
    return pixmap


def generate_icon(output_path="data/notepad_icon.png"):
    """Generate and save the icon"""
    # Create QApplication if needed
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    
    # Create icon at multiple sizes
    sizes = [256, 128, 64, 32, 16]
    
    # Use the largest size
    pixmap = create_notepad_icon(256)
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    
    # Save the icon
    if pixmap.save(output_path):
        print(f"✓ Icon created successfully at: {output_path}")
        return True
    else:
        print(f"✗ Failed to create icon at: {output_path}")
        return False


if __name__ == "__main__":
    import sys
    generate_icon()
