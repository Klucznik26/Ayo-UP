from PySide6.QtWidgets import QHBoxLayout, QWidget

from gui.up_file_drop_ui import FileDropUI
from gui.up_image_upscale_ui import ImageUpscaleUI
from gui.up_preview_ui import PreviewUI
from gui.up_settings_ui import SettingsUI


class UpWorkspaceUI(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('main_widget')
        self.settings_ui = SettingsUI(self)
        self.image_upscale_ui = ImageUpscaleUI(self)
        self.file_drop_ui = FileDropUI(self)
        self.preview_ui = PreviewUI(self)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        layout.addWidget(self.settings_ui)
        layout.addWidget(self.image_upscale_ui)
        layout.addWidget(self.file_drop_ui)
        layout.addWidget(self.preview_ui)

    def retranslate_ui(self):
        self.settings_ui.retranslate_ui()
        self.image_upscale_ui.retranslate_ui()
        self.file_drop_ui.retranslate_ui()
        self.preview_ui.retranslate_ui()
