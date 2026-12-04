from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette, QPixmap
from PySide6.QtWidgets import QDialog, QFrame, QLabel, QPushButton, QVBoxLayout, QWidget

from core.up_settings_logic import SettingsLogic
from core.up_theme_selector_logic import ThemeSelectorLogic
from gui.up_file_dialog_ui import FileDialogTitleBar, _color


class SettingsInfoUI(QDialog):
    def __init__(self, version: str, base_style: str = '', parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setWindowTitle(self._text('info_title', 'About AyoUP'))
        self.setModal(True)
        self.setFixedSize(450, 680)
        self.setObjectName('ayoInfoDialog')

        theme = ThemeSelectorLogic.get_theme()
        palette = self.palette()
        normal = _color(theme['icon_color'], palette, QPalette.ColorRole.WindowText)
        if theme['name'] == 'emerald':
            normal = QColor("#B7BEC4")
        active = _color(theme['title'], palette, QPalette.ColorRole.WindowText)
        selected = _color(theme['selection_text'], palette, QPalette.ColorRole.HighlightedText)
        disabled = _color(theme['text_muted'], palette, QPalette.ColorRole.Mid)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.addWidget(FileDialogTitleBar(
            self, theme, normal, active, selected, disabled,
            emblem_shape='<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/>',
        ))

        self.main_container = QWidget(self)
        self.main_container.setObjectName('upInfoRoot')
        self.main_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout.addWidget(self.main_container, 1)

        outer = QVBoxLayout(self.main_container)
        outer.setContentsMargins(12, 12, 12, 12)
        self.panel = QFrame(self.main_container)
        self.panel.setObjectName('upInfoPanel')
        outer.addWidget(self.panel)
        panel_layout = QVBoxLayout(self.panel)
        panel_layout.setContentsMargins(8, 8, 8, 16)
        panel_layout.setSpacing(0)

        banner = QLabel()
        self._load_banner(banner)
        panel_layout.addWidget(banner)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(25, 10, 25, 10)
        title = QLabel('AyoUP')
        title.setObjectName('Section')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label = QLabel(f'v {version}')
        version_label.setObjectName('Text')
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description = QLabel(self._text('info_desc_up', 'Powerful upscaler using neural networks to enlarge photos x2 and x4.'))
        description.setObjectName('Text')
        description.setWordWrap(True)
        content_layout.addWidget(title)
        content_layout.addWidget(version_label)
        content_layout.addWidget(description)
        panel_layout.addWidget(content)
        panel_layout.addStretch()

        btn_close = QPushButton(self._text('btn_close', self._text('info_btn_close', 'Close')))
        btn_close.setObjectName('runButton')
        btn_close.clicked.connect(self.accept)
        button_layout = QVBoxLayout()
        button_layout.setContentsMargins(25, 0, 25, 0)
        button_layout.addWidget(btn_close)
        panel_layout.addLayout(button_layout)

        self.setStyleSheet(
            base_style
            + f"QDialog#ayoInfoDialog {{ background: {theme['bg_main']}; border: 1px solid {theme['border']}; }}"
            + f"QWidget#upInfoRoot {{ background: {theme['bg_main']}; border: none; }}"
            + f"QFrame#upInfoPanel {{ background: {theme['panel_bg']}; border-radius: 12px; border: 1px solid {theme['panel_border']}; }}"
            + f"QLabel#Section {{ color: {theme['title']}; font-size: 15px; font-weight: bold; margin-top: 15px; }}"
            + f"QLabel#Text {{ color: {theme['text']}; font-size: 12px; }}"
            + "QPushButton#runButton { padding: 10px; font-weight: bold; }"
        )

    def _text(self, key, fallback):
        value = SettingsLogic.tr(key)
        return fallback if value == key else value

    def _load_banner(self, label: QLabel):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'Ayo2.png'
        if not path.exists():
            return
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            return
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setPixmap(pixmap.scaled(390, 390, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
