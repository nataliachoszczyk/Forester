"""File and folder selection dialog."""

from PySide6.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
import os
from datetime import datetime

SHARED_STYLESHEET = """
    QDialog {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 #181818, stop:0.3 #1a1e1a, stop:0.7 #181d18, stop:1 #151515);
        color: #d8f0d8;
        font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
        font-size: 11pt;
        border: 2px solid #3a4a3a;
        border-radius: 10px;
    }
    QLabel { color: #d8f0d8; font-weight: 600; }
    QLineEdit {
        background-color: #1a1a1a;
        border: 2px solid #3a4a3a;
        border-radius: 5px;
        color: #d8f0d8;
        padding: 4px;
    }
    QPushButton {
        min-width: 80px;
        padding: 6px 12px;
        border-radius: 12px;
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 #1d2d1d, stop:0.5 #1a2a1a, stop:1 #172717);
        border: 2px solid #3a4a3a;
        color: #d8f0d8;
        font-weight: 600;
    }
    QPushButton:hover {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 #2a4a2a, stop:0.5 #274b27, stop:1 #2a4a2a);
        border: 2px solid #6a9950;
        color: #ffffff;
    }
"""

LARGE_FILE_THRESHOLD_BYTES = 3 * 1024 * 1024 * 1024


class LargeFileWarningDialog(QDialog):
    """Warning dialog for large files.
    Informs about potential memory constraints without blocking the file selection workflow.
    """

    def __init__(self, parent, language, size_gb: float):
        super().__init__(parent)
        self.language = language
        self.size_gb = size_gb
        self.setWindowTitle("Ostrzeżenie" if language == "PL" else "Warning")
        self.setWindowModality(Qt.NonModal)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self._init_ui()
        self.setStyleSheet(SHARED_STYLESHEET)

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        if self.language == "PL":
            text = (
                f"Wybrany plik ma {self.size_gb:.2f} GB.\n"
                "Może to znacząco obciążyć pamięć RAM.\n"
                "W przypadku niewystarczającego sprzętu aplikacja może nie działać stabilnie.\n"
            )
        else:
            text = (
                f"The selected file is {self.size_gb:.2f} GB in size.\n"
                "This may significantly strain system memory (RAM).\n"
                "On systems with insufficient hardware resources, the application may not operate reliably.\n"
            )

        label = QLabel(text)
        label.setWordWrap(True)
        layout.addWidget(label)

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        layout.addWidget(ok_btn, alignment=Qt.AlignCenter)

        self.setLayout(layout)


class FileSelectorWindow(QDialog):
    """Dialog for selecting input file and output directory."""

    def __init__(self, parent=None, language="PL"):
        super().__init__(parent)
        self.language = language
        self.setWindowTitle("Wybór pliku i folderu" if language == "PL" else "Select File and Folder")
        self.setModal(True)
        self.input_path = ""
        self.output_path = ""
        self._active_warning_dialog = None
        self.init_ui()
        self.setStyleSheet(SHARED_STYLESHEET)

    def init_ui(self):
        layout = QVBoxLayout()

        input_layout = QHBoxLayout()
        self.input_label = QLabel("Plik wejściowy:" if self.language == "PL" else "Input File:")
        self.input_line = QLineEdit()
        self.input_line.setReadOnly(True)
        self.input_line.setFixedWidth(450)
        input_btn = QPushButton("Wybierz" if self.language == "PL" else "Browse")
        input_btn.clicked.connect(self.select_input_file)
        input_layout.addWidget(self.input_label)
        input_layout.addWidget(self.input_line)
        input_layout.addWidget(input_btn)

        output_layout = QHBoxLayout()
        self.output_label = QLabel("Folder wyjściowy:" if self.language == "PL" else "Output Folder:")
        self.output_line = QLineEdit()
        self.output_line.setReadOnly(True)
        self.output_line.setFixedWidth(450)
        output_btn = QPushButton("Wybierz" if self.language == "PL" else "Browse")
        output_btn.clicked.connect(self.select_output_folder)
        output_layout.addWidget(self.output_label)
        output_layout.addWidget(self.output_line)
        output_layout.addWidget(output_btn)

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.ok_pressed)
        ok_btn.setDefault(True)

        layout.addLayout(input_layout)
        layout.addLayout(output_layout)
        layout.addWidget(ok_btn, alignment=Qt.AlignCenter)

        self.setLayout(layout)

    def select_input_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Wybierz plik .tif" if self.language == "PL" else "Select .tif file",
            "",
            "TIFF files (*.tif *.tiff)"
        )
        if path:
            self.input_path = path
            self.input_line.setText(path)
            self._maybe_show_size_warning(path)

    def select_output_folder(self):
        base_dir = QFileDialog.getExistingDirectory(
            self,
            "Wybierz folder wyjściowy" if self.language == "PL" else "Select base output folder",
            ""
        )
        if not base_dir:
            return

        base_dir = os.path.normpath(base_dir)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        root_out = os.path.join(base_dir, f"Forester_App_output_{timestamp}")

        try:
            os.makedirs(root_out, exist_ok=True)
        except Exception as e:
            QMessageBox.critical(
                self,
                "Błąd" if self.language == "PL" else "Error",
                f"Nie można utworzyć folderu wyjściowego:\n{e}"
                if self.language == "PL" else
                f"Could not create output folder:\n{e}"
            )
            return

        self.output_path = root_out
        self.output_line.setText(root_out)

    def _maybe_show_size_warning(self, path: str):
        try:
            size_bytes = os.path.getsize(path)
        except OSError:
            return

        if size_bytes <= LARGE_FILE_THRESHOLD_BYTES:
            return

        size_gb = size_bytes / (1024 ** 3)
        dialog = LargeFileWarningDialog(self, self.language, size_gb)
        self._active_warning_dialog = dialog
        dialog.show()

    def ok_pressed(self):
        if not self.input_path or not self.output_path:
            QMessageBox.critical(
                self,
                "Błąd" if self.language == "PL" else "Error",
                "Proszę wybrać plik wejściowy i folder wyjściowy."
                if self.language == "PL" else
                "Please select input file and output folder."
            )
            return
        self.accept()
