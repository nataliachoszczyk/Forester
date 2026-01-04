"""Loading screen with spinner animation."""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer, QRect as QtRect
from PySide6.QtGui import QFont, QPixmap, QColor, QPainter, QPen


class LoadingScreen(QDialog):
    """Loading screen with spinner and status messages."""

    def __init__(self, parent=None, message=None):
        super().__init__(parent)
        if message is None:
            message = "Proszę czekać..." if (parent and hasattr(parent, 'current_language') and parent.current_language == "PL") else "Please wait..."
        self.message = message
        self.rotation = 0
        self.setWindowTitle("")
        self.setModal(True)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.init_ui()
        self.apply_styles()
        self.start_animation()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignCenter)

        self.spinner_label = QLabel()
        self.spinner_label.setAlignment(Qt.AlignCenter)
        self.spinner_label.setFixedSize(80, 80)
        layout.addWidget(self.spinner_label, alignment=Qt.AlignCenter)

        self.message_label = QLabel(self.message)
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setFont(QFont("Segoe UI", 12, QFont.Normal))
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label, alignment=Qt.AlignCenter)

        self.setLayout(layout)
        self.setFixedSize(320, 240)

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #181818, stop:0.3 #1a1e1a, stop:0.7 #181d18, stop:1 #151515);
                color: #d8f0d8;
                font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
                border: 2px solid #3a4a3a;
                border-radius: 15px;
            }
            QLabel {
                color: #d8f0d8;
                font-weight: 600;
                background: transparent;
            }
        """)

    def start_animation(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_spinner)
        self.timer.start(50)

    def update_spinner(self):
        self.rotation = (self.rotation + 10) % 360
        self.draw_spinner()

    def draw_spinner(self):
        pixmap = QPixmap(80, 80)
        pixmap.fill(QColor(0, 0, 0, 0))

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(40, 40)
        painter.rotate(self.rotation)

        pen = QPen(QColor("#6a9950"), 4)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(QtRect(-25, -25, 50, 50), 0, 200 * 16)

        pen2 = QPen(QColor("#4a7930"), 3)
        pen2.setCapStyle(Qt.RoundCap)
        painter.setPen(pen2)
        painter.drawArc(QtRect(-25, -25, 50, 50), 200 * 16, 80 * 16)

        painter.end()
        self.spinner_label.setPixmap(pixmap)

    def closeEvent(self, event):
        if hasattr(self, 'timer'):
            self.timer.stop()
        super().closeEvent(event)

    def set_message(self, message):
        self.message_label.setText(message)