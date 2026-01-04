"""Widgets for the left panel."""

from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class BaseStyledLabel(QLabel):
    """Styled label with consistent formatting."""
    
    def __init__(self):
        super().__init__()
        self.setFont(QFont("Segoe UI", 10))
        self.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-weight: 700;
                padding: 4px 6px;
                min-height: 0;
                background: none;
                border: none;
            }
        """)
        self.setAlignment(Qt.AlignCenter)
        self.setVisible(False)


class FileInfoWidget(BaseStyledLabel):
    """Widget displaying file metadata."""
    
    def __init__(self):
        super().__init__()
        self.current_file_info = None
        self.filename = None
        self.size_mb = None

    def set_file_info(self, filename, filesize_mb, prefix):
        self.filename = filename
        self.size_mb = filesize_mb 

        if filesize_mb >= 1024:
            size_str = f"{filesize_mb / 1024:.2f} GB"
        else:
            size_str = f"{filesize_mb:.1f} MB"

        info_html = f"""
        <div style='text-align: center; line-height: 1;'>
            <div style='font-size: 10px; font-weight: 700; margin-bottom: 1px;'>{prefix}</div>
            <div style='font-size: 11px; font-weight: 700; margin-bottom: 1px;'>{filename}</div>
            <div style='font-size: 11px; font-weight: 600;'>{size_str}</div>
        </div>
        """

        self.current_file_info = f"{prefix}\n{filename}\n{size_str}"
        self.setText(info_html)
        self.setVisible(True)


class StatusLabel(BaseStyledLabel):
    def set_status(self, msg: str):
        self.setText(f"<div style='text-align:center;'>{msg}</div>")
        self.setVisible(True)

    def clear_status(self):
        self.setText("")
        self.setVisible(False)