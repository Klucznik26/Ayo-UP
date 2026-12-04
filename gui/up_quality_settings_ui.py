"""Independent, themed quality settings dialog for AyoUP or an embedding host."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFrame, QHBoxLayout,
                               QLabel, QPushButton, QSlider, QVBoxLayout, QWidget)

from core.up_quality_logic import QualityOptions, NOISE_LEVELS
from core.up_settings_logic import SettingsLogic
from core.up_theme_selector_logic import ThemeSelectorLogic
from gui.up_file_dialog_ui import FileDialogTitleBar, _color


class UpQualitySettingsUI(QDialog):
    """Apply commits quality; Cancel leaves it untouched. Theme is independent."""
    def __init__(self, parent=None, *, options=None, noise_levels=("auto",),
                 theme_action=None, apply_action=None, translate=None, theme_provider=None):
        super().__init__(parent)
        self._tr = translate or SettingsLogic.tr
        self._theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self._theme_action = theme_action
        self._apply_action = apply_action
        self._noise_levels = set(noise_levels) | {"auto"}
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setWindowTitle(self._tr("settings"))
        self.setObjectName("ayoQualityDialog")
        self.setMinimumWidth(490)
        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(1, 1, 1, 1)
        self._outer.setSpacing(0)
        self._titlebar = None
        panel = QWidget(self)
        self._outer.addWidget(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        self.theme_button = QPushButton()
        self.theme_button.clicked.connect(self._choose_theme)
        self.theme_button.setVisible(theme_action is not None)
        layout.addWidget(self.theme_button)

        quality_panel = QFrame(panel)
        quality_panel.setObjectName("glassPanel")
        quality_layout = QVBoxLayout(quality_panel)
        quality_layout.setContentsMargins(14, 14, 14, 14)
        quality_layout.setSpacing(10)
        layout.addWidget(quality_panel)
        noise_label = QLabel(self._tr("quality_noise"))
        noise_label.setWordWrap(True)
        quality_layout.addWidget(noise_label)
        self.noise_combo = QComboBox()
        for level in NOISE_LEVELS:
            self.noise_combo.addItem(self._tr("quality_" + level), level)
            self.noise_combo.model().item(self.noise_combo.count()-1).setEnabled(level in self._noise_levels)
        quality_layout.addWidget(self.noise_combo)
        self.noise_hint = QLabel(self._tr("quality_unavailable"))
        self.noise_hint.setProperty("secondary", True)
        self.noise_hint.setWordWrap(True)
        self.noise_hint.setVisible(len(self._noise_levels) < len(NOISE_LEVELS))
        quality_layout.addWidget(self.noise_hint)

        detail_row = QHBoxLayout()
        detail_label = QLabel(self._tr("quality_detail"))
        detail_label.setWordWrap(True)
        detail_row.addWidget(detail_label, 1)
        self.detail_value = QLabel("100%")
        detail_row.addWidget(self.detail_value)
        quality_layout.addLayout(detail_row)
        self.detail_slider = QSlider(Qt.Orientation.Horizontal)
        self.detail_slider.setRange(0, 100)
        self.detail_slider.setSingleStep(5)
        self.detail_slider.setPageStep(10)
        self.detail_slider.setTickInterval(10)
        self.detail_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.detail_slider.valueChanged.connect(lambda value: self.detail_value.setText(f"{value}%"))
        quality_layout.addWidget(self.detail_slider)
        detail_hint = QLabel(self._tr("quality_detail_hint"))
        detail_hint.setWordWrap(True)
        detail_hint.setProperty("secondary", True)
        quality_layout.addWidget(detail_hint)
        self.colors_check = QCheckBox(self._tr("quality_color"))
        quality_layout.addWidget(self.colors_check)
        color_hint = QLabel(self._tr("quality_color_hint"))
        color_hint.setWordWrap(True)
        color_hint.setProperty("secondary", True)
        quality_layout.addWidget(color_hint)

        buttons = QHBoxLayout()
        defaults = QPushButton(self._tr("quality_defaults"))
        defaults.clicked.connect(lambda: self.set_options(QualityOptions()))
        buttons.addWidget(defaults)
        buttons.addStretch(1)
        cancel = QPushButton(self._tr("cancel"))
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        apply = QPushButton(self._tr("apply"))
        apply.setObjectName("runButton")
        apply.clicked.connect(self.accept)
        buttons.addWidget(apply)
        layout.addLayout(buttons)
        self.set_options(options or QualityOptions())
        self._refresh_theme()

    def set_options(self, options):
        selected = options.noise if options.noise in self._noise_levels else "auto"
        self.noise_combo.setCurrentIndex(self.noise_combo.findData(selected))
        self.detail_slider.setValue(options.detail)
        self.detail_value.setText(f"{options.detail}%")
        self.colors_check.setChecked(options.protect_colors)

    def options(self):
        return QualityOptions(self.noise_combo.currentData(), self.detail_slider.value(),
                              self.colors_check.isChecked())

    def accept(self):
        if self._apply_action is not None and self._apply_action(self.options()) is False:
            return
        super().accept()

    def _choose_theme(self):
        if self._theme_action is not None:
            self._theme_action(self)
            self._refresh_theme()

    def _refresh_theme(self):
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
        theme.update(self._theme_provider())
        self.setStyleSheet(
            f"QDialog#ayoQualityDialog {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        if self._titlebar is not None:
            self._outer.removeWidget(self._titlebar)
            self._titlebar.hide()
            self._titlebar.deleteLater()
        self._titlebar = FileDialogTitleBar(
            self, theme, _color(theme["icon_color"], palette, role.WindowText),
            _color(theme["title"], palette, role.WindowText),
            _color(theme["selection_text"], palette, role.HighlightedText),
            _color(theme["text_muted"], palette, role.Mid),
            emblem_shape='<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
            translate=self._tr,
        )
        self._outer.insertWidget(0, self._titlebar)
        self.theme_button.setText(self._tr("select_theme_title") + "…")
