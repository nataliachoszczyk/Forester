"""Left panel with action buttons and file info."""

import os
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QMessageBox, QLabel
from PySide6.QtGui import QPixmap, QFont, QCursor
from PySide6.QtCore import Qt
from app.gui.left_panel.left_panel_widgets import FileInfoWidget, StatusLabel
from app.core.resource_path_config import resource_path

TRANSLATIONS = {
    "PL": {
        "import": "Importuj dane",
        "analyze": "Uruchom analizę",
        "report": "Eksportuj raport",
        "new_analysis": "Nowa analiza",
        "confirm_new": "Potwierdzenie",
        "confirm_msg": "Czy na pewno chcesz rozpocząć nową analizę? Bieżące dane zostaną usunięte.",
        "imported": "Zaimportowano:",
        "import_tooltip": "Załaduj plik ortofotomapy (.tif)",
        "analyze_tooltip": "Rozpocznij analizę zaimportowanej mapy",
        "report_tooltip": "Eksportuj raport z wynikami analizy",
        "new_analysis_tooltip": "Rozpocznij nową analizę od początku",
        "analysis_done": "Zakończono proces analizy",
        "report_saved": "Raport został zapisany",
        "show_results": "Wyświetl wyniki",
        "show_results_tooltip": "Pokaż wyniki analizy"
    },
    "EN": {
        "import": "Import data",
        "analyze": "Run analysis",
        "report": "Export report",
        "new_analysis": "New analysis",
        "confirm_new": "Confirmation",
        "confirm_msg": "Are you sure you want to start a new analysis? Current data will be deleted.",
        "imported": "Imported:",
        "import_tooltip": "Load orthophoto file (.tif)",
        "analyze_tooltip": "Start analyzing the imported map",
        "report_tooltip": "Export report with analysis results",
        "new_analysis_tooltip": "Start a new analysis from the beginning",
        "analysis_done": "Analysis completed",
        "report_saved": "Report saved",
        "show_results": "Show results",
        "show_results_tooltip": "Show tree counts and density"
    }
}


