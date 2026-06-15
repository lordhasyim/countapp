"""Entry point for the Filter Counter desktop application."""

import sys

from PyQt5.QtWidgets import QApplication

from core.database import init_db
from ui.main_window import MainWindow


def main() -> int:
    """Initialize the database, launch the main window and run the event loop.

    Returns:
        The application's exit code.
    """
    init_db()

    app = QApplication(sys.argv)
    app.setApplicationName("Filter Counter")
    app.setApplicationVersion("1.0.0")

    window = MainWindow()
    window.show()

    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
