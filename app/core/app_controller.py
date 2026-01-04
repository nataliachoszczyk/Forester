"""Application controller coordinating GUI and business logic."""

import logging
import os
import shutil

from PIL import Image
from PySide6.QtCore import QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QDialog, QMessageBox

from app.gui.dialogs.file_selector_window import FileSelectorWindow
from app.gui.dialogs.loading_screen import LoadingScreen
from app.gui.dialogs.results_window import show_results_window
from app.core.workers import DataLoadWorker, AnalysisWorker, ReportWorker

logger = logging.getLogger(__name__)


class AppController:
    """Coordinate data import, analysis execution, and reporting."""
    
    def __init__(self, main_window=None):
        self.main_window = main_window
        self.current_map = None
        self.input_file_path = None
        self.output_dir = None
        self.loading_screen = None
        self.worker = None
    
    def _show_error_dialog(self, title: str, error_msg: str):
        from PySide6.QtWidgets import QTextEdit
        msg_box = QMessageBox(self.main_window)
        msg_box.setWindowTitle(title)
        msg_box.setText("An error occurred:")
        msg_box.setIcon(QMessageBox.Critical)
        
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setPlainText(error_msg)
        text_edit.setMinimumWidth(600)
        text_edit.setMinimumHeight(300)
        
        layout = msg_box.layout()
        layout.addWidget(text_edit, 1, 0, 1, layout.columnCount())
        
        msg_box.exec()
    
    def get_language(self):
        try:
            if self.main_window and hasattr(self.main_window, 'left_panel'):
                return self.main_window.left_panel.current_language
        except Exception:
            pass
        return "PL"
    
    def import_data(self):
        """Open file selector dialog and start data import worker."""
        parent = self.main_window if self.main_window else None
        language = self.get_language()

        selector = FileSelectorWindow(parent=parent, language=language)
        if selector.exec() != QDialog.DialogCode.Accepted:
            return
        
        self.input_file_path = selector.input_path
        self.output_dir = selector.output_path
        
        loading_msg = "Ładowanie danych..." if language == "PL" else "Loading data..."
        self.loading_screen = LoadingScreen(parent=self.main_window, message=loading_msg)
        self.loading_screen.show()
        
        QTimer.singleShot(100, lambda: self._start_data_load())
    
    def _start_data_load(self):
        self.worker = DataLoadWorker(self.input_file_path, self.output_dir)
        self.worker.finished.connect(self._on_data_loaded)
        self.worker.error.connect(self._on_data_load_error)
        self.worker.start()
    
    def _on_data_loaded(self, current_map, pixmap):
        logger.info("AppController: data loaded for %s", getattr(current_map, 'path', 'unknown'))
        self.current_map = current_map
        
        if self.main_window:
            self.main_window.original_pixmap = pixmap
            self.main_window.processed_pixmap = None
            if hasattr(self.main_window, 'map_viewer'):
                self.main_window.map_viewer.set_orthophotomap(current_map)
                self.main_window.map_viewer.enable_view_mode_buttons()
            self.main_window.display_map(pixmap)
            
            filename = os.path.basename(self.input_file_path)
            filesize_bytes = os.path.getsize(self.input_file_path)
            filesize_mb = filesize_bytes / (1024 * 1024)
            self.main_window.set_file_info(filename, filesize_mb)
        
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen = None
    
    def _on_data_load_error(self, error_msg):
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen = None
        logger.error("AppController: data load error")
        self._show_error_dialog("Data Import Error", error_msg)
    
    def run_analysis(self):
        """Start model prediction and tree detection analysis."""
        logger.info("AppController: run_analysis requested")
        if not self.current_map:
            QMessageBox.warning(self.main_window, "No Data", "Please import a map first.")
            return
        
        language = self.get_language()
        
        loading_msg = "Analiza w toku..." if language == "PL" else "Analysis in progress..."
        self.loading_screen = LoadingScreen(parent=self.main_window, message=loading_msg)
        self.loading_screen.show()
        
        QTimer.singleShot(100, lambda: self._start_analysis())
    
    def _start_analysis(self):
        logger.info("AppController: starting AnalysisWorker")
        self.worker = AnalysisWorker(self.current_map, self.output_dir)
        self.worker.finished.connect(self._on_analysis_finished)
        self.worker.error.connect(self._on_analysis_error)
        self.worker.start()
    
    def _on_analysis_finished(self, analysis, pixmap_rgb, pixmap_ndvi_plain, pixmap_ndvi_labeled, pixmap_rgb_no_bg, pixmap_ndvi_no_bg):
        logger.info("AppController: analysis finished, trees=%s", getattr(analysis, 'trees', 0))
        self.analysis = analysis
        self.main_window.processed_pixmap = pixmap_rgb
        self.main_window.processed_pixmap_no_bg = pixmap_rgb_no_bg
        self.main_window.processed_ndvi_pixmap_plain = pixmap_ndvi_plain
        self.main_window.processed_ndvi_pixmap = pixmap_ndvi_labeled
        self.main_window.processed_ndvi_pixmap_no_bg = pixmap_ndvi_no_bg

        self._save_all_outputs()

        if hasattr(self.main_window, 'map_viewer'):
            if pixmap_ndvi_labeled is not None:
                self.main_window.map_viewer.ndvi_pixmap = pixmap_ndvi_labeled
            if pixmap_ndvi_no_bg is not None:
                self.main_window.map_viewer.ndvi_pixmap_no_bg = pixmap_ndvi_no_bg
            self.main_window.map_viewer.enable_background_mode_buttons()

        target_view = None
        if hasattr(self.main_window, 'map_viewer'):
            view_mode = getattr(self.main_window.map_viewer, 'current_view_mode', 'RGB')
            bg_mode = getattr(self.main_window.map_viewer, 'current_background_mode', 'YES')
            
            if view_mode == "RGB":
                if bg_mode == "YES":
                    target_view = pixmap_rgb
                else:
                    target_view = pixmap_rgb_no_bg or pixmap_rgb
            else:
                if bg_mode == "YES":
                    target_view = pixmap_ndvi_labeled or pixmap_rgb
                else:
                    target_view = pixmap_ndvi_no_bg or pixmap_ndvi_labeled or pixmap_rgb
        else:
            target_view = pixmap_rgb

        self.main_window.display_map(target_view)

        if hasattr(self.main_window, 'map_viewer'):
            self.main_window.map_viewer.primary_pixmap = pixmap_rgb
        
        if hasattr(self.main_window, 'left_panel'):
            self.main_window.left_panel.set_analysis_status()
        
        if hasattr(self.main_window, 'map_viewer'):
            self.main_window.map_viewer.show_ndvi_info()
        
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen = None
    
    def _on_analysis_error(self, error_msg):
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen = None
        logger.error("AppController: analysis error: %s", error_msg)
        self._show_error_dialog("Analysis Error", error_msg)

    def show_results(self):
        """Display results window with detected trees."""
        logger.info("AppController: opening results window")
        if not hasattr(self, 'analysis') or self.analysis is None:
            QMessageBox.warning(
                self.main_window,
                "No Results",
                "Please run analysis first."
            )
            return

        language = self.get_language()
        trees = getattr(self.analysis, 'trees', 0)
        area = getattr(self.analysis, 'area_ha', 0)
        density = getattr(self.analysis, 'trees_per_ha', None)
        tree_metrics = getattr(self.analysis, 'tree_metrics', None)

        selected_tree_ids = show_results_window(
            parent=self.main_window,
            trees=trees,
            area=area,
            density=density,
            tree_metrics=tree_metrics,
            language=language
        )
        
        if selected_tree_ids is not None:
            self.analysis.filter_and_visualize(selected_tree_ids)
            self._update_filtered_visualizations()
            self._save_selected_outputs(selected_tree_ids)
    
    def _update_filtered_visualizations(self):
        logger.info("AppController: update filtered visualizations")
        filtered_rgb = self.analysis.masks_overlay_image
        h, w, _ = filtered_rgb.shape
        qimg = QImage(filtered_rgb.data, w, h, 3*w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)
        self.main_window.processed_pixmap = pixmap
        
        if self.analysis.masks_overlay_image_no_bg is not None:
            rgb_no_bg = self.analysis.masks_overlay_image_no_bg
            h_nb, w_nb, _ = rgb_no_bg.shape
            qimg_no_bg = QImage(rgb_no_bg.data, w_nb, h_nb, 3*w_nb, QImage.Format_RGB888)
            pixmap_no_bg = QPixmap.fromImage(qimg_no_bg)
            self.main_window.processed_pixmap_no_bg = pixmap_no_bg
        
        if self.analysis.masks_overlay_ndvi_image is not None:
            ndvi_img = self.analysis.masks_overlay_ndvi_image
            h2, w2, _ = ndvi_img.shape
            qimg_ndvi = QImage(ndvi_img.data, w2, h2, 3*w2, QImage.Format_RGB888)
            pixmap_ndvi_labeled = QPixmap.fromImage(qimg_ndvi)
            self.main_window.processed_ndvi_pixmap = pixmap_ndvi_labeled
        
        if self.analysis.masks_overlay_ndvi_image_no_bg is not None:
            try:
                ndvi_no_bg = self.analysis.masks_overlay_ndvi_image_no_bg
                h_ndvi_nb, w_ndvi_nb, _ = ndvi_no_bg.shape
                qimg_ndvi_no_bg = QImage(ndvi_no_bg.data, w_ndvi_nb, h_ndvi_nb, 3*w_ndvi_nb, QImage.Format_RGB888)
                pixmap_ndvi_no_bg = QPixmap.fromImage(qimg_ndvi_no_bg)
                self.main_window.processed_ndvi_pixmap_no_bg = pixmap_ndvi_no_bg
            except Exception as e:
                logger.warning("Error converting NDVI no_bg to pixmap: %s", e)
        
        if hasattr(self.main_window, 'map_viewer'):
            self.main_window.map_viewer.primary_pixmap = pixmap
            self.main_window.map_viewer._refresh_display()

    def _array_to_pixmap(self, arr):
        if arr is None:
            return None
        h, w, _ = arr.shape
        qimg = QImage(arr.data, w, h, 3*w, QImage.Format_RGB888)
        return QPixmap.fromImage(qimg)

    def _ensure_output_subdir(self, name: str):
        path = os.path.join(self.output_dir, name)
        os.makedirs(path, exist_ok=True)
        return path

    def _save_all_outputs(self):
        if not self.output_dir or not hasattr(self, 'analysis'):
            return
        logger.info("AppController: saving all outputs to %s", self.output_dir)
        out_dir = self._ensure_output_subdir("outputs_all")
        try:
            if self.main_window.original_pixmap is not None:
                self.main_window.original_pixmap.save(os.path.join(out_dir, "input_image.png"))
            
            if getattr(self.main_window, 'processed_ndvi_pixmap_plain', None) is not None:
                self.main_window.processed_ndvi_pixmap_plain.save(os.path.join(out_dir, "ndvi_image.png"))
            
            Image.fromarray(self.analysis.masks_overlay_image_all).save(os.path.join(out_dir, "labeled_image.png"))
            Image.fromarray(self.analysis.masks_overlay_image_no_bg_all).save(os.path.join(out_dir, "rgb_no_bg.png"))
            if getattr(self.analysis, 'masks_overlay_ndvi_image_all', None) is not None:
                Image.fromarray(self.analysis.masks_overlay_ndvi_image_all).save(os.path.join(out_dir, "ndvi_labeled.png"))
            if getattr(self.analysis, 'masks_overlay_ndvi_image_no_bg_all', None) is not None:
                Image.fromarray(self.analysis.masks_overlay_ndvi_image_no_bg_all).save(os.path.join(out_dir, "ndvi_no_bg.png"))
            if getattr(self.analysis, 'tree_metrics', None) is not None:
                self.analysis.tree_metrics.to_csv(os.path.join(out_dir, "tree_metrics_all.csv"), index=False)
        except Exception as e:
            logger.exception("Error saving all outputs")

    def _save_selected_outputs(self, selected_tree_ids):
        if not self.output_dir or not hasattr(self, 'analysis'):
            return
        out_dir = self._ensure_output_subdir("outputs_selected")
        try:
            Image.fromarray(self.analysis.masks_overlay_image).save(os.path.join(out_dir, "labeled_image.png"))
            if getattr(self.analysis, 'masks_overlay_image_no_bg', None) is not None:
                Image.fromarray(self.analysis.masks_overlay_image_no_bg).save(os.path.join(out_dir, "rgb_no_bg.png"))
            if getattr(self.analysis, 'masks_overlay_ndvi_image', None) is not None:
                Image.fromarray(self.analysis.masks_overlay_ndvi_image).save(os.path.join(out_dir, "ndvi_labeled.png"))
            if getattr(self.analysis, 'masks_overlay_ndvi_image_no_bg', None) is not None:
                Image.fromarray(self.analysis.masks_overlay_ndvi_image_no_bg).save(os.path.join(out_dir, "ndvi_no_bg.png"))
            if getattr(self.analysis, 'tree_metrics_selected', None) is not None:
                self.analysis.tree_metrics_selected.to_csv(os.path.join(out_dir, "tree_metrics_selected.csv"), index=False)
        except Exception as e:
            logger.exception("Error saving selected outputs")
    
    def export_report(self):
        """Export a PDF report from cached results and saved images."""
        pixmap_input = self.main_window.original_pixmap
        pixmap_labeled = self.main_window.processed_pixmap
        pixmap_ndvi_plain = getattr(self.main_window, 'processed_ndvi_pixmap_plain', None)
        pixmap_rgb_no_bg = getattr(self.main_window, 'processed_pixmap_no_bg', None)
        pixmap_ndvi_labeled = getattr(self.main_window, 'processed_ndvi_pixmap', None)
        pixmap_ndvi_no_bg = getattr(self.main_window, 'processed_ndvi_pixmap_no_bg', None)

        if pixmap_input is None or pixmap_labeled is None:
            QMessageBox.warning(
                self.main_window,
                "Missing Images",
                "Images are not available for exporting."
            )
            return

        if not self.output_dir:
            QMessageBox.warning(self.main_window, "Missing Output Folder", 
                              "No output folder recorded. Please run analysis first.")
            return

        language = self.get_language()
        
        loading_msg = "Generowanie raportu..." if language == "PL" else "Generating report..."
        self.loading_screen = LoadingScreen(parent=self.main_window, message=loading_msg)
        self.loading_screen.show()
        
        QTimer.singleShot(100, lambda: self._start_report_generation(pixmap_input, pixmap_labeled, 
                                                                      pixmap_ndvi_plain, pixmap_rgb_no_bg, 
                                                                      pixmap_ndvi_labeled, pixmap_ndvi_no_bg, language))
    
    def _start_report_generation(self, pixmap_input, pixmap_labeled, pixmap_ndvi_plain, pixmap_rgb_no_bg, pixmap_ndvi_labeled, pixmap_ndvi_no_bg, language):
        outputs_all_dir = os.path.join(self.output_dir, "outputs_all")
        outputs_selected_dir = os.path.join(self.output_dir, "outputs_selected")
        
        image_paths_all = {}
        image_paths_selected = {}
        
        for name in ["input_image", "ndvi_image", "labeled_image", "rgb_no_bg", "ndvi_labeled", "ndvi_no_bg"]:
            path = os.path.join(outputs_all_dir, f"{name}.png")
            if os.path.exists(path):
                image_paths_all[name] = path
        
        for name in ["labeled_image", "rgb_no_bg", "ndvi_labeled", "ndvi_no_bg"]:
            path = os.path.join(outputs_selected_dir, f"{name}.png")
            if os.path.exists(path):
                image_paths_selected[name] = path

        self.worker = ReportWorker(
            self.output_dir, language, self.analysis,
            image_paths_all=image_paths_all,
            image_paths_selected=image_paths_selected,
            tree_metrics_all=getattr(self.analysis, 'tree_metrics', None),
            tree_metrics_selected=getattr(self.analysis, 'tree_metrics_selected', None)
        )
        self.worker.finished.connect(self._on_report_finished)
        self.worker.error.connect(self._on_report_error)
        self.worker.start()
        logger.info("AppController: started ReportWorker")
    
    def _on_report_finished(self, pdf_path):
        logger.info("AppController: report finished at %s", pdf_path)
        if hasattr(self.main_window, 'left_panel'):
            self.main_window.left_panel.set_report_status()
        
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen = None
        
        language = self.get_language()
        msg = f"Raport zapisany: {pdf_path}" if language == "PL" else f"Report saved: {pdf_path}"
        QMessageBox.information(self.main_window, "Success", msg)
        try:
            self.clean_up()
        except Exception:
            logging.exception("AppController: error during post-report cleanup")
    
    def _on_report_error(self, error_msg):
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen = None
        logger.error("AppController: report error: %s", error_msg)
        self._show_error_dialog("Report Generation Error", error_msg)

    def clean_up(self):
        logger.info("AppController: cleaning up resources")
        try:
            if self.output_dir:
                ortho_output_dir = os.path.join(self.output_dir, '.orthophoto_output')
                prediction_output_dir = os.path.join(self.output_dir, '.prediction_results')
                if os.path.exists(ortho_output_dir):
                    shutil.rmtree(ortho_output_dir)
                if os.path.exists(prediction_output_dir):
                    shutil.rmtree(prediction_output_dir)
        except Exception as e:
            logger.exception("Error during cleanup")