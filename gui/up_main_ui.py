from PySide6.QtCore import QSignalBlocker, Qt, QThread, QTimer
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout, QWidget

from core.up_batch_worker_logic import BatchWorkerLogic
from core.up_image_upscale_logic import ImageUpscaleLogic
from core.up_session_logic import UpSessionLogic
from gui.up_workspace_ui import UpWorkspaceUI


class MainUI(QMainWindow):
    VERSION = '1.7.1'

    def __init__(self):
        super().__init__()
        self.session_logic = UpSessionLogic()
        self._batch_thread = None
        self._batch_worker = None
        self.workspace_ui = None
        self._startup_widget = None
        self.setMinimumSize(1050, 700)
        self.resize(1050, 700)
        self._central = QWidget()
        self.setCentralWidget(self._central)
        self._layout = QHBoxLayout(self._central)
        self._layout.setContentsMargins(10, 10, 10, 10)
        self._layout.setSpacing(10)
        self._build_startup_ui()
        self.retranslate_ui()
        QTimer.singleShot(0, self._build_ui)

    def retranslate_ui(self):
        self.setWindowTitle(f'AyoUP {self.VERSION}')
        if self.workspace_ui is not None:
            self.workspace_ui.retranslate_ui()

    @property
    def settings_ui(self):
        return self.workspace_ui.settings_ui if self.workspace_ui is not None else None

    @property
    def image_upscale_ui(self):
        return self.workspace_ui.image_upscale_ui if self.workspace_ui is not None else None

    @property
    def file_drop_ui(self):
        return self.workspace_ui.file_drop_ui if self.workspace_ui is not None else None

    @property
    def preview_ui(self):
        return self.workspace_ui.preview_ui if self.workspace_ui is not None else None

    def _build_ui(self):
        if self.workspace_ui is not None:
            return
        if self._startup_widget is not None:
            self._layout.removeWidget(self._startup_widget)
            self._startup_widget.deleteLater()
            self._startup_widget = None
        self.workspace_ui = UpWorkspaceUI(self)
        self._layout.addWidget(self.workspace_ui)
        self.settings_ui.close_requested.connect(self.close)
        self.settings_ui.language_changed.connect(self.retranslate_ui)
        self.file_drop_ui.files_dropped.connect(self._load)
        self.image_upscale_ui.files_requested.connect(self._load)
        self.image_upscale_ui.run_requested.connect(self._run)
        self.preview_ui.file_list.currentRowChanged.connect(self._on_file_selected)
        self.preview_ui.sort_requested.connect(self._cycle_sort)
        self.preview_ui.step_requested.connect(self._step_preview)
        self.retranslate_ui()

    def _build_startup_ui(self):
        self._startup_widget = QFrame(self)
        self._startup_widget.setObjectName('startupPanel')
        layout = QVBoxLayout(self._startup_widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(12)
        layout.addStretch()
        title = QLabel('AyoUP')
        title.setObjectName('startupTitle')
        title.setAlignment(Qt.AlignCenter)
        status = QLabel('...')
        status.setObjectName('startupStatus')
        status.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(status)
        layout.addStretch()
        self._layout.addWidget(self._startup_widget)

    def _load(self, paths):
        if self.image_upscale_ui is None or self._batch_thread is not None:
            return
        valid_files = self.session_logic.load_paths(paths)
        if not valid_files:
            return
        state = self.session_logic.state()
        self.preview_ui.update_files(state.input_files, state.current_index,
                                     self.session_logic.SORT_MODES[self.session_logic.sort_index])
        self.image_upscale_ui.set_ready_state(state.is_ready_to_run)
        self.image_upscale_ui.clear_status()

    def _cycle_sort(self):
        if self._batch_thread is not None or len(self.session_logic.input_files) < 2:
            return
        state = self.session_logic.cycle_sort()
        # The displayed image is unchanged; only its position in the queue moves.
        with QSignalBlocker(self.preview_ui.file_list):
            self.preview_ui.update_files(
                state.input_files, state.current_index,
                self.session_logic.SORT_MODES[self.session_logic.sort_index],
                shuffle=True,
            )

    def _step_preview(self, delta):
        if self._batch_thread is not None or not self.session_logic.input_files:
            return
        index = max(0, min(len(self.session_logic.input_files)-1,
                           self.session_logic.current_index + delta))
        self.preview_ui.file_list.setCurrentRow(index)

    def _run(self, scale, output_dir):
        state = self.session_logic.state()
        if self.image_upscale_ui is None or not state.has_files or self._batch_thread is not None:
            return
        total = len(state.input_files)
        self.image_upscale_ui.set_ready_state(False)
        self.image_upscale_ui.btn_run.set_progress(0, total)
        self.settings_ui.setDisabled(True)
        self.preview_ui.setEnabled(False)
        self.image_upscale_ui.show_status(ImageUpscaleLogic.processing_message(0, total))

        self._batch_thread = QThread(self)
        self._batch_worker = BatchWorkerLogic(state.input_files, output_dir, scale)
        self._batch_worker.moveToThread(self._batch_thread)

        self._batch_thread.started.connect(self._batch_worker.run)
        self._batch_worker.started.connect(self._on_item_started)
        self._batch_worker.item_finished.connect(self._on_item_finished)
        self._batch_worker.finished.connect(self._on_batch_finished)
        self._batch_worker.finished.connect(self._batch_thread.quit)
        self._batch_worker.finished.connect(self._batch_worker.deleteLater)
        self._batch_thread.finished.connect(self._batch_thread.deleteLater)
        self._batch_thread.finished.connect(self._clear_batch_refs)
        self._batch_thread.start()

    def _on_item_started(self, index, total, path):
        if self.image_upscale_ui is None:
            return
        self.image_upscale_ui.show_status(ImageUpscaleLogic.processing_message(index, total))
        if path in self.session_logic.input_files:
            index = self.session_logic.input_files.index(path)
            self.session_logic.set_current_index(index)
            self.preview_ui.file_list.setCurrentRow(index)
            self.file_drop_ui.transition_preview(path)

    def _on_item_finished(self, index, total, _path, _output_path, _error):
        if self.image_upscale_ui is None:
            return
        self.image_upscale_ui.btn_run.set_progress(index, total)
        self.session_logic.register_output(_path, _output_path, _error)
        self.preview_ui.file_list.set_result(_path, bool(_output_path and not _error))
        current_row = self.preview_ui.file_list.currentRow()
        if self.session_logic.has_output_for_index(current_row):
            input_path, output_path = self.session_logic.get_preview_paths(current_row)
            if input_path and output_path and input_path == _path:
                self.file_drop_ui.show_comparison(input_path, output_path)

    def _on_file_selected(self, index):
        if self._batch_thread is not None:
            return
        self.session_logic.set_current_index(index)
        if self.file_drop_ui is not None:
            input_path, output_path = self.session_logic.get_preview_paths(index)
            if input_path and output_path:
                self.file_drop_ui.show_comparison(input_path, output_path)
            elif input_path:
                self.file_drop_ui.show_preview(input_path)

    def _on_batch_finished(self, errors):
        if self.image_upscale_ui is None:
            return
        state = self.session_logic.state()
        self.image_upscale_ui.btn_run.reset_progress()
        self.settings_ui.setDisabled(False)
        self.preview_ui.setEnabled(True)
        self.image_upscale_ui.set_ready_state(state.is_ready_to_run)
        current_row = self.preview_ui.file_list.currentRow()
        input_path, output_path = self.session_logic.get_preview_paths(current_row)
        if input_path and output_path:
            self.file_drop_ui.show_comparison(input_path, output_path)
        elif input_path:
            self.file_drop_ui.show_preview(input_path)
        elif state.has_files:
            self.preview_ui.file_list.setCurrentRow(0)
        else:
            self.file_drop_ui.reset_preview()
        if errors:
            self.image_upscale_ui.show_status('\n'.join(errors[:3]))
        else:
            self.image_upscale_ui.clear_status()

    def _clear_batch_refs(self):
        self._batch_worker = None
        self._batch_thread = None

    def shutdown(self):
        if self._batch_thread is not None:
            try:
                self._batch_worker.finished.disconnect(self._batch_thread.quit)
            except Exception:
                pass
            try:
                self._batch_worker.finished.disconnect(self._batch_worker.deleteLater)
            except Exception:
                pass
            try:
                self._batch_thread.finished.disconnect(self._batch_thread.deleteLater)
            except Exception:
                pass
            try:
                self._batch_thread.finished.disconnect(self._clear_batch_refs)
            except Exception:
                pass
            self._batch_thread.quit()
            if not self._batch_thread.wait(2000):
                self._batch_thread.terminate()
                self._batch_thread.wait(1000)
            if self._batch_worker is not None:
                self._batch_worker.deleteLater()
            self._batch_thread.deleteLater()
            self._batch_worker = None
            self._batch_thread = None

    def closeEvent(self, event):
        self.shutdown()
        super().closeEvent(event)
