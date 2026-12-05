from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout, QWidget

from core.up_core import UpCore
from config.version import VERSION
from gui.up_workspace_ui import UpWorkspaceUI


class MainUI(QMainWindow):
    VERSION = VERSION

    def __init__(self):
        super().__init__()
        self.core = UpCore(self)
        self.session_logic = self.core.session  # compatibility alias
        self._close_pending = False
        self.core.busy_changed.connect(self._on_busy_changed)
        self.workspace_ui = None
        self._startup_widget = None
        self.setMinimumSize(1050, 700)
        self.resize(1050, 700)
        self._central = QWidget()
        self.setCentralWidget(self._central)
        self._layout = QHBoxLayout(self._central)
        self._layout.setContentsMargins(0, 0, 0, 0)  # Workspace owns the shared 10px outer margin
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
        self.workspace_ui = UpWorkspaceUI(self, core=self.core)
        self._layout.addWidget(self.workspace_ui)
        self.settings_ui.close_requested.connect(self.close)
        self.settings_ui.language_changed.connect(self.retranslate_ui)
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

    def shutdown(self):
        # A host must not destroy UpCore while its worker is alive.
        return self.core.can_close()

    def _on_busy_changed(self, busy):
        if not busy and self._close_pending:
            QTimer.singleShot(0, self.close)

    def closeEvent(self, event):
        if not self.shutdown():
            self._close_pending = True
            event.ignore()
            return
        super().closeEvent(event)
