from __future__ import annotations

from threading import Event

from PySide6.QtCore import QObject, Signal, Slot


class Worker(QObject):
    progressed = Signal(str, int, int)
    finished = Signal(object)

    def __init__(self, fn, cancel: Event) -> None:
        super().__init__()
        self._fn = fn
        self._cancel = cancel

    @Slot()
    def run(self) -> None:
        def progress(message: str, current: int, total: int) -> None:
            self.progressed.emit(message, current, total)

        result = self._fn(self._cancel, progress)
        self.finished.emit(result)
