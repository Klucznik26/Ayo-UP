import os

from PySide6.QtCore import QSize, Signal, QEvent, QTimer
from PySide6.QtGui import QIcon, QColor, Qt, QPixmap
from PySide6.QtWidgets import QApplication, QFrame, QGraphicsDropShadowEffect, QPushButton, QSpacerItem, QSizePolicy, QVBoxLayout

from config.version import VERSION
from core.up_icon_crop_logic import crop_alpha_pixmap
from core.up_settings_logic import SettingsLogic
from core.up_theme_selector_logic import ThemeSelectorLogic


class SettingsUI(QFrame):
    close_requested = Signal()
    language_changed = Signal()

    def __init__(self, parent=None, *, core=None, translate=None, theme_provider=None):
        super().__init__(parent)
        self._core = core
        self._tr = translate or SettingsLogic.tr
        self._theme_provider = theme_provider
        self.setObjectName('narrowPanel')
        self._carbon_background = None
        self.setFixedWidth(60)
        self._restore_panel_shadow()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(20)
        self.btn_logo = QPushButton(); self.btn_logo.setObjectName('iconButton')
        self.btn_lang = QPushButton('🌐\uFE0E'); self.btn_lang.setObjectName('iconButton')
        self.btn_theme = QPushButton('⚙'); self.btn_theme.setObjectName('iconButton')
        self.btn_close = QPushButton('⏻'); self.btn_close.setObjectName('iconButton'); self.btn_close.setProperty('danger', True)
        for button in (self.btn_logo, self.btn_lang, self.btn_theme, self.btn_close):
            button.setCursor(Qt.PointingHandCursor)
            button.setFixedSize(44, 44)
            button.installEventFilter(self)
        self.btn_logo.clicked.connect(self._open_info)
        self.btn_lang.clicked.connect(self._open_language_selector)
        self.btn_theme.clicked.connect(self._open_quality_settings)
        self.btn_close.clicked.connect(self.close_requested.emit)
        layout.addWidget(self.btn_logo, 0, Qt.AlignCenter)
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        layout.addWidget(self.btn_lang, 0, Qt.AlignCenter)
        layout.addWidget(self.btn_theme, 0, Qt.AlignCenter)
        layout.addWidget(self.btn_close, 0, Qt.AlignCenter)
        self.retranslate_ui()
        QTimer.singleShot(0, self._load_icons)
        self._install_carbon_background()

    def _restore_panel_shadow(self):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)

    def _install_carbon_background(self):
        from gui.up_carbon_panel_ui import create_carbon_background

        view = create_carbon_background(self)
        if view is None:
            return
        self._carbon_background = view
        # A QWidget graphics effect over a Quick render target is not reliable.
        # Remove the panel effect; the silver orbit is drawn on the buttons.
        self.setGraphicsEffect(None)
        view.setGeometry(self.rect())
        view.lower()
        for button in (self.btn_logo, self.btn_lang, self.btn_theme, self.btn_close):
            button.raise_()
        view.sceneGraphError.connect(self._carbon_failed)
        root = view.rootObject()
        if hasattr(root, "shaderFailedChanged"):
            root.shaderFailedChanged.connect(self._check_carbon_shader)
        view.show()
        QTimer.singleShot(0, self._check_carbon_shader)

    def _check_carbon_shader(self):
        view = self._carbon_background
        if view is not None:
            root = view.rootObject()
            if root is not None and root.property("shaderFailed"):
                self._carbon_failed("ShaderEffect", root.property("shaderLog"))

    def _carbon_failed(self, *details):
        view = self._carbon_background
        if view is None:
            return
        print("[AyoUP] Carbon render failed:", *details)
        self._carbon_background = None
        view.hide()
        view.deleteLater()
        self._restore_panel_shadow()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        view = getattr(self, "_carbon_background", None)
        if view is not None:
            view.setGeometry(self.rect())

    def eventFilter(self, obj, event):
        # Icon enlargement; the shared silver orbit supplies hover lighting.
        if event.type() == QEvent.Enter:
            if obj in (self.btn_lang, self.btn_theme, self.btn_close):
                obj.setIconSize(QSize(35, 35)) # Powiększenie z 32 na 35 (ok. 10%)
            elif obj == self.btn_logo:
                obj.setIconSize(QSize(43, 43)) # Powiększenie z 39 na 43 (ok. 10%)
        elif event.type() == QEvent.Leave:
            if obj in (self.btn_lang, self.btn_theme, self.btn_close):
                obj.setIconSize(QSize(32, 32)) # Powrót do pierwotnego rozmiaru
            elif obj == self.btn_logo:
                obj.setIconSize(QSize(39, 39)) # Powrót do pierwotnego rozmiaru
        return super().eventFilter(obj, event)

    def _load_icons(self):
        # Używamy ścieżek absolutnych, by zawsze trafiały w prawidłowe miejsce
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        logo_path = os.path.normpath(os.path.join(current_dir, '..', 'assets', 'AUP.png'))
        if os.path.exists(logo_path):
            self.btn_logo.setIcon(QIcon(logo_path))
            self.btn_logo.setIconSize(QSize(39, 39))
        else:
            self.btn_logo.setText('A')
            print(f"[DEBUG] Nie znaleziono logo: {logo_path}")
            
        icons_dir = os.path.normpath(os.path.join(current_dir, '..', 'assets', 'icons'))
        for button, stem, fallback in (
            (self.btn_lang, 'languages', '🌐\uFE0E'),
            (self.btn_theme, 'settings', '⚙'),
            (self.btn_close, 'exit', '⏻'),
        ):
            svg_path = os.path.join(icons_dir, stem + '_outline.svg')
            icon = QIcon(svg_path)
            if os.path.isfile(svg_path) and not icon.pixmap(QSize(32, 32)).isNull():
                button.setText('')
                button.setIcon(icon)
                button.setIconSize(QSize(32, 32))
                continue

            # Retain original PNG icons as a fallback if SVG loading fails.
            png_path = os.path.join(icons_dir, stem + '.png')
            pixmap = QPixmap(png_path)
            if not pixmap.isNull():
                button.setText('')
                button.setIcon(QIcon(crop_alpha_pixmap(pixmap)))
                button.setIconSize(QSize(32, 32))
            else:
                button.setText(fallback)
                print(f"[DEBUG] Nie znaleziono ikony: {svg_path} / {png_path}")

    def _open_info(self):
        from gui.up_settings_info_ui import SettingsInfoUI

        SettingsInfoUI(VERSION, parent=self).exec()

    def _open_language_selector(self):
        from gui.up_settings_language_ui import SettingsLanguageUI

        dialog = SettingsLanguageUI(self)
        dialog.language_selected.connect(self._apply_language)
        dialog.exec()

    def _open_quality_settings(self):
        from gui.up_quality_settings_ui import UpQualitySettingsUI
        from core.up_quality_logic import load_quality, save_quality
        from core.up_image_upscale_logic import ImageUpscaleLogic
        core = self._core
        if core is not None and (core.busy or core.paused):
            return
        if core is not None:
            options = core.get_quality_options()
            levels = core.get_noise_levels()
            apply = core.set_quality_options
        else:
            model = ImageUpscaleLogic.get_active_model_name()
            options = load_quality(model)
            levels = ImageUpscaleLogic.get_noise_levels()
            apply = lambda value: save_quality(model, value)
        dialog = UpQualitySettingsUI(self, options=options, noise_levels=levels,
                                     theme_action=self._open_theme_selector, apply_action=apply,
                                     translate=self._tr, theme_provider=self._theme_provider)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def _open_theme_selector(self, parent=None):
        from gui.up_theme_selector_ui import ThemeSelectorUI

        dialog = ThemeSelectorUI(parent or self)
        dialog.theme_selected.connect(self._apply_theme)
        dialog.exec()

    def _apply_language(self, code):
        SettingsLogic.set_language(code)
        SettingsLogic.setup_qt_translations(QApplication.instance())
        self.language_changed.emit()

    def _apply_theme(self, code):
        SettingsLogic.set_theme(code)
        ThemeSelectorLogic.apply(QApplication.instance())
        if self._carbon_background is not None:
            from gui.up_carbon_panel_ui import background_color
            self._carbon_background.setClearColor(background_color(self))

    def retranslate_ui(self):
        tr = self._tr
        self.btn_lang.setToolTip(tr('settings_language'))
        self.btn_theme.setToolTip(tr('settings'))
        self.btn_close.setToolTip(tr('exit'))
        self.btn_logo.setToolTip(tr('app_info'))
