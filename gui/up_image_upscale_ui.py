from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QComboBox, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QListView, QPushButton, QSizePolicy, QStyle, QStyleOptionComboBox, QStylePainter, QVBoxLayout

from core.up_image_upscale_logic import ImageUpscaleLogic
from core.up_settings_logic import SettingsLogic
from gui.up_file_dialog_ui import select_directory, select_files
from gui.up_image_upscale_scale_ui import ImageUpscaleScaleUI
from gui.up_image_upscale_widgets import ImageUpscaleProgressUI


class OpenSourceSelector(QComboBox):
    """Center the action prompt while retaining native combo interaction."""

    def paintEvent(self, event):
        if self.currentIndex() >= 0:
            super().paintEvent(event)
            return
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        painter = QStylePainter(self)
        try:
            painter.drawComplexControl(QStyle.ComplexControl.CC_ComboBox, option)
            # Equal margins keep the prompt centered in the entire control,
            # independently of the width of the drop-down arrow.
            rect = self.rect().adjusted(25, 0, -25, 0)
            painter.drawItemText(
                rect, Qt.AlignmentFlag.AlignCenter, option.palette,
                self.isEnabled(), self.placeholderText(),
                QPalette.ColorRole.ButtonText,
            )
        finally:
            painter.end()


class ImageUpscaleUI(QFrame):
    files_requested = Signal(list)
    run_requested = Signal(int, str)
    stop_requested = Signal()
    resume_requested = Signal()

    def __init__(self, parent=None, *, backend=None, translate=None, settings=None,
                 file_picker=None, directory_picker=None, theme_provider=None):
        super().__init__(parent)
        self.backend = backend or ImageUpscaleLogic
        self._theme_provider = theme_provider
        self._settings = settings or SettingsLogic
        self._tr = translate or self._settings.tr
        self._select_files = file_picker or select_files
        self._select_directory = directory_picker or select_directory
        self._busy = False
        self._stopping = False
        self._paused = False
        self._ready = False
        self.setObjectName('leftPanel')
        self.setFixedWidth(200)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 20, 15, 20)
        self.btn_open = OpenSourceSelector(self)
        self.btn_open.setObjectName('openSourceSelector')
        self.btn_open.setMinimumHeight(60)
        self.btn_open.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.btn_open.setView(QListView(self.btn_open))
        self.btn_open.addItem('', False)
        self.btn_open.addItem('', True)
        self.btn_open.setCurrentIndex(-1)
        self.btn_open.activated.connect(self._open_source_selected)
        self.btn_output = QPushButton(); self.btn_output.setObjectName('runButton'); self.btn_output.setMinimumHeight(60); self.btn_output.clicked.connect(self._choose_output)
        self.status_label = QLabel(); self.status_label.setWordWrap(True); self.status_label.setProperty('secondary', True); self.status_label.hide()
        self.label_upscaler = QLabel()
        self.combo_upscaler = QComboBox(); self.combo_upscaler.currentTextChanged.connect(self._model_selected)
        self.btn_add_model = QPushButton('+'); self.btn_add_model.setFixedSize(35, 35); self.btn_add_model.clicked.connect(self._install_model)
        model_layout = QHBoxLayout(); model_layout.addWidget(self.combo_upscaler); model_layout.addWidget(self.btn_add_model)
        layout.addWidget(self.btn_open); layout.addWidget(self.btn_output); layout.addWidget(self.status_label); layout.addWidget(self.label_upscaler); layout.addLayout(model_layout); layout.addStretch(1)
        self.scale_ui = ImageUpscaleScaleUI(layout, translate=self._tr,
                                                 planner=getattr(self.backend, 'get_scale_plan', None))
        self.btn_run = ImageUpscaleProgressUI(); self.btn_run.setObjectName('runButton'); self.btn_run.setMinimumHeight(80); self.btn_run.clicked.connect(self._run); self.btn_run.setEnabled(False)
        self.btn_run.setProperty('orbitWhenDisabled', True)
        self.btn_run.setMouseTracking(True)
        self.btn_run.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setMouseTracking(True)
        layout.addWidget(self.btn_run)
        self.output_dir = self._settings.get_output_dir()
        self.retranslate_ui()
        QTimer.singleShot(0, self.refresh_models)

    def _refresh_scales(self):
        supported = getattr(self.backend, 'get_supported_scales', None)
        if supported is not None:
            self.scale_ui.set_scales(supported())

    def _model_selected(self, name):
        self.backend.set_active_model(name)
        self._refresh_scales()

    def refresh_models(self):
        names = self.backend.get_model_names()
        current = self.backend.get_active_model_name()
        self.combo_upscaler.blockSignals(True)
        self.combo_upscaler.clear(); self.combo_upscaler.addItems(names)
        if current in names:
            self.combo_upscaler.setCurrentText(current)
        self.combo_upscaler.blockSignals(False)
        self._refresh_scales()
        self.combo_upscaler.setEnabled(bool(names) and not (self._busy or self._paused))
        if not (self._busy or self._paused):
            self.show_status('' if names else self._tr('no_model'))

    def _batch_text(self, key):
        value = self._tr(key)
        fallback = {"stop": "Stop", "stopping": "Stopping…", "resume": "Resume"}
        return fallback.get(key, key) if value == key else value

    def _sync_run_button(self):
        state = ("stopping" if self._stopping else "running" if self._busy
                 else "paused" if self._paused else "idle")
        key = {"stopping": "stopping", "running": "stop",
               "paused": "resume", "idle": "run"}[state]
        self.btn_run.setText(self._batch_text(key))
        self.btn_run.setEnabled(not self._stopping and (self._busy or self._ready))
        if self.btn_run.property("batchState") != state:
            self.btn_run.setProperty("batchState", state)
            self.btn_run.style().unpolish(self.btn_run)
            self.btn_run.style().polish(self.btn_run)
            self.btn_run.update()

    def set_ready_state(self, enabled: bool):
        self._ready = bool(enabled)
        self._sync_run_button()

    def set_busy(self, busy):
        self.set_run_state(busy, False, False)

    def set_run_state(self, busy, stopping=False, paused=False):
        self._busy = bool(busy)
        self._stopping = bool(stopping)
        self._paused = bool(paused)
        locked = self._busy or self._paused
        self.btn_open.setEnabled(not self._busy)
        for control in (self.btn_output, self.btn_add_model, self.scale_ui.slider):
            control.setEnabled(not locked)
        self.combo_upscaler.setEnabled(not locked and self.combo_upscaler.count() > 0)
        self._sync_run_button()

    def set_progress(self, current, total):
        self.btn_run.set_progress(current, total)

    def reset_progress(self):
        self.btn_run.reset_progress()

    def show_status(self, message: str):
        self.status_label.setText(message)
        self.status_label.setVisible(bool(message))

    def clear_status(self):
        self.status_label.clear(); self.status_label.hide()

    def _open_source_selected(self, index):
        if index < 0:
            return
        is_folder = bool(self.btn_open.itemData(index))
        # This is an action selector, not a persistent setting. Reset before
        # opening a dialog so the same action can be selected again.
        self.btn_open.setCurrentIndex(-1)
        QTimer.singleShot(0, lambda: self._request_files(is_folder))

    def _request_files(self, is_folder):
        if self._busy:
            return
        tr = self._tr
        if is_folder:
            path = self._select_directory(self, tr('open_folder'))
            if path:
                self.files_requested.emit([path])
            return
        paths = self._select_files(self, tr('open_files'), f"{tr('filter_images')} (*.png *.jpg *.jpeg *.webp)", multiple=True)
        if paths:
            self.files_requested.emit(paths)

    def _choose_output(self):
        if self._busy or self._paused:
            return
        path = self._select_directory(self, self._tr('select_output'))
        if path:
            self.output_dir = path
            self._settings.set_output_dir(path)

    def _run(self):
        if self._stopping:
            return
        if self._busy:
            self.stop_requested.emit()
            return
        if self._paused:
            self.resume_requested.emit()
            return
        if not self.output_dir:
            self._choose_output()
        if self.output_dir:
            self.run_requested.emit(self.scale_ui.get(), self.output_dir)

    def _install_model(self):
        if self._busy or self._paused:
            return
        from gui.up_engine_manager_ui import UpEngineManagerUI
        begin = getattr(self.backend, 'begin_engine_maintenance', None)
        end = getattr(self.backend, 'end_engine_maintenance', None)
        if begin is not None and not begin():
            return
        dialog = None
        try:
            dialog = UpEngineManagerUI(self, translate=self._tr,
                                       theme_provider=self._theme_provider,
                                       file_picker=self._select_files)
            dialog.exec()
        finally:
            if dialog is not None:
                dialog.deleteLater()
            if begin is not None and end is not None:
                end()
            self.refresh_models()

    def retranslate_ui(self):
        tr = self._tr
        self.btn_open.setPlaceholderText(tr('qt_open'))
        file_label = tr('source_file')
        folder_label = tr('source_folder')
        self.btn_open.setItemText(0, file_label if file_label != 'source_file' else tr('open_files'))
        self.btn_open.setItemText(1, folder_label if folder_label != 'source_folder' else tr('open_folder'))
        self.btn_open.setCurrentIndex(-1)
        self.btn_output.setText(tr('select_output').replace(' ', '\n', 1))
        self._sync_run_button()
        self.label_upscaler.setText(tr('select_upscaler'))
        self.btn_add_model.setToolTip(self._batch_text('engine_manager') if tr('engine_manager') != 'engine_manager' else 'Upscaler manager')
        self.scale_ui.retranslate_ui()
