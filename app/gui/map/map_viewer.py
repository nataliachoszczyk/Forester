"""Map viewer with zoom and pan controls."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QGraphicsView, QGraphicsScene, QLabel
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QCursor, QColor
from app.gui.map.map_controls import MapControls


class MapViewer(QWidget):
    """Interactive map display with RGB/NDVI support."""

    def __init__(self):
        super().__init__()
        self.current_pixmap = None
        self.primary_pixmap = None
        self.ndvi_pixmap = None
        self.zoom_level = 1.0
        self.orthophotomap = None
        self.current_view_mode = "RGB"
        self.current_background_mode = "YES"
        
        self._init_translations()
        self._init_ui()
        self._apply_styles()
    
    def _init_translations(self):
        self.translations = {
            "PL": {
                "zoom_in": "Przybliż mapę (Zoom In)",
                "zoom_out": "Oddal mapę (Zoom Out)",
                "fit_view": "Dopasuj widok do mapy (Fit View)",
                "lang_pl_tooltip": "Polski",
                "lang_en_tooltip": "English",
                "rgb": "RGB",
                "ndvi": "NDVI",
                "bg_yes": "TAK",
                "bg_no": "NIE",
                "background": "Tło",
                "ndvi_info": "Oznaczenia drzew: Zielone NDVI ≥ 0.6, Żółte 0.55-0.6, Czerwone < 0.55",
            },
            "EN": {
                "zoom_in": "Zoom in the map (Zoom In)",
                "zoom_out": "Zoom out the map (Zoom Out)",
                "fit_view": "Fit view to map (Fit View)",
                "lang_pl_tooltip": "Polish",
                "lang_en_tooltip": "English",
                "rgb": "RGB",
                "ndvi": "NDVI",
                "bg_yes": "YES",
                "bg_no": "NO",
                "background": "Background",
                "ndvi_info": "Tree markers: Green NDVI ≥ 0.6, Yellow 0.55-0.6, Red < 0.55",
            }
        }
        self.current_language = "PL"
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        view_container = QWidget()
        view_layout = QVBoxLayout(view_container)
        view_layout.setContentsMargins(8, 8, 8, 8)
        view_layout.setSpacing(8)
        
        self.controls = MapControls(self.translations, self.current_language)
        self._connect_control_signals()
        
        map_frame = self._create_graphics_view()
        
        view_layout.addWidget(self.controls)
        view_layout.addWidget(map_frame, 1)
        layout.addWidget(view_container)
        
        self.ndvi_info_label = QLabel()
        self.ndvi_info_label.setObjectName("NDVIInfoLabel")
        self.ndvi_info_label.setAlignment(Qt.AlignCenter)
        self.ndvi_info_label.setMinimumHeight(20)
        self.ndvi_info_label.setText("")
        layout.addWidget(self.ndvi_info_label)
    
    def _create_graphics_view(self):
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setRenderHint(QPainter.SmoothPixmapTransform)
        self.view.setDragMode(QGraphicsView.ScrollHandDrag)
        self.view.setCursor(QCursor(Qt.OpenHandCursor))
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        self.scene.setBackgroundBrush(QColor("#090909"))
        
        map_frame = QWidget()
        map_frame.setObjectName("MapViewContainer")
        map_frame_layout = QVBoxLayout(map_frame)
        map_frame_layout.setContentsMargins(12, 12, 12, 12)
        map_frame_layout.setSpacing(6)
        map_frame_layout.addWidget(self.view)
        
        return map_frame
    
    def _connect_control_signals(self):
        self.controls.btn_zoom_in.clicked.connect(self.zoom_in)
        self.controls.btn_zoom_out.clicked.connect(self.zoom_out)
        self.controls.btn_fit.clicked.connect(self.fit_to_view)
        self.controls.btn_rgb.clicked.connect(lambda: self.switch_view_mode("RGB"))
        self.controls.btn_ndvi.clicked.connect(lambda: self.switch_view_mode("NDVI"))
        self.controls.btn_bg_yes.clicked.connect(lambda: self.switch_background_mode("YES"))
        self.controls.btn_bg_no.clicked.connect(lambda: self.switch_background_mode("NO"))
    
    def _apply_styles(self):
        stylesheet = """
            QWidget#MapViewContainer {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0d0d0d, stop:0.5 #101010, stop:1 #0d0d0d);
                border: 1px solid #4a6a4a;
                border-radius: 10px;
            }
            
            QGraphicsView {
                background-color: #090909;
                border: none;
                border-radius: 16px;
            }
            
            QScrollBar:vertical {
                background-color: #131313;
                width: 15px;
                border: none;
                border-radius: 7px;
            }
            
            QScrollBar::handle:vertical {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3a4a3a, stop:0.5 #4a5a4a, stop:1 #3a4a3a);
                border-radius: 7px;
                margin: 2px;
                min-height: 35px;
            }
            
            QScrollBar:horizontal {
                background-color: #131313;
                height: 15px;
                border: none;
                border-radius: 7px;
            }
            
            QScrollBar::handle:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3a4a3a, stop:0.5 #4a5a4a, stop:1 #3a4a3a);
                border-radius: 7px;
                margin: 2px;
                min-width: 35px;
            }
            
            QPushButton#MapNavButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1d2d1d, stop:0.5 #1a2a1a, stop:1 #172717);
                border: 2px solid #3a4a3a;
                border-radius: 12px;
                padding: 10px;
                color: #8BAC4F;
                font-size: 16px;
                font-weight: bold;
            }
            
            QPushButton#MapNavButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a4a2a, stop:0.5 #274b27, stop:1 #2a4a2a);
                border: 2px solid #6a9950;
                color: #ffffff;
            }
            
            QPushButton#MapNavButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1f3f1f, stop:0.5 #1a3a1a, stop:1 #153015);
                border: 2px solid #8BAC4F;
            }
            
            QPushButton#MapNavButton:disabled {
                background-color: #080808;
                color: #666;
                border: 2px solid #333;
            }

            QPushButton#FlagButton {
                background: transparent;
                border: none;
                padding: 0;
                border-radius: 0;
            }

            QPushButton#FlagButton:hover {
                background: rgba(255, 255, 255, 0.03);
            }
            
            QPushButton#ViewModeButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1d2d1d, stop:0.5 #1a2a1a, stop:1 #172717);
                border: 2px solid #3a4a3a;
                border-radius: 8px;
                padding: 4px;
                color: #8BAC4F;
                font-size: 11px;
                font-weight: bold;
            }
            
            QPushButton#ViewModeButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a4a2a, stop:0.5 #274b27, stop:1 #2a4a2a);
                border: 2px solid #6a9950;
                color: #ffffff;
            }
            
            QPushButton#ViewModeButton:checked {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a5a2a, stop:0.5 #2a6a2a, stop:1 #2a5a2a);
                border: 2px solid #8BAC4F;
                color: #ffffff;
            }
            
            QPushButton#ViewModeButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1f3f1f, stop:0.5 #1a3a1a, stop:1 #153015);
                border: 2px solid #8BAC4F;
            }
            
            QPushButton#ViewModeButton:disabled {
                background-color: #080808;
                color: #666;
                border: 2px solid #333;
            }
            
            QLabel#NDVIInfoLabel {
                background-color: transparent;
                color: #a0a0a0;
                font-size: 11px;
                padding: 4px;
            }
        """
        self.setStyleSheet(stylesheet)

    def set_main_window(self, main_window):
        """
        Establishes bidirectional reference with MainWindow for accessing processed pixmaps
        and enabling language switch controls.
        """
        self.main_window = main_window
        self.lang_translations = getattr(self.main_window, "translations", None)
        
        self.controls.btn_pl.clicked.connect(lambda: self.main_window.set_language("PL"))
        self.controls.btn_en.clicked.connect(lambda: self.main_window.set_language("EN"))
    
    def set_orthophotomap(self, orthophotomap):
        self.orthophotomap = orthophotomap
        self.ndvi_pixmap = None
    
    def display_map(self, pixmap, update_primary: bool = True, keep_view: bool = False):
        """
        Renders pixmap in graphics scene with configurable viewport behavior.
        Controls whether to update primary reference and preserve current zoom/pan state.
        """
        if update_primary:
            self.primary_pixmap = pixmap
        self.current_pixmap = pixmap

        prev_center = None
        prev_transform = None
        if keep_view:
            prev_center = self.view.mapToScene(self.view.viewport().rect().center())
            prev_transform = self.view.transform()

        self.scene.clear()
        self.scene.addPixmap(pixmap)
        self.scene.setSceneRect(QRectF(pixmap.rect()))

        if keep_view and prev_transform is not None:
            self.view.setTransform(prev_transform)
            if prev_center is not None:
                self.view.centerOn(prev_center)
        else:
            self.fit_to_view()
            self.zoom_level = 1.0
            self._update_zoom_label()

        self.controls.set_navigation_enabled(True)
    
    def zoom_in(self):
        self.zoom_level *= 1.15
        self.view.scale(1.15, 1.15)
        self._update_zoom_label()
    
    def zoom_out(self):
        self.zoom_level /= 1.15
        self.view.scale(1/1.15, 1/1.15)
        self._update_zoom_label()
    
    def fit_to_view(self):
        if self.current_pixmap:
            self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
            self.zoom_level = 1.0
            self._update_zoom_label()
    
    def _update_zoom_label(self):
        self.controls.update_zoom_label(self.zoom_level)
    
    def update_translations(self, language):
        """
        Refreshes all UI text elements to match selected language (PL/EN).
        Propagates language change to child controls and tooltips.
        """
        self.current_language = language
        self.controls.update_translations(language)
        self.ndvi_info_label.setText(self.translations[language]["ndvi_info"])
        
        try:
            if hasattr(self, 'lang_translations') and self.lang_translations:
                self.controls.btn_pl.setToolTip(self.lang_translations["PL"]["lang_pl_tooltip"])
                self.controls.btn_en.setToolTip(self.lang_translations["EN"]["lang_en_tooltip"])
        except Exception:
            pass
    
    def switch_view_mode(self, mode):
        """
        Toggles between RGB and NDVI visualization modes.
        Updates control button states, shows/hides NDVI legend, and refreshes display.
        """
        self.current_view_mode = mode
        self.controls.set_view_mode(mode)
        self.controls.show_ndvi_legend(mode == "NDVI")
        self._refresh_display()
    
    def switch_background_mode(self, mode):
        """
        Controls background visibility in segmentation overlay.
        Switches between full background (YES) and masked-only view (NO).
        """
        self.current_background_mode = mode
        self.controls.set_background_mode(mode)
        self._refresh_display()
    
    def _refresh_display(self):
        if not hasattr(self, 'main_window') or not self.main_window:
            return
        
        target_pixmap = self._get_target_pixmap()
        
        if target_pixmap is None:
            target_pixmap = self._generate_fallback_pixmap()
        
        if target_pixmap:
            self.display_map(target_pixmap, update_primary=False, keep_view=True)
    
    def _get_target_pixmap(self):
        if self.current_view_mode == "RGB":
            if self.current_background_mode == "YES":
                return getattr(self.main_window, 'processed_pixmap', None) or self.primary_pixmap
            else:
                return getattr(self.main_window, 'processed_pixmap_no_bg', None)
        else:
            if self.current_background_mode == "YES":
                return getattr(self.main_window, 'processed_ndvi_pixmap', None) or self.ndvi_pixmap
            else:
                return getattr(self.main_window, 'processed_ndvi_pixmap_no_bg', None)
    
    def _generate_fallback_pixmap(self):
        if self.current_view_mode == "NDVI":
            try:
                if self.ndvi_pixmap is None and self.orthophotomap:
                    self.ndvi_pixmap = self.orthophotomap.get_ndvi_qpixmap()
                return self.ndvi_pixmap
            except Exception as e:
                print(f"Error displaying NDVI: {e}")
                return self.primary_pixmap or self.current_pixmap
        else:
            return self.primary_pixmap or self.current_pixmap
    
    def enable_view_mode_buttons(self):
        self.controls.set_view_mode_enabled(True)
    
    def disable_view_mode_buttons(self):
        self.controls.set_view_mode_enabled(False)
    
    def enable_background_mode_buttons(self):
        self.controls.set_background_mode_enabled(True)
    
    def disable_background_mode_buttons(self):
        self.controls.set_background_mode_enabled(False)
    
    def show_ndvi_info(self):
        self.ndvi_info_label.setText(self.translations[self.current_language]["ndvi_info"])
    
    def hide_ndvi_info(self):
        self.ndvi_info_label.setText("")
    
    def set_nav_enabled(self, enabled):
        self.controls.set_navigation_enabled(enabled)
