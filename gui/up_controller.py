"""Connect independently mounted AyoUP panels to a single UpCore instance.

No window, settings sidebar, theme engine or application lifecycle is owned here.
The same controller can be used by a standalone window or a HUB adapter.
"""
from PySide6.QtCore import QObject, Slot

from core.up_settings_logic import SettingsLogic


class UpController(QObject):
    def __init__(self, core, control, drop, fan, files, parent=None, *, translate=None):
        super().__init__(parent)
        self.core = core
        self.control = control
        self.drop = drop
        self.fan = fan
        self.files = files
        self._tr = translate or SettingsLogic.tr

        control.files_requested.connect(core.load)
        control.run_requested.connect(core.start)
        drop.files_dropped.connect(core.load)
        files.selection_requested.connect(core.select)
        fan.sort_requested.connect(core.cycle_sort)
        fan.step_requested.connect(core.step)

        core.queue_changed.connect(self._queue_changed)
        core.selection_changed.connect(self._selection_changed)
        core.busy_changed.connect(self._busy_changed)
        core.batch_started.connect(self._batch_started)
        core.item_started.connect(self._item_started)
        core.item_finished.connect(self._item_finished)
        core.batch_finished.connect(self._batch_finished)
        core.model_changed.connect(self._model_changed)

        state = core.state()
        self._queue_changed(state, False)
        if state.has_files:
            self._selection_changed(state)
        self._busy_changed(core.busy)
        if core.busy:
            current, total = core.progress
            self.control.set_progress(current, total)
            self.control.show_status(self._processing(current, total))

    @Slot(object, bool)
    def _queue_changed(self, state, shuffle):
        self.fan.set_files(state.input_files, state.current_index, self.core.sort_mode, shuffle)
        self.files.set_files(state.input_files, state.current_index, shuffle)
        self.control.set_ready_state(state.is_ready_to_run)
        if not shuffle:
            self.control.clear_status()
            for path, (output, error) in self.core.results().items():
                self.files.set_result(path, bool(output and not error))

    @Slot(object)
    def _model_changed(self, state):
        self.control.set_ready_state(state.is_ready_to_run)

    @Slot(object)
    def _selection_changed(self, state):
        self.files.set_current(state.current_index)
        self.fan.set_current(state.current_index)
        self._show_current()

    def _show_current(self):
        path, output = self.core.preview_paths()
        if path and output:
            self.drop.show_comparison(path, output)
        elif path:
            self.drop.show_preview(path)

    @Slot(bool)
    def _busy_changed(self, busy):
        self.control.set_busy(busy)
        self.fan.setEnabled(not busy)
        self.files.setEnabled(not busy)

    def _processing(self, current, total):
        return self._tr("processing").format(current, total)

    @Slot(int)
    def _batch_started(self, total):
        self.control.set_progress(0, total)
        self.control.show_status(self._processing(0, total))

    @Slot(int, int, str)
    def _item_started(self, index, total, path):
        self.control.show_status(self._processing(index, total))
        current = self.core.state().current_index
        self.files.set_current(current)
        self.fan.set_current(current)
        self.drop.transition_preview(path)

    @Slot(int, int, str, str, str)
    def _item_finished(self, index, total, path, output, error):
        self.control.set_progress(index, total)
        self.files.set_result(path, bool(output and not error))
        selected, processed = self.core.preview_paths()
        if selected == path and processed:
            self.drop.show_comparison(selected, processed)

    @Slot(list)
    def _batch_finished(self, errors):
        self.control.reset_progress()
        self.control.set_ready_state(self.core.state().is_ready_to_run)
        self._show_current()
        if errors:
            self.control.show_status("\n".join(errors[:3]))
        else:
            self.control.clear_status()
