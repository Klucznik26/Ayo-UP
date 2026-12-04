"""Independently embeddable right-side panels. Neither owns the session."""
from PySide6.QtCore import QSignalBlocker, Signal, Qt
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout

from core.up_settings_logic import SettingsLogic
from gui.up_file_cards_ui import FileCardList
from gui.up_preview_widgets import PreviewFanUI


class ImageFanPanel(QFrame):
    sort_requested = Signal()
    step_requested = Signal(int)

    def __init__(self, parent=None, *, translate=None, language=None, theme_provider=None):
        super().__init__(parent)
        self.setObjectName("glassPanel")
        self.setMinimumHeight(155)
        self.setMaximumHeight(205)
        self._tr = translate or SettingsLogic.tr
        self._language = language or SettingsLogic.get_language
        self._sort_mode = ("name", False)
        self._count = 0
        self._completed = False
        self.fan_ui = PreviewFanUI(self, theme_provider=theme_provider)
        self.fan_ui.hide()
        self.fan_ui.sort_requested.connect(self.sort_requested.emit)
        self.fan_ui.step_requested.connect(self.step_requested.emit)
        self.sort_label = QLabel()
        self.sort_label.setAlignment(Qt.AlignCenter)
        self.sort_label.setProperty("secondary", True)
        self.sort_label.hide()
        fan_policy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        fan_policy.setRetainSizeWhenHidden(True)
        self.fan_ui.setSizePolicy(fan_policy)
        self.out_name = QLabel()
        self.out_name.setObjectName("fileCountLabel")
        self.out_name.setAlignment(Qt.AlignCenter)
        self.out_name.hide()
        layout = QVBoxLayout(self)
        layout.addWidget(self.fan_ui)
        layout.addWidget(self.out_name, 0, Qt.AlignCenter)
        layout.addWidget(self.sort_label, 0, Qt.AlignCenter)

    def set_files(self, paths, current=0, sort_mode=("name", False), shuffle=False):
        self._count = len(paths)
        self._sort_mode = sort_mode
        self._completed = False
        self.fan_ui.set_images(paths, current, shuffle)
        visible = self._count > 1
        self.fan_ui.setVisible(visible)
        self.out_name.setVisible(visible)
        self.sort_label.setVisible(visible)
        self.retranslate_ui()

    def set_current(self, index):
        self.fan_ui.set_current(index)

    def clear_files(self, completed=False):
        self.set_files([])
        self._completed = completed
        self.out_name.setVisible(completed)
        self.retranslate_ui()

    def retranslate_ui(self):
        if self._completed:
            self.out_name.setText(self._tr("completed"))
        elif self._count > 1:
            self.out_name.setText(self._tr("files_selected").format(self._count))
            mode, descending = self._sort_mode
            key = "sort_" + mode
            label = self._tr(key)
            if label == key:
                labels = {"name": ("Nazwa", "Name"), "size": ("Rozmiar", "Size"),
                          "modified": ("Data modyfikacji", "Modified"),
                          "resolution": ("Rozdzielczość", "Resolution")}
                label = labels[mode][0 if self._language() == "pl" else 1]
            self.sort_label.setText(label + (" ↓" if descending else " ↑"))


class FileListPanel(QFrame):
    selection_requested = Signal(int)

    def __init__(self, parent=None, *, theme_provider=None, orbit_painter=None):
        super().__init__(parent)
        self.setObjectName("glassPanel")
        self.file_list = FileCardList(self, theme_provider=theme_provider,
                                      orbit_painter=orbit_painter)
        self.file_list.setObjectName("fileList")
        self.file_list.currentRowChanged.connect(self.selection_requested.emit)
        layout = QVBoxLayout(self)
        layout.addWidget(self.file_list)

    def set_files(self, paths, current=0, shuffle=False, *, notify=False):
        with QSignalBlocker(self.file_list):
            self.file_list.set_paths(paths, shuffle=shuffle)
            if paths and not notify:
                self.file_list.setCurrentRow(max(0, min(current, len(paths)-1)))
        if paths and notify:
            self.file_list.setCurrentRow(max(0, min(current, len(paths)-1)))

    def set_current(self, index):
        with QSignalBlocker(self.file_list):
            self.file_list.setCurrentRow(index)

    def set_result(self, path, success):
        self.file_list.set_result(path, success)

    def clear_files(self):
        with QSignalBlocker(self.file_list):
            self.file_list.clear()
