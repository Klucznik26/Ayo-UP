"""Embeddable, GUI-independent AyoUP session and asynchronous batch service.

Use from a Qt event loop (QCoreApplication is sufficient for ordinary batches).
The host owns the service for the entire lifetime of any running job.
"""
from PySide6.QtCore import QObject, Qt, Signal, Slot

from core.up_batch_worker_logic import BatchThreadLogic
from core.up_image_upscale_logic import ImageUpscaleLogic
from core.up_session_logic import UpSessionLogic


class UpCore(QObject):
    queue_changed = Signal(object, bool)  # UpSessionState, animate reorder
    selection_changed = Signal(object)    # UpSessionState
    busy_changed = Signal(bool)
    batch_started = Signal(int)
    item_started = Signal(int, int, str)
    item_finished = Signal(int, int, str, str, str)
    batch_finished = Signal(list)
    model_changed = Signal(object)   # updated readiness / UpSessionState

    def __init__(self, parent=None):
        super().__init__(parent)
        self.session = UpSessionLogic()
        self._thread = None
        self._errors = []
        self._results = {}
        self.progress = (0, 0)

    @property
    def busy(self):
        return self._thread is not None

    @property
    def sort_mode(self):
        return self.session.SORT_MODES[self.session.sort_index]

    def state(self):
        return self.session.state()

    def results(self):
        """Snapshot of path -> (output_path, error) for reattaching views."""
        return dict(self._results)

    def preview_paths(self):
        return self.session.get_preview_paths(self.session.current_index)

    @Slot(list)
    def load(self, paths):
        if self.busy or not self.session.load_paths(paths):
            return False
        self._results.clear()
        self.progress = (0, 0)
        state = self.state()
        self.queue_changed.emit(state, False)
        self.selection_changed.emit(state)
        return True

    @Slot()
    def cycle_sort(self):
        if self.busy or len(self.session.input_files) < 2:
            return False
        state = self.session.cycle_sort()
        self.queue_changed.emit(state, True)
        return True

    @Slot(int)
    def select(self, index):
        if self.busy or not 0 <= index < len(self.session.input_files):
            return
        self.selection_changed.emit(self.session.set_current_index(index))

    @Slot(int)
    def step(self, delta):
        if not self.busy and self.session.input_files:
            self.select(max(0, min(len(self.session.input_files)-1,
                                   self.session.current_index + delta)))

    @Slot(int, str)
    def start(self, scale, output_dir):
        state = self.state()
        if self.busy or not state.is_ready_to_run or not output_dir or scale not in (2, 4):
            return False
        self._errors = []
        self.progress = (0, len(state.input_files))
        thread = BatchThreadLogic(state.input_files, output_dir, scale, self)
        self._thread = thread
        queued = Qt.ConnectionType.QueuedConnection
        thread.item_started.connect(self._on_item_started, queued)
        thread.item_finished.connect(self._on_item_finished, queued)
        thread.batch_result.connect(self._on_worker_finished, queued)
        thread.finished.connect(self._on_thread_finished, queued)
        self.busy_changed.emit(True)
        self.batch_started.emit(len(state.input_files))
        thread.start()
        return True

    @Slot(int, int, str)
    def _on_item_started(self, index, total, path):
        if path in self.session.input_files:
            self.session.set_current_index(self.session.input_files.index(path))
        self.item_started.emit(index, total, path)

    @Slot(int, int, str, str, str)
    def _on_item_finished(self, index, total, path, output_path, error):
        self.session.register_output(path, output_path, error)
        self._results[path] = (output_path, error)
        self.progress = (index, total)
        self.item_finished.emit(index, total, path, output_path, error)

    @Slot(list)
    def _on_worker_finished(self, errors):
        self._errors = list(errors)

    @Slot()
    def _on_thread_finished(self):
        # QThread.finished is emitted just before the native thread fully exits.
        # Synchronize with that exit before releasing the Python wrapper.
        thread = self._thread
        if thread is None:
            return
        thread.wait()
        self._thread = None
        thread.deleteLater()
        errors = self._errors
        self._errors = []
        self.busy_changed.emit(False)
        self.batch_finished.emit(errors)

    def can_close(self):
        """Do not destroy a running worker; host can defer close until finished."""
        return not self.busy

    get_model_names = staticmethod(ImageUpscaleLogic.get_model_names)
    get_active_model_name = staticmethod(ImageUpscaleLogic.get_active_model_name)
    @Slot(str)
    def set_active_model(self, name):
        if self.busy or not name:
            return
        ImageUpscaleLogic.set_active_model(name)
        self.model_changed.emit(self.state())

    def install_model(self, zip_path):
        if self.busy:
            raise RuntimeError('Cannot install a model while processing')
        name = ImageUpscaleLogic.install_model(zip_path)
        self.model_changed.emit(self.state())
        return name
