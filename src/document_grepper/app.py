"""Application entry. Starts the PySide6 GUI."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from document_grepper.application import startup
from document_grepper.gui.main_window import MainWindow
from document_grepper.gui.style import STYLE


def main() -> int:
    startup()
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
