"""Application entry point."""

import sys
from PySide6.QtWidgets import QApplication

from app.core.logging_setup import setup_project_logging
from app.gui.main_window import MainWindow

setup_project_logging()

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
