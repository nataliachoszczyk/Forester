"""Application entry point."""

import sys
import os
import platform

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from app.core.logging_setup import setup_project_logging
from app.gui.main_window import MainWindow
from app.core.path_config import resource_path

setup_project_logging()

def main():
    if platform.system() == "Windows":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Forester.App")

    app = QApplication(sys.argv)
    
    icon_path = "app/resources/app_logo.png"
    app.setWindowIcon(QIcon(str(resource_path(icon_path))))

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
