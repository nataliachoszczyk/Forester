"""Worker for running model prediction and aggregation."""

import logging
import os
import time
from PySide6.QtCore import Signal
from PySide6.QtGui import QImage, QPixmap
from app.core.workers.base_worker import BaseWorker
from app.core.resource_path_config import resource_path
from app.core.config import TILE_SIZE, TILE_OVERLAP, IOU_THRESHOLD
from app.modules.model.model_pt import Predictor
from app.modules.aggregate.aggregate import Analysis

logger = logging.getLogger(__name__)


class AnalysisWorker(BaseWorker):
    """Run model prediction and aggregation on a worker thread."""

    finished = Signal(object, object, object, object, object, object)
    
    def __init__(self, current_map, output_dir):
        super().__init__()
        self.current_map = current_map
        self.output_dir = output_dir
    
    def run(self):
        """Execute prediction, aggregation, and convert results to pixmaps."""
        try:
            overall_start = time.time()
            self.log_stage_start("ANALYSIS", Output=self.output_dir)
            
            ortho_output_dir = os.path.join(self.output_dir, '.orthophoto_output')
            prediction_output_dir = os.path.join(self.output_dir, 'prediction_results')
            os.makedirs(ortho_output_dir, exist_ok=True)
            os.makedirs(prediction_output_dir, exist_ok=True)
            
            model_start = time.time()
            logger.info("[STAGE] MODEL_PREDICTION starting...")
            model_path = str(resource_path('app/modules/model/model.pt'))
            predictor = Predictor(model_path, output_dir=prediction_output_dir)
            predictor.load_model()
            predictor.predict(ortho_output_dir)
            model_elapsed = time.time() - model_start
            logger.info(f"[STAGE] MODEL_PREDICTION finished time:{model_elapsed:.3f}s")
            logger.info("[STEP] Prediction finished, reading results...")

            predictions_json = os.path.join(prediction_output_dir, 'predictions.json')
            metadata_csv = os.path.join(ortho_output_dir, 'tiles_metadata.csv')

            rgb = self.current_map.get_rgb_numpy()    
            ndvi = self.current_map.get_ndvi_numpy()
            ndvi_rgb = self.current_map.get_ndvi_rgb_numpy()

            agg_start = time.time()
            analysis = Analysis(
                predictions_json_path=predictions_json,
                metadata_csv_path=metadata_csv,
                rgb_image=rgb,
                ndvi=ndvi,
                ndvi_rgb_image=ndvi_rgb,
                tiff_path=self.current_map.path,
                output_dir=self.output_dir,
                tile_size=TILE_SIZE,
                overlap=TILE_OVERLAP,
                iou_thr=IOU_THRESHOLD,
            )
            analysis.run()
            agg_elapsed = time.time() - agg_start
            logger.info(f"[STAGE] AGGREGATION finished time:{agg_elapsed:.3f}s")
            logger.info(f"INFO: AnalysisWorker: analysis.run() completed, trees={getattr(analysis, 'trees', 'unknown')}")

            merged_rgb = analysis.masks_overlay_image
            h, w, _ = merged_rgb.shape
            qimg = QImage(merged_rgb.data, w, h, 3*w, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qimg)

            pixmap_no_bg = None
            if analysis.masks_overlay_image_no_bg is not None:
                rgb_no_bg = analysis.masks_overlay_image_no_bg
                h_nb, w_nb, _ = rgb_no_bg.shape
                qimg_no_bg = QImage(rgb_no_bg.data, w_nb, h_nb, 3*w_nb, QImage.Format_RGB888)
                pixmap_no_bg = QPixmap.fromImage(qimg_no_bg)

            ndvi_pixmap_plain = None
            try:
                ndvi_pixmap_plain = self.current_map.get_ndvi_qpixmap()
            except Exception as e:
                logger.warning(f"Error getting plain NDVI pixmap: {e}")
                ndvi_pixmap_plain = None

            ndvi_pixmap_labeled = None
            if analysis.masks_overlay_ndvi_image is not None:
                ndvi_img = analysis.masks_overlay_ndvi_image
                h2, w2, _ = ndvi_img.shape
                qimg_ndvi = QImage(ndvi_img.data, w2, h2, 3*w2, QImage.Format_RGB888)
                ndvi_pixmap_labeled = QPixmap.fromImage(qimg_ndvi)
            
            ndvi_pixmap_no_bg = None
            if analysis.masks_overlay_ndvi_image_no_bg is not None:
                try:
                    ndvi_no_bg = analysis.masks_overlay_ndvi_image_no_bg
                    h_ndvi_nb, w_ndvi_nb, _ = ndvi_no_bg.shape
                    qimg_ndvi_no_bg = QImage(ndvi_no_bg.data, w_ndvi_nb, h_ndvi_nb, 3*w_ndvi_nb, QImage.Format_RGB888)
                    ndvi_pixmap_no_bg = QPixmap.fromImage(qimg_ndvi_no_bg)
                except Exception as e:
                    logger.warning(f"Error converting NDVI no_bg to pixmap: {e}")
                    ndvi_pixmap_no_bg = None
            
            logger.info("[STEP] Emitting finished signal...")
            overall_elapsed = time.time() - overall_start
            self.log_stage_finish("ANALYSIS", overall_elapsed)
            
            self.finished.emit(analysis, pixmap, ndvi_pixmap_plain, ndvi_pixmap_labeled, pixmap_no_bg, ndvi_pixmap_no_bg)
        except Exception as e:
            overall_elapsed = time.time() - overall_start
            self.log_stage_error("ANALYSIS", overall_elapsed, e)
            self.error.emit(str(e))
