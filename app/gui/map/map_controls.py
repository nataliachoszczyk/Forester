"""Map navigation and view mode controls."""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel
from PySide6.QtCore import QSize
from PySide6.QtGui import QFont, QIcon
from app.gui.map.map_legend import NDVILegend
from app.core.resource_path_config import resource_path


class MapControls(QWidget):
    """Navigation and view mode controls for the map viewer."""
    
    def __init__(self, translations, current_language="PL"):
        super().__init__()
        self.translations = translations
        self.current_language = current_language
        self.setObjectName("MapTopBar")
        self._init_ui()
    
    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(8)
        
        nav_container = self._create_navigation_controls()
        view_mode_container = self._create_view_mode_controls()
        bg_mode_container = self._create_background_mode_controls()
        lang_container = self._create_language_controls()
        
        self.ndvi_legend = NDVILegend(button_height=44)
        self.ndvi_legend.hide()
        
        layout.addWidget(nav_container)
        layout.addStretch()
        layout.addWidget(view_mode_container)
        layout.addSpacing(20)
        layout.addWidget(bg_mode_container)
        layout.addSpacing(30)
        layout.addWidget(self.ndvi_legend)
        layout.addStretch()
        layout.addWidget(lang_container)
    
    def _create_navigation_controls(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        
        self.btn_zoom_in = self._create_button(
            "MapNavButton", 
            self.translations[self.current_language]["zoom_in"],
            "app/resources/icons/zoom_in.png", 
            "+", 
            (44, 44), 
            (20, 20)
        )
        
        self.btn_zoom_out = self._create_button(
            "MapNavButton",
            self.translations[self.current_language]["zoom_out"],
            "app/resources/icons/zoom_out.png",
            "-",
            (44, 44),
            (20, 20)
        )
        
        self.btn_fit = self._create_button(
            "MapNavButton",
            self.translations[self.current_language]["fit_view"],
            "app/resources/icons/fit_view.png",
            "⊡",
            (44, 44),
            (20, 20)
        )
        
        self.zoom_label = QLabel("100%")
        self.zoom_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 12px;
                font-weight: 700;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a2a1a, stop:0.5 #1f2f1f, stop:1 #1a2a1a);
                border-radius: 10px;
                padding: 6px 12px;
                border: 2px solid #3a5a3a;
            }
        """)
        self.zoom_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        
        layout.addWidget(self.btn_zoom_in)
        layout.addWidget(self.btn_zoom_out)
        layout.addWidget(self.btn_fit)
        layout.addWidget(self.zoom_label)
        
        return container
    
    def _create_view_mode_controls(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        self.btn_rgb = QPushButton("RGB")
        self.btn_rgb.setObjectName("ViewModeButton")
        self.btn_rgb.setCheckable(True)
        self.btn_rgb.setChecked(True)
        self.btn_rgb.setEnabled(False)
        self.btn_rgb.setFixedSize(55, 44)
        
        self.btn_ndvi = QPushButton("NDVI")
        self.btn_ndvi.setObjectName("ViewModeButton")
        self.btn_ndvi.setCheckable(True)
        self.btn_ndvi.setEnabled(False)
        self.btn_ndvi.setFixedSize(55, 44)
        
        layout.addWidget(self.btn_rgb)
        layout.addWidget(self.btn_ndvi)
        
        return container
    
    def _create_background_mode_controls(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        self.bg_label = QLabel(self.translations[self.current_language]["background"] + ":")
        self.bg_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 11px;
                font-weight: 700;
                padding: 0px 4px;
            }
        """)
        self.bg_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        
        self.btn_bg_yes = QPushButton(self.translations[self.current_language]["bg_yes"])
        self.btn_bg_yes.setObjectName("ViewModeButton")
        self.btn_bg_yes.setCheckable(True)
        self.btn_bg_yes.setChecked(True)
        self.btn_bg_yes.setEnabled(False)
        self.btn_bg_yes.setFixedSize(55, 44)
        
        self.btn_bg_no = QPushButton(self.translations[self.current_language]["bg_no"])
        self.btn_bg_no.setObjectName("ViewModeButton")
        self.btn_bg_no.setCheckable(True)
        self.btn_bg_no.setEnabled(False)
        self.btn_bg_no.setFixedSize(55, 44)
        
        layout.addWidget(self.bg_label)
        layout.addWidget(self.btn_bg_yes)
        layout.addWidget(self.btn_bg_no)
        
        return container
    
    def _create_language_controls(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        
        self.btn_pl = self._create_button(
            "FlagButton",
            "",
            "app/resources/icons/lang_pl.png",
            "PL",
            (45, 45),
            (45, 45)
        )
        
        self.btn_en = self._create_button(
            "FlagButton",
            "",
            "app/resources/icons/lang_en.png",
            "EN",
            (44, 44),
            (45, 45)
        )
        
        layout.addWidget(self.btn_pl)
        layout.addWidget(self.btn_en)
        
        return container
    
    def _create_button(self, object_name, tooltip, icon_path, fallback_text, size, icon_size):
        button = QPushButton()
        button.setObjectName(object_name)
        button.setToolTip(tooltip)
        button.setFixedSize(*size)
        
        try:
            icon = QIcon(str(resource_path(icon_path)))
            if not icon.isNull():
                button.setIcon(icon)
                button.setIconSize(QSize(*icon_size))
            else:
                button.setText(fallback_text)
        except:
            button.setText(fallback_text)
        
        return button
    
    def update_zoom_label(self, zoom_level):
        self.zoom_label.setText(f"{int(zoom_level * 100)}%")
    
    def update_translations(self, language):
        self.current_language = language
        self.btn_zoom_in.setToolTip(self.translations[language]["zoom_in"])
        self.btn_zoom_out.setToolTip(self.translations[language]["zoom_out"])
        self.btn_fit.setToolTip(self.translations[language]["fit_view"])
        self.btn_bg_yes.setText(self.translations[language]["bg_yes"])
        self.btn_bg_no.setText(self.translations[language]["bg_no"])
        self.bg_label.setText(self.translations[language]["background"] + ":")
    
    def set_navigation_enabled(self, enabled):
        self.btn_zoom_in.setEnabled(enabled)
        self.btn_zoom_out.setEnabled(enabled)
        self.btn_fit.setEnabled(enabled)
    
    def set_view_mode_enabled(self, enabled):
        self.btn_rgb.setEnabled(enabled)
        self.btn_ndvi.setEnabled(enabled)
    
    def set_background_mode_enabled(self, enabled):
        self.btn_bg_yes.setEnabled(enabled)
        self.btn_bg_no.setEnabled(enabled)
    
    def show_ndvi_legend(self, show):
        if show:
            self.ndvi_legend.show()
        else:
            self.ndvi_legend.hide()
    
    def set_view_mode(self, mode):
        if mode == "RGB":
            self.btn_rgb.setChecked(True)
            self.btn_ndvi.setChecked(False)
        else:
            self.btn_rgb.setChecked(False)
            self.btn_ndvi.setChecked(True)
    
    def set_background_mode(self, mode):
        if mode == "YES":
            self.btn_bg_yes.setChecked(True)
            self.btn_bg_no.setChecked(False)
        else:
            self.btn_bg_yes.setChecked(False)
            self.btn_bg_no.setChecked(True)
