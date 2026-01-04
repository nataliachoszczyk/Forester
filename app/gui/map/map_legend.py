"""NDVI color gradient legend widget."""

from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QFont, QColor, QLinearGradient, QPen
from PySide6.QtCore import Qt


class NDVILegend(QWidget):
    """NDVI color gradient legend."""
    
    def __init__(self, button_height=44):
        super().__init__()
        self.button_height = button_height // 2 + 12
        self.legend_width = button_height * 2
        
        self.gradient_colors = [
            QColor(255, 0, 0),
            QColor(255, 255, 0),
            QColor(0, 100, 0),
        ]
        
        self.setFixedSize(self.legend_width, self.button_height)
        self.setStyleSheet("QWidget { background: transparent; border: none; }")
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        bar_height = height - 22
        
        gradient = QLinearGradient(0, 0, width, 0)
        gradient.setColorAt(0.0, self.gradient_colors[0])
        gradient.setColorAt(0.5, self.gradient_colors[1])
        gradient.setColorAt(1.0, self.gradient_colors[2])
        
        painter.fillRect(0, 0, width, bar_height, gradient)
        painter.setPen(QPen(QColor(100, 150, 100), 1))
        painter.drawRect(0, 0, width - 1, bar_height - 1)
        
        painter.setPen(QPen(QColor(255, 255, 255)))
        font = QFont("Segoe UI", 12, QFont.Bold)
        painter.setFont(font)
        
        painter.drawText(0, bar_height + 2, 30, height - bar_height, Qt.AlignLeft | Qt.AlignTop, "low")
        painter.drawText(width - 30, bar_height + 2, 30, height - bar_height, Qt.AlignRight | Qt.AlignTop, "high")
        
        painter.end()
