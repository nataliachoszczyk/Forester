"""Worker for loading and preprocessing orthophotomap data."""

import logging
import time
import os
from PySide6.QtCore import Signal
from app.core.workers.base_worker import BaseWorker
from app.core.resource_path_config import resource_path
from app.modules.import_preprocess.orthophotomap import Orthophotomap

logger = logging.getLogger(__name__)


class DataLoadWorker(BaseWorker):
    """Load orthophotomap data and emit results on a worker thread."""

    finished = Signal(object, object)
    
    def __init__(self, input_path, output_path):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
    
    def run(self):
        """Load TIFF input, preprocess, and emit the resulting map and pixmap."""
        overall_start = time.time()
        try:
            self.log_stage_start("DATA_IMPORT", File=self.input_path)
            
            t0 = time.time()
            pca_model_path = str(resource_path('app/modules/import_preprocess/pca_preprocessing_state.pkl'))
            current_map = Orthophotomap(path=self.input_path, output_path=self.output_path, pca_model_path=pca_model_path)
            t1 = time.time()
            load_elapsed = t1 - t0
            
            current_map.process()
            t2 = time.time()
            prep_elapsed = t2 - t1

            pixmap = current_map.get_qpixmap()

            logger.info(f"[STAGE] IMPORT_LOAD finished time:{self.format_elapsed_time(load_elapsed)}")
            logger.info(f"[STAGE] DATA_PREPARATION finished time:{self.format_elapsed_time(prep_elapsed)}")
            
            overall_elapsed = time.time() - overall_start
            self.log_stage_finish("DATA_IMPORT", overall_elapsed)
            
            self.finished.emit(current_map, pixmap)
        except Exception as e:
            overall_elapsed = time.time() - overall_start
            self.log_stage_error("DATA_IMPORT", overall_elapsed, e)
            self.error.emit(str(e))
