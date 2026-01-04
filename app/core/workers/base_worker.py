"""Base worker class for background thread operations."""

import logging
import time
from PySide6.QtCore import QThread, Signal

logger = logging.getLogger(__name__)


class BaseWorker(QThread):
    """Base class for worker threads with common error handling and timing."""
    
    finished = Signal(object)
    error = Signal(str)
    
    def __init__(self):
        super().__init__()
    
    def format_elapsed_time(self, seconds):
        """Format elapsed time as HH:MM:SS.mmm."""
        h, r = divmod(int(seconds), 3600)
        m, s = divmod(r, 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"
    
    def log_stage_start(self, stage_name, **kwargs):
        """Log stage start with optional parameters."""
        logger.info("="*60)
        logger.info(f"___STARTING_{stage_name}____")
        for key, value in kwargs.items():
            logger.info(f"{key}: {value}")
        logger.info("="*60)
    
    def log_stage_finish(self, stage_name, elapsed):
        """Log stage completion with elapsed time."""
        time_str = self.format_elapsed_time(elapsed)
        logger.info("="*60)
        logger.info(f"___{stage_name}_FINISHED____ time:{time_str}")
        logger.info("="*60 + "\\n")
    
    def log_stage_error(self, stage_name, elapsed, error):
        """Log stage error with elapsed time."""
        time_str = self.format_elapsed_time(elapsed)
        logger.error("="*60)
        logger.error(f"___{stage_name}_FAILED____ time:{time_str}")
        logger.error(f"Error: {error}")
        logger.error("="*60 + "\\n")
