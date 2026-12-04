from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QComboBox, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QListView, QMessageBox, QPushButton, QSizePolicy, QStyle, QStyleOptionComboBox, QStylePainter, QVBoxLayout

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

    def __init__(self, parent=None):
        super().__init__(parent)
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
        self.combo_upscaler = QComboBox(); self.combo_upscaler.currentTextChanged.connect(ImageUpscaleLogic.set_active_model)
        self.btn_add_model = QPushButton('+'); self.btn_add_model.setFixedSize(35, 35); self.btn_add_model.clicked.connect(self._install_model)
        model_layout = QHBoxLayout(); model_layout.addWidget(self.combo_upscaler); model_layout.addWidget(self.btn_add_model)
        layout.addWidget(self.btn_open); layout.addWidget(self.btn_output); layout.addWidget(self.status_label); layout.addWidget(self.label_upscaler); layout.addLayout(model_layout); layout.addStretch(1)
        self.scale_ui = ImageUpscaleScaleUI(layout)
        self.btn_run = ImageUpscaleProgressUI(); self.btn_run.setObjectName('runButton'); self.btn_run.setMinimumHeight(80); self.btn_run.clicked.connect(self._run); self.btn_run.setEnabled(False)
        self.btn_run.setProperty('orbitWhenDisabled', True)
        self.btn_run.setMouseTracking(True)
        self.btn_run.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setMouseTracking(True)
        layout.addWidget(self.btn_run)
        self.output_dir = SettingsLogic.get_output_dir()
        self.retranslate_ui()
        QTimer.singleShot(0, self.refresh_models)

    def refresh_models(self):
        names = ImageUpscaleLogic.get_model_names()
        current = ImageUpscaleLogic.get_active_model_name()
        self.combo_upscaler.blockSignals(True)
        self.combo_upscaler.clear(); self.combo_upscaler.addItems(names)
        if current in names:
            self.combo_upscaler.setCurrentText(current)
        self.combo_upscaler.blockSignals(False)
        self.combo_upscaler.setEnabled(bool(names))
        self.show_status('' if names else SettingsLogic.tr('no_model'))

    def set_ready_state(self, enabled: bool):
        self.btn_run.setEnabled(enabled)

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
        tr = SettingsLogic.tr
        if is_folder:
            path = select_directory(self, tr('open_folder'))
            if path:
                self.files_requested.emit([path])
            return
        paths = select_files(self, tr('open_files'), f"{tr('filter_images')} (*.png *.jpg *.jpeg *.webp)", multiple=True)
        if paths:
            self.files_requested.emit(paths)

    def _choose_output(self):
        path = select_directory(self, SettingsLogic.tr('select_output'))
        if path:
            self.output_dir = path
            SettingsLogic.set_output_dir(path)

    def _run(self):
        if not self.output_dir:
            self._choose_output()
        if self.output_dir:
            self.run_requested.emit(self.scale_ui.get(), self.output_dir)

    def _install_model(self):
        tr = SettingsLogic.tr
        paths = select_files(self, tr('select_model_dir'), f"{tr('filter_zip')} (*.zip);;{tr('filter_all_files')} (*)")
        path = paths[0] if paths else ''
        if not path:
            return
        try:
            model_name = ImageUpscaleLogic.install_model(Path(path))
        except Exception as exc:
            QMessageBox.critical(self, tr('error'), f"{tr('model_error')}:\n{exc}")
            return
        self.refresh_models(); self.combo_upscaler.setCurrentText(model_name)
        QMessageBox.information(self, tr('app_title'), tr('model_success'))

    def retranslate_ui(self):
        tr = SettingsLogic.tr
        self.btn_open.setPlaceholderText(tr('qt_open'))
        file_label = tr('source_file')
        folder_label = tr('source_folder')
        self.btn_open.setItemText(0, file_label if file_label != 'source_file' else tr('open_files'))
        self.btn_open.setItemText(1, folder_label if folder_label != 'source_folder' else tr('open_folder'))
        self.btn_open.setCurrentIndex(-1)
        self.btn_output.setText(tr('select_output').replace(' ', '\n', 1))
        self.btn_run.setText(tr('run'))
        self.label_upscaler.setText(tr('select_upscaler'))
        self.btn_add_model.setToolTip(tr('load_upscaler'))
        self.scale_ui.retranslate_ui()
