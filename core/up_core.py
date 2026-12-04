"""Embeddable, GUI-independent AyoUP session and asynchronous batch service.

Use from a Qt event loop (QCoreApplication is sufficient for ordinary batches).
The host owns the service for the entire lifetime of any running job.
"""
from PySide6.QtCore import QObject, Qt, Signal, Slot

from core.up_batch_worker_logic import BatchThreadLogic
from core.up_image_upscale_logic import ImageUpscaleLogic
from core.up_session_logic import UpSessionLogic
from core.up_scale_planner import TARGET_SCALES
from core.up_quality_logic import QualityOptions, load_quality, save_quality


class UpCore(QObject):
    queue_changed = Signal(object, bool)  # UpSessionState, animate reorder
    selection_changed = Signal(object)    # UpSessionState
    busy_changed = Signal(bool)
    batch_started = Signal(int)
    item_started = Signal(int, int, str)
    item_finished = Signal(int, int, str, str, str)
    batch_finished = Signal(list)
    run_state_changed = Signal()  # running / stopping / paused / idle
    quality_changed = Signal()
    model_changed = Signal(object)   # updated readiness / UpSessionState

    def __init__(self, parent=None):
        super().__init__(parent)
        self.session = UpSessionLogic()
        self._thread = None
        self._engine_maintenance = False
        self._errors = []
        self._results = {}
        self.progress = (0, 0)
        self._job_paths = []
        self._job_scale = 2
        self._job_output_dir = ''
        self._job_model = None
        self._job_quality = QualityOptions()
        self._paused = False
        self._stopping = False

    @property
    def busy(self):
        return self._thread is not None

    @property
    def paused(self):
        return self._paused

    @property
    def stopping(self):
        return self._stopping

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
        self._errors = []
        self._paused = False
        self._job_paths = []
        self.progress = (0, 0)
        state = self.state()
        self.queue_changed.emit(state, False)
        self.selection_changed.emit(state)
        self.run_state_changed.emit()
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
        if self.busy or self.paused or self._engine_maintenance or not state.is_ready_to_run or not output_dir or scale not in TARGET_SCALES:
            return False
        self._errors = []
        self._results.clear()
        self.session.output_files.clear()
        self._job_paths = list(state.input_files)
        self._job_scale = scale
        self._job_output_dir = output_dir
        self._job_model = self.get_active_model_name()
        self._job_quality = self.get_quality_options()
        self.progress = (0, len(self._job_paths))
        self.queue_changed.emit(self.state(), False)
        return self._launch_remaining()

    @Slot()
    def request_stop(self):
        if not self.busy or self.stopping:
            return False
        self._stopping = True
        self._thread.request_stop()
        self.run_state_changed.emit()
        return True

    @Slot()
    def resume(self):
        if self.busy or not self.paused or not self.state().is_ready_to_run:
            return False
        if self.get_active_model_name() != self._job_model:
            return False
        return self._launch_remaining()

    def _launch_remaining(self):
        offset, total = self.progress
        if offset >= total:
            return False
        thread = BatchThreadLogic(
            self._job_paths[offset:], self._job_output_dir, self._job_scale, self,
            offset=offset, total=total, quality=self._job_quality,
        )
        self._thread = thread
        self._paused = False
        self._stopping = False
        queued = Qt.ConnectionType.QueuedConnection
        thread.item_started.connect(self._on_item_started, queued)
        thread.item_finished.connect(self._on_item_finished, queued)
        thread.batch_result.connect(self._on_worker_finished, queued)
        thread.finished.connect(self._on_thread_finished, queued)
        self.busy_changed.emit(True)
        self.run_state_changed.emit()
        self.batch_started.emit(total)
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
        self._errors.extend(errors)

    @Slot()
    def _on_thread_finished(self):
        # QThread.finished is emitted just before the native thread fully exits.
        # Synchronize with that exit before releasing the Python wrapper.
        thread = self._thread
        if thread is None:
            return
        thread.wait()
        self._thread = None
        self._paused = thread.stop_requested and self.progress[0] < self.progress[1]
        self._stopping = False
        thread.deleteLater()
        errors = list(self._errors)
        if not self._paused:
            self._job_paths = []
            self._errors = []
        self.busy_changed.emit(False)
        self.run_state_changed.emit()
        self.batch_finished.emit(errors)

    def can_close(self):
        """Do not destroy a running worker; host can defer close until finished."""
        return not self.busy and not self._engine_maintenance

    def begin_engine_maintenance(self):
        if self.busy or self.paused or self._engine_maintenance:
            return False
        self._engine_maintenance = True
        return True

    def end_engine_maintenance(self):
        self._engine_maintenance = False
        self.model_changed.emit(self.state())

    get_noise_levels = staticmethod(ImageUpscaleLogic.get_noise_levels)

    def get_quality_options(self):
        options = load_quality(self.get_active_model_name())
        if options.noise != 'auto' and options.noise not in self.get_noise_levels():
            return QualityOptions('auto', options.detail, options.protect_colors)
        return options

    def set_quality_options(self, options):
        if self.busy or self.paused or self._engine_maintenance:
            return False
        if not isinstance(options, QualityOptions):
            raise TypeError('Expected QualityOptions')
        if options.noise != 'auto' and options.noise not in self.get_noise_levels():
            raise ValueError('Unsupported native noise level')
        save_quality(self.get_active_model_name(), options)
        self.quality_changed.emit()
        return True

    get_supported_scales = staticmethod(ImageUpscaleLogic.get_supported_scales)
    get_scale_plan = staticmethod(ImageUpscaleLogic.get_scale_plan)
    get_model_names = staticmethod(ImageUpscaleLogic.get_model_names)
    get_active_model_name = staticmethod(ImageUpscaleLogic.get_active_model_name)
    @Slot(str)
    def set_active_model(self, name):
        if self.busy or self.paused or self._engine_maintenance or not name:
            return
        ImageUpscaleLogic.set_active_model(name)
        self.model_changed.emit(self.state())

    def install_model(self, zip_path):
        if self.busy or self.paused or self._engine_maintenance:
            raise RuntimeError('Cannot install a model during an active or paused job')
        name = ImageUpscaleLogic.install_model(zip_path)
        self.model_changed.emit(self.state())
        return name
