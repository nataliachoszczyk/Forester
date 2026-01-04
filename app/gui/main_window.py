"""Main application window."""

from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout
from app.gui.left_panel.left_panel import LeftPanel
from app.gui.map.map_viewer import MapViewer
from app.core.app_controller import AppController


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.original_pixmap = None
        self.processed_pixmap = None
        self.current_language = "PL"
        self.translations = {
            "PL": {
                "title": "Forester",
                "ready": "Gotowy",
                "loaded": "Załadowano",
            },
            "EN": {
                "title": "Forester",
                "ready": "Ready",
                "loaded": "Loaded",
            }
        }
        
        self.init_ui()
        self.apply_styles()
        
        self.controller = AppController(main_window=self)
        self.left_panel.set_controller(self.controller)
    
    def init_ui(self):
        self.setWindowTitle(self.translations[self.current_language]["title"])
        self.setMinimumSize(1000, 600)

        screen = self.screen().availableGeometry()
        width = int(screen.width() * 0.9)
        height = int(screen.height() * 0.9)

        self.resize(width, height)

        self.move(
            screen.center().x() - self.width() // 2,
            screen.center().y() - self.height() // 2
        )
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        self.left_panel = LeftPanel(None)
        main_layout.addWidget(self.left_panel)
        
        right_layout = QVBoxLayout()
        right_layout.setSpacing(0)
        right_layout.setContentsMargins(18, 18, 18, 18)
        
        self.map_viewer = MapViewer()
        self.map_viewer.set_main_window(self)
        right_layout.addWidget(self.map_viewer, 1)
        
        main_layout.addLayout(right_layout, 1)
    
    def apply_styles(self):
        stylesheet = """
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a0a0a, stop:0.5 #0c0d0c, stop:1 #0a0a0a);
            }
            
            QPushButton#FlagButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a1a, stop:1 #141414);
                border: 2px solid #2a3a2a;
                border-radius: 14px;
                padding: 6px;
            }
            
            QPushButton#FlagButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #253025, stop:1 #1a251a);
                border: 2px solid #5a7a4a;
            }
            
            QPushButton#FlagButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a2a1a, stop:1 #0f1f0f);
                border: 2px solid #6B8E23;
            }
        """
        self.setStyleSheet(stylesheet)
    
    def set_language(self, lang):
        self.current_language = lang
        self.update_translations()
    
    def update_translations(self):
        self.setWindowTitle(self.translations[self.current_language]["title"])
        self.left_panel.update_translations(self.current_language)
        self.map_viewer.update_translations(self.current_language)
    
    def display_map(self, pixmap):
        self.map_viewer.display_map(pixmap)
    
    def set_file_info(self, filename, filesize_mb):
        self.left_panel.set_file_info(filename, filesize_mb, self.current_language)
    
    def clear_ui(self):
        self.left_panel.clear_file_info()
        self.map_viewer.scene.clear()
        self.map_viewer.set_nav_enabled(False)
        self.map_viewer.disable_view_mode_buttons()
        self.map_viewer.disable_background_mode_buttons()
        self.map_viewer.hide_ndvi_info()