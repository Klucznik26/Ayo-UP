import os

from PySide6.QtCore import QSignalBlocker, QTimer, Signal
from PySide6.QtGui import QColor, QPixmap, Qt
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QLabel, QListWidget, QSizePolicy, QVBoxLayout

from core.up_settings_logic import SettingsLogic
from gui.up_preview_widgets import PreviewFanUI


class PreviewUI(QFrame):
    sort_requested = Signal()
    step_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('rightPanel')
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumWidth(260)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30); shadow.setOffset(0, 6); shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        layout = QVBoxLayout(self); layout.setContentsMargins(10, 10, 10, 10); layout.setSpacing(10)
        self.top_glass = QFrame(); self.top_glass.setObjectName('glassPanel')
        self.mid_glass = QFrame(); self.mid_glass.setObjectName('glassPanel')
        self.bottom_glass = QFrame(); self.bottom_glass.setObjectName('glassPanel')
        self.fan_ui = PreviewFanUI(); self.fan_ui.hide()
        if self.fan_ui.uses_quick:
            # QWidget graphics effects cannot reliably capture a Quick render target.
            self.setGraphicsEffect(None)
        self.fan_ui.sort_requested.connect(self.sort_requested.emit)
        self.fan_ui.step_requested.connect(self.step_requested.emit)
        self._sort_mode = ('name', False)
        self.sort_label = QLabel(); self.sort_label.setAlignment(Qt.AlignCenter)
        self.sort_label.setProperty('secondary', True); self.sort_label.hide()
        fan_policy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding); fan_policy.setRetainSizeWhenHidden(True); self.fan_ui.setSizePolicy(fan_policy)
        self.out_name = QLabel(); self.out_name.setObjectName('fileCountLabel'); self.out_name.setAlignment(Qt.AlignCenter); self.out_name.hide()
        self.file_list = QListWidget(); self.file_list.setObjectName('fileList')
        self.file_list.currentRowChanged.connect(self.fan_ui.set_current)
        self.logo_label = QLabel(); self.logo_label.setAlignment(Qt.AlignCenter)
        top_layout = QVBoxLayout(self.top_glass); top_layout.addWidget(self.fan_ui); top_layout.addWidget(self.out_name, 0, Qt.AlignCenter); top_layout.addWidget(self.sort_label, 0, Qt.AlignCenter)
        mid_layout = QVBoxLayout(self.mid_glass); mid_layout.addWidget(self.file_list)
        bottom_layout = QVBoxLayout(self.bottom_glass); bottom_layout.addWidget(self.logo_label, 0, Qt.AlignCenter)
        layout.addWidget(self.top_glass, 1); layout.addWidget(self.mid_glass, 2); layout.addWidget(self.bottom_glass, 1)
        QTimer.singleShot(0, self._load_logo)

    def _load_logo(self):
        logo_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'AyoUP.png')
        pixmap = QPixmap(logo_path)
        if not pixmap.isNull():
            self.logo_label.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def update_files(self, paths: list[str], current=0, sort_mode=('name', False), shuffle=False):
        self._sort_mode = sort_mode
        with QSignalBlocker(self.file_list):
            self.file_list.clear()
            for path in paths:
                self.file_list.addItem(os.path.basename(path))
        self.fan_ui.set_images(paths, current, shuffle)
        if self.file_list.count() > 0:
            self.file_list.setCurrentRow(max(0, min(current, self.file_list.count()-1)))
        if len(paths) > 1:
            self.out_name.setText(SettingsLogic.tr('files_selected').format(len(paths)))
            self.out_name.show()
            self.fan_ui.show()
            self._update_sort_label()
            self.sort_label.show()
        else:
            self.out_name.hide(); self.fan_ui.hide(); self.sort_label.hide()

    def _update_sort_label(self):
        mode, descending = self._sort_mode
        key = 'sort_' + mode
        label = SettingsLogic.tr(key)
        if label == key:
            labels = {'name': ('Nazwa', 'Name'), 'size': ('Rozmiar', 'Size'),
                      'modified': ('Data modyfikacji', 'Modified'),
                      'resolution': ('Rozdzielczość', 'Resolution')}
            label = labels[mode][0 if SettingsLogic.get_language() == 'pl' else 1]
        self.sort_label.setText(label + (' ↓' if descending else ' ↑'))

    def clear_files(self, completed=False):
        self.file_list.clear(); self.fan_ui.set_images([]); self.fan_ui.hide(); self.sort_label.hide()
        if completed:
            self.out_name.setText(SettingsLogic.tr('completed')); self.out_name.show()
        else:
            self.out_name.clear(); self.out_name.hide()

    def retranslate_ui(self):
        if self.out_name.isVisible() and self.file_list.count() > 1:
            self.out_name.setText(SettingsLogic.tr('files_selected').format(self.file_list.count()))
            self._update_sort_label()
