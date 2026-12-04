"""Standalone right-column composition; its panels can also be mounted separately."""
from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QSizePolicy, QVBoxLayout

from gui.up_panels_ui import ImageFanPanel, FileListPanel
from gui.up_signature_ui import SignatureUI


class PreviewUI(QFrame):
    sort_requested = Signal()
    step_requested = Signal(int)

    def __init__(self, parent=None, *, translate=None, language=None, theme_provider=None,
                 orbit_painter=None, signature_factory=SignatureUI, sync_selection=True):
        super().__init__(parent)
        self.setObjectName("rightPanel")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumWidth(260)
        self._legacy_sync = sync_selection

        self.fan_panel = ImageFanPanel(self, translate=translate, language=language,
                                       theme_provider=theme_provider)
        self.list_panel = FileListPanel(self, theme_provider=theme_provider,
                                        orbit_painter=orbit_painter)
        self.signature = signature_factory(self) if signature_factory is not None else None

        # Public compatibility attributes for callers of the old composite.
        self.top_glass = self.fan_panel
        self.mid_glass = self.list_panel
        self.bottom_glass = self.signature
        self.fan_ui = self.fan_panel.fan_ui
        self.file_list = self.list_panel.file_list
        self.out_name = self.fan_panel.out_name
        self.sort_label = self.fan_panel.sort_label
        self.fan_panel.sort_requested.connect(self.sort_requested.emit)
        self.fan_panel.step_requested.connect(self.step_requested.emit)
        if sync_selection:
            self.file_list.currentRowChanged.connect(self.fan_panel.set_current)

        # Effects on QWidget ancestors cannot reliably capture a Quick target.
        if not self.fan_ui.uses_quick:
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(30)
            shadow.setOffset(0, 6)
            shadow.setColor(QColor(0, 0, 0, 60))
            self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        layout.addWidget(self.fan_panel, 0)
        layout.addWidget(self.list_panel, 1)
        if self.signature is not None:
            layout.addWidget(self.signature, 0)

    def update_files(self, paths, current=0, sort_mode=("name", False), shuffle=False):
        self.fan_panel.set_files(paths, current, sort_mode, shuffle)
        self.list_panel.set_files(paths, current, shuffle, notify=self._legacy_sync)

    def clear_files(self, completed=False):
        self.list_panel.clear_files()
        self.fan_panel.clear_files(completed)

    def retranslate_ui(self):
        self.fan_panel.retranslate_ui()