class LeftPanel(QWidget):
    """Side panel with action buttons and file info."""

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setObjectName("LeftPanel")
        self.setFixedWidth(250)

        self.translations = TRANSLATIONS
        self.current_language = "PL"

        self.has_file = False
        self.current_file_info = None

        self.file_info_label = FileInfoWidget()
        self.analysis_status_label = StatusLabel()
        self.report_status_label = StatusLabel()

        self.buttons = {}

        self.init_ui()
        self.apply_styles()
        self.set_controller(controller)

    def set_controller(self, controller):
        self.controller = controller
        if not controller:
            return

        mapping = {
            "btn_import": controller.import_data,
            "btn_analyze": controller.run_analysis,
            "btn_report": controller.export_report,
            "btn_show_results": controller.show_results,
            "btn_new_analysis": self.new_analysis,
        }

        for name, handler in mapping.items():
            btn = getattr(self, name, None)
            if btn:
                btn.clicked.connect(handler)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        logo_container = QWidget()
        logo_container.setObjectName("LogoContainer")
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(40, 30, 40, 5)

        logo_path = str(resource_path("app/resources/logo.png"))
        if os.path.exists(logo_path):
            lbl = QLabel()
            lbl.setPixmap(QPixmap(logo_path).scaledToWidth(120, Qt.SmoothTransformation))
            lbl.setAlignment(Qt.AlignCenter)
            logo_layout.addWidget(lbl)

        layout.addWidget(logo_container)

        buttons_container = QWidget()
        box = QVBoxLayout(buttons_container)
        box.setContentsMargins(26, 15, 26, 30)
        box.setSpacing(10)

        tr = self.translations[self.current_language]

        config = [
            ("btn_import", "import", self.file_info_label),
            ("btn_analyze", "analyze", self.analysis_status_label),
            ("btn_show_results", "show_results", None),
            ("btn_report", "report", self.report_status_label),
            ("btn_new_analysis", "new_analysis", None),
        ]

        for name, key, status_widget in config:
            btn = self.create_button(tr[key], tr[f"{key}_tooltip"])
            setattr(self, name, btn)
            self.buttons[name] = btn
            box.addWidget(btn)
            if status_widget:
                box.addWidget(status_widget)

        box.addStretch()
        layout.addWidget(buttons_container, 1)
        
        self.update_buttons_state()

    def create_button(self, text, tooltip):
        btn = QPushButton(text)
        btn.setObjectName("ActionButton")
        btn.setMinimumHeight(44)
        btn.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        btn.setToolTip(tooltip)
        return btn

    def apply_styles(self):
        stylesheet = """
        QWidget#LeftPanel {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a0a0a, stop:0.5 #0c0d0c, stop:1 #0a0a0a);
        }
        QWidget#LogoContainer {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a0a0a, stop:0.5 #0c0d0c, stop:1 #0a0a0a);
        }
        QPushButton#ActionButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1d2d1d, stop:0.5 #1a2a1a, stop:1 #172717);
            border: 2px solid #3a4a3a;
            border-radius: 12px;
            padding: 6px 10px;
            color: #d8f0d8;
            font-weight: 600;
            font-size: 16px;
        }
        QPushButton#ActionButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #2a4a2a, stop:0.5 #274b27, stop:1 #2a4a2a);
            border: 2px solid #6a9950;
            color: #ffffff;
        }
        QPushButton#ActionButton:pressed {
            border: 2px solid #8BAC4F;
        }
        QPushButton#ActionButton:disabled {
            background-color: #080808;
            color: #666;
            border: 2px solid #333;
        }
        """
        self.setStyleSheet(stylesheet)

    def set_file_info(self, filename, filesize_mb, language=None):
        lang = language or self.current_language
        prefix = self.translations[lang]["imported"]

        self.file_info_label.set_file_info(filename, filesize_mb, prefix)
        self.current_file_info = self.file_info_label.current_file_info
        self.has_file = True
        self.update_buttons_state()

    def clear_file_info(self):
        self.file_info_label.clear()
        self.file_info_label.setVisible(False)
        self.current_file_info = None
        self.has_file = False

    def set_analysis_status(self):
        msg = self.translations[self.current_language]["analysis_done"]
        self.analysis_status_label.set_status(msg)
        self.update_buttons_state()

    def clear_analysis_status(self):
        self.analysis_status_label.clear_status()

    def set_report_status(self):
        msg = self.translations[self.current_language]["report_saved"]
        self.report_status_label.set_status(msg)

    def clear_report_status(self):
        self.report_status_label.clear_status()

    def new_analysis(self):
        tr = self.translations[self.current_language]
        reply = QMessageBox.question(
            self, tr["confirm_new"], tr["confirm_msg"],
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self.clear_file_info()
        self.clear_analysis_status()
        self.clear_report_status()

        if self.controller:
            self.controller.current_map = None
            if hasattr(self.controller, "analysis"):
                self.controller.analysis = None
            self.controller.main_window.clear_ui()

        self.update_buttons_state()

    def update_buttons_state(self):
        """
        Enables/disables buttons based on current application state (file loaded, analysis completed).
        Implements workflow progression logic: Import → Analyze → Results/Report.
        """
        c = self.controller
        has_analysis = bool(getattr(c, "analysis", None))

        self.btn_import.setEnabled(not self.has_file)
        self.btn_analyze.setEnabled(self.has_file and not has_analysis)
        self.btn_show_results.setEnabled(has_analysis)
        self.btn_report.setEnabled(has_analysis)
        self.btn_new_analysis.setEnabled(self.has_file)

    def update_translations(self, language):
        self.current_language = language
        tr = self.translations[language]

        for name, key in [
            ("btn_import", "import"),
            ("btn_analyze", "analyze"),
            ("btn_report", "report"),
            ("btn_new_analysis", "new_analysis"),
            ("btn_show_results", "show_results"),
        ]:
            btn = getattr(self, name)
            btn.setText(tr[key])
            btn.setToolTip(tr[f"{key}_tooltip"])

        if self.has_file and self.current_file_info:
            filename = self.file_info_label.filename
            size = self.file_info_label.size_mb
            self.file_info_label.set_file_info(filename, size, tr["imported"])
            self.current_file_info = self.file_info_label.current_file_info
        if self.analysis_status_label.isVisible():
            self.analysis_status_label.set_status(tr["analysis_done"])
        if self.report_status_label.isVisible():
            self.report_status_label.set_status(tr["report_saved"])
