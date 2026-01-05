"""Application entry point."""

import sys
import ctypes
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from app.core.logging_setup import setup_project_logging
from app.gui.main_window import MainWindow
from app.core.resource_path_config import resource_path

setup_project_logging()

def main():

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Forester.App")

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(resource_path("app/resources/app_logo.ico"))))

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
