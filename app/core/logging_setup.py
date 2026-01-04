"""Logging setup for the application."""

import sys
import os
import atexit
import logging


class FlushingFileWrapper:
    """Wrapper for file objects that flushes after every write."""
    
    def __init__(self, fp):
        self.fp = fp
    
    def write(self, s):
        self.fp.write(s)
        self.fp.flush()
        return len(s)
    
    def flush(self):
        self.fp.flush()
    
    def isatty(self):
        return False
    
    def __getattr__(self, name):
        return getattr(self.fp, name)


def setup_project_logging(log_filename: str = "log.txt") -> str:
    """
    Setup logging to file and configure root logger.
    Redirects stdout and stderr to log file.
    """
    try:
        proj_log_path = os.path.join(os.getcwd(), log_filename)
        proj_log_fp = open(proj_log_path, "a", buffering=1, encoding="utf-8")
        proj_log_wrapper = FlushingFileWrapper(proj_log_fp)
        sys.stdout = proj_log_wrapper
        sys.stderr = proj_log_wrapper
        
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
            handlers=[logging.StreamHandler(sys.stdout)]
        )
        
        logger = logging.getLogger(__name__)
        logger.info(f"Logging redirected to {proj_log_path}")

        def _close_proj_log():
            try:
                proj_log_fp.flush()
                proj_log_fp.close()
            except Exception:
                pass

        atexit.register(_close_proj_log)
        return proj_log_path
    except Exception as e:
        try:
            print(f"[WARNING] Failed to redirect logging: {e}", file=sys.__stderr__)
        except Exception:
            pass
        return ""
