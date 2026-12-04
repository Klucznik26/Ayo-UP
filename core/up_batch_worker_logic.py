from PySide6.QtCore import QObject, Signal, Slot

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
