"""Optional assembly of AyoUP modules; the host retains shell ownership."""
from functools import partial

from PySide6.QtWidgets import QHBoxLayout, QWidget

from gui.up_controller import UpController
from gui.up_file_dialog_ui import select_directory, select_files
from gui.up_file_drop_ui import FileDropUI
from gui.up_image_upscale_ui import ImageUpscaleUI
from gui.up_preview_ui import PreviewUI
from gui.up_signature_ui import SignatureUI


class UpWorkspaceUI(QWidget):
    def __init__(self, parent=None, *, core=None, with_settings=True,
                 theme_provider=None, translate=None, language=None, settings=None,
                 orbit_painter=None, signature_factory=SignatureUI,
                 file_picker=None, directory_picker=None, preview_width=270):
        super().__init__(parent)
        self.setObjectName("main_widget")
        self.core = core
        self.settings_ui = None
        if with_settings:
            from gui.up_settings_ui import SettingsUI
            self.settings_ui = SettingsUI(self, core=core, translate=translate,
                                          theme_provider=theme_provider)
        if file_picker is None and (theme_provider is not None or translate is not None):
            file_picker = partial(select_files, theme_provider=theme_provider, translate=translate)
        if directory_picker is None and (theme_provider is not None or translate is not None):
            directory_picker = partial(select_directory, theme_provider=theme_provider, translate=translate)
        self.image_upscale_ui = ImageUpscaleUI(
            self, backend=core, translate=translate, settings=settings,
            file_picker=file_picker, directory_picker=directory_picker,
            theme_provider=theme_provider,
        )
        self.file_drop_ui = FileDropUI(self, translate=translate, theme_provider=theme_provider)
        self.preview_ui = PreviewUI(
            self, translate=translate, language=language, theme_provider=theme_provider,
            orbit_painter=orbit_painter, signature_factory=signature_factory,
            sync_selection=core is None,
        )
        # Reserve a compact queue column; the image gets the remaining area.
        self.preview_ui.setFixedWidth(max(260, int(preview_width)))
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        if self.settings_ui is not None:
            layout.addWidget(self.settings_ui)
        layout.addWidget(self.image_upscale_ui)
        layout.addWidget(self.file_drop_ui, 1)
        layout.addWidget(self.preview_ui, 0)

        self.controller = None
        if core is not None:
            self.controller = UpController(
                core, self.image_upscale_ui, self.file_drop_ui,
                self.preview_ui.fan_panel, self.preview_ui.list_panel,
                self, translate=translate,
            )
            if self.settings_ui is not None:
                core.busy_changed.connect(self.settings_ui.setDisabled)
                self.settings_ui.setDisabled(core.busy)
                core.run_state_changed.connect(self._sync_settings_lock)
                self._sync_settings_lock()

    def _sync_settings_lock(self):
        if self.settings_ui is not None and self.core is not None:
            self.settings_ui.btn_theme.setDisabled(self.core.busy or self.core.paused)

    def retranslate_ui(self):
        if self.settings_ui is not None:
            self.settings_ui.retranslate_ui()
        self.image_upscale_ui.retranslate_ui()
        self.file_drop_ui.retranslate_ui()
        self.preview_ui.retranslate_ui()
        if self.controller is not None:
            self.controller.retranslate_ui()

    def refresh_style(self):
        """After changing the injected palette, without applying a global theme."""
        self.preview_ui.fan_ui.refresh_style()
        self.preview_ui.file_list.viewport().update()
        self.file_drop_ui.preview_label.update()
        self.update()
