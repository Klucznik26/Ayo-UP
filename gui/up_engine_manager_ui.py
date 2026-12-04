"""Modal, host-theme-aware engine manager. Installation never runs on GUI thread."""
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel, QMessageBox,
                               QPlainTextEdit, QProgressBar, QPushButton, QVBoxLayout)

from core.up_engine_manager import UpEngineManager
from core.up_settings_logic import SettingsLogic
from core.up_theme_selector_logic import ThemeSelectorLogic
from gui.up_file_dialog_ui import FileDialogTitleBar, _color, select_files


class EngineInstallThread(QThread):
    progress = Signal(str)
    def __init__(self, action, parent=None):
        super().__init__(parent)
        self.action = action
        self.error = None

    def run(self):
        try:
            self.action(self.progress.emit)
        except Exception as exc:
            self.error = str(exc)


class UpEngineManagerUI(QDialog):
    def __init__(self, parent=None, *, manager=None, translate=None,
                 theme_provider=None, file_picker=None):
        super().__init__(parent)
        self.manager = manager or UpEngineManager()
        self._tr = translate or SettingsLogic.tr
        self._picker = file_picker or select_files
        self._thread = None
        self._buttons = []
        self._rows = []
        self.setModal(True)
        self.setWindowTitle(self._text("engine_manager", "Upscaler manager"))
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("ayoEngineManager")
        self.setMinimumSize(530, 510)
        self.resize(600, 560)
        palette = self.palette()
        role = QPalette.ColorRole
        theme = {
            "name": "host", "bg_main": palette.color(role.Window).name(),
            "border": palette.color(role.Mid).name(),
            "title": palette.color(role.WindowText).name(),
            "icon_color": palette.color(role.WindowText).name(),
            "text_muted": palette.color(role.Mid).name(),
            "selection_text": palette.color(role.HighlightedText).name(),
            "danger": "#B54B52", "danger_hover": "#87343D",
        }
        theme.update((theme_provider or ThemeSelectorLogic.get_theme)())
        self.setStyleSheet(
            f"QDialog#ayoEngineManager {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        outer = QVBoxLayout(self)
        outer.setContentsMargins(1, 1, 1, 1)
        outer.setSpacing(0)
        outer.addWidget(FileDialogTitleBar(
            self, theme, _color(theme["icon_color"], palette, role.WindowText),
            _color(theme["title"], palette, role.WindowText),
            _color(theme["selection_text"], palette, role.HighlightedText),
            _color(theme["text_muted"], palette, role.Mid),
            emblem_shape='<path d="M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10"/>',
            translate=self._tr,
        ))
        panel = QFrame(self)
        outer.addWidget(panel, 1)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        intro = QLabel(self._text("engine_intro", "Official packages and trusted local ZIP archives. New engines are tested before installation."))
        intro.setWordWrap(True)
        layout.addWidget(intro)
        archive = QPushButton(self._text("engine_archive", "Install from ZIP…"))
        archive.clicked.connect(self._archive)
        self._buttons.append(archive)
        layout.addWidget(archive)
        for key, name, version, packages in self.manager.catalog():
            row = QFrame(panel)
            row.setObjectName("rightPanel")
            line = QHBoxLayout(row)
            name_label = QLabel(f"{name}\n{version}")
            line.addWidget(name_label, 1)
            button = QPushButton()
            button.setMinimumWidth(132)
            button.clicked.connect(lambda checked=False, k=key: self._catalog(k))
            line.addWidget(button)
            self._buttons.append(button)
            self._rows.append((packages, button))
            layout.addWidget(row)
        self.installed_label = QLabel()
        self.installed_label.setWordWrap(True)
        layout.addWidget(self.installed_label)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(100)
        self.log.setMinimumHeight(75)
        layout.addWidget(self.log, 1)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        layout.addWidget(self.progress)
        self.close_button = QPushButton(self._text("engine_close", "Close"))
        self.close_button.clicked.connect(self.accept)
        layout.addWidget(self.close_button)
        self._refresh()

    def _text(self, key, fallback):
        value = self._tr(key)
        return fallback if value == key else value

    def _refresh(self):
        installed = set(self.manager.installed())
        for packages, button in self._rows:
            present = all(name in installed for name in packages)
            button.setText(self._text("engine_verify", "Verify installed") if present
                           else self._text("engine_download", "Download & install"))
        self.installed_label.setText(
            self._text("engine_installed", "Installed packages: {}").format(len(installed)))

    def _progress_translator(self):
        # Snapshot on the GUI thread; worker never reads host widgets.
        values = {key: self._tr(key) for key in ("engine_download", "engine_verify")}
        return values.__getitem__

    def _catalog(self, key):
        translate = self._progress_translator()
        self._start(lambda progress: self.manager.install_catalog(key, progress, translate=translate))

    def _archive(self):
        if self._thread is not None:
            return
        paths = self._picker(self, self._text("engine_archive", "Install from ZIP…"),
                             f"{self._tr('filter_zip')} (*.zip)")
        if not paths:
            return
        question = QMessageBox(self)
        question.setWindowTitle(self.windowTitle())
        question.setIcon(QMessageBox.Icon.Warning)
        question.setText(self._tr("engine_trust"))
        confirm = question.addButton(self._tr("confirm"), QMessageBox.ButtonRole.AcceptRole)
        cancel = question.addButton(self._tr("cancel"), QMessageBox.ButtonRole.RejectRole)
        question.setDefaultButton(cancel)
        question.setEscapeButton(cancel)
        question.exec()
        if question.clickedButton() is confirm:
            path = Path(paths[0])
            translate = self._progress_translator()
            self._start(lambda progress: self.manager.install_archive(path, progress, translate=translate))

    def _start(self, action):
        if self._thread is not None:
            return
        self.log.clear()
        for button in self._buttons:
            button.setEnabled(False)
        self.close_button.setEnabled(False)
        self.progress.show()
        thread = EngineInstallThread(action, self)
        self._thread = thread
        thread.progress.connect(self.log.appendPlainText, Qt.ConnectionType.QueuedConnection)
        thread.finished.connect(self._finished, Qt.ConnectionType.QueuedConnection)
        thread.start()

    @Slot()
    def _finished(self):
        thread = self._thread
        if thread is None:
            return
        thread.wait()
        error = thread.error
        self._thread = None
        thread.deleteLater()
        self.progress.hide()
        for button in self._buttons:
            button.setEnabled(True)
        self.close_button.setEnabled(True)
        self._refresh()
        if error:
            self.log.appendPlainText(self._text("engine_failure", "Installation / verification failed:"))
            self.log.appendPlainText(error)
        else:
            self.log.appendPlainText(self._text("engine_success", "Engine verified successfully."))

    def reject(self):
        if self._thread is None:
            super().reject()

    def accept(self):
        if self._thread is None:
            super().accept()

    def closeEvent(self, event):
        if self._thread is not None:
            event.ignore()
        else:
            super().closeEvent(event)
