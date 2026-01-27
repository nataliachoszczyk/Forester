"""Worker for generating PDF reports."""

import csv
import logging
import time
import sys
import os
from PySide6.QtCore import Signal
from app.core.workers.base_worker import BaseWorker
from app.modules.reporting import ReportGenerator

logger = logging.getLogger(__name__)


class ReportWorker(BaseWorker):
    """Generate PDF report on a worker thread."""

    finished = Signal(str)
    
    def __init__(self, output_dir, language, analysis, image_paths_all: dict, image_paths_selected: dict,
                 tree_metrics_all=None, tree_metrics_selected=None):
        super().__init__()
        self.output_dir = output_dir
        self.language = language
        self.analysis = analysis
        self.image_paths_all = image_paths_all
        self.image_paths_selected = image_paths_selected
        self.tree_metrics_all = tree_metrics_all
        self.tree_metrics_selected = tree_metrics_selected
    
    def run(self):
        """Render a complete PDF report using analysis results and saved images."""
        try:
            start_time = time.time()
            self.log_stage_start("REPORT_GENERATION", Output=self.output_dir)
            
            trees_count = getattr(self.analysis, 'trees', 0)
            area = getattr(self.analysis, 'area_ha', 0)
            tree_density = getattr(self.analysis, 'trees_per_ha', None)
            
            rgb_image = getattr(self.analysis, 'rgb_image', None)
            ndvi = getattr(self.analysis, 'ndvi', None)
            
            metadata = None
            try:
                metadata_path = getattr(self.analysis, 'metadata_csv_path', None)
                if metadata_path:
                    metadata = []
                    with open(metadata_path, 'r') as f:
                        reader = csv.DictReader(f)
                        for row in reader:
                            metadata.append({
                                'filename': row.get('filename'),
                                'x_start': int(row.get('x_start', 0)),
                                'y_start': int(row.get('y_start', 0))
                            })
            except Exception as e:
                logger.warning(f"Could not load metadata: {e}")
                metadata = None

            rg = ReportGenerator(output_folder=self.output_dir, language=self.language)
            pdf_path = rg.create_full_report(
                trees_count=trees_count,
                area=area,
                tree_density=tree_density,
                image_paths_all=self.image_paths_all,
                image_paths_selected=self.image_paths_selected,
                tree_metrics_all=self.tree_metrics_all,
                tree_metrics_selected=self.tree_metrics_selected,
                rgb_image=rgb_image,
                ndvi=ndvi,
                metadata=metadata,
                tile_size=1024,
                overlap=0.1
            )
            
            elapsed = time.time() - start_time
            self.log_stage_finish("REPORT", elapsed)
            logger.info(f"PDF: {pdf_path}")
            
            self.finished.emit(pdf_path)
        except Exception as e:
            elapsed = time.time() - start_time
            self.log_stage_error("REPORT", elapsed, e)
            self.error.emit(str(e))
