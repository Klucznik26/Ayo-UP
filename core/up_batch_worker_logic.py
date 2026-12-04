from threading import Event

from PySide6.QtCore import QObject, QThread, Signal, Slot

from core.up_batch_logic import BatchLogic


class BatchWorkerLogic(QObject):
    started = Signal(int, int, str)
    item_finished = Signal(int, int, str, str, str)
    finished = Signal(list)

    def __init__(self, paths: list[str], output_dir: str, scale: int):
        super().__init__()
        self._paths = paths
        self._output_dir = output_dir
        self._scale = scale

    @Slot()
    def run(self) -> None:
        try:
            errors = BatchLogic.run(
                self._paths, self._output_dir, self._scale,
                self.started.emit, self.item_finished.emit,
            )
        except Exception as exc:
            errors = [str(exc)]
        self.finished.emit(errors)


class BatchThreadLogic(QThread):
    """Finite blocking batch job.

    The QThread object stays in the owner's thread. No QObject is moved to
    the worker thread or scheduled for deletion while its Python slot runs.
    Only run() executes in the background; all results are queued signals.
    """
    item_started = Signal(int, int, str)
    item_finished = Signal(int, int, str, str, str)
    batch_result = Signal(list)

    def __init__(self, paths, output_dir, scale, parent=None, *, offset=0, total=None, quality=None):
        super().__init__(parent)
        self._paths = list(paths)
        self._output_dir = output_dir
        self._scale = scale
        self._quality = quality
        self._offset = offset
        self._total = total if total is not None else offset + len(paths)
        self._stop = Event()

    def request_stop(self):
        self._stop.set()

    @property
    def stop_requested(self):
        return self._stop.is_set()

    def run(self):
        try:
            errors = BatchLogic.run(
                self._paths, self._output_dir, self._scale,
                lambda i, n, p: self.item_started.emit(i + self._offset, self._total, p),
                lambda i, n, p, out, err: self.item_finished.emit(i + self._offset, self._total, p, out, err),
                should_stop=self._stop.is_set, quality=self._quality,
            )
        except Exception as exc:
            errors = [str(exc)]
        self.batch_result.emit(errors)
