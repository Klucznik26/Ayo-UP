"""Themed Qt file picker navigation icons (independent of desktop icon theme)."""
from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QIcon, QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QSizePolicy, QToolButton, QWidget

from core.up_theme_selector_logic import ThemeSelectorLogic


_SHAPES = {
    "backButton": '<path d="M14.5 5.5 8 12l6.5 6.5"/>',
    "forwardButton": '<path d="m9.5 5.5 6.5 6.5-6.5 6.5"/>',
    "toParentButton": '<path d="M12 19V5m-6 6 6-6 6 6"/>',
    "newFolderButton": '<path d="M3 7V5h6l2 2h10v13H3V7Zm9 4v6m-3-3h6"/>',
    "listModeButton": '<path d="M9 6h12M9 12h12M9 18h12"/><path d="M3 6h1M3 12h1M3 18h1"/>',
    "detailModeButton": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M3 14h18M10 9v11"/>',
}


def _color(value, palette, role):
    color = QColor(value)
    return color if color.isValid() else palette.color(role)


def _navigation_icon(shape, normal, active, selected, disabled):
    icon = QIcon()
    for mode, state, color in (
        (QIcon.Mode.Normal, QIcon.State.Off, normal),
        (QIcon.Mode.Active, QIcon.State.Off, active),
        (QIcon.Mode.Selected, QIcon.State.Off, active),
        (QIcon.Mode.Normal, QIcon.State.On, selected),
        (QIcon.Mode.Active, QIcon.State.On, selected),
        (QIcon.Mode.Selected, QIcon.State.On, selected),
        (QIcon.Mode.Disabled, QIcon.State.Off, disabled),
        (QIcon.Mode.Disabled, QIcon.State.On, disabled),
    ):
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
            'viewBox="0 0 24 24" fill="none" stroke="' + color.name()
            + '" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            + shape + '</svg>'
        )
        renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
        for dpr in (1, 2, 3):
            pixmap = QPixmap(20 * dpr, 20 * dpr)
            pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            renderer.render(painter, QRectF(0, 0, 20 * dpr, 20 * dpr))
            painter.end()
            pixmap.setDevicePixelRatio(dpr)
            icon.addPixmap(pixmap, mode, state)
    return icon


class FileDialogTitleBar(QWidget):
    """Client-side title bar; compositor handles movement where supported."""

    def __init__(self, dialog, theme, normal, active, selected, disabled,
                 emblem_shape='<path d="M3 7V5h6l2 2h10v13H3z"/>', *, translate=None):
        super().__init__(dialog)
        self._dialog = dialog
        self._drag_offset = None
        self.setObjectName("ayoFileTitleBar")
        self.setFixedHeight(42)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#ayoFileTitleBar {{ background: {theme['bg_main']};"
            f" border: none; border-bottom: 1px solid {theme['border']}; }}"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 8, 4)
        layout.setSpacing(8)
        emblem = QLabel(self)
        emblem.setFixedSize(30, 30)
        emblem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        emblem.setPixmap(_navigation_icon(
            emblem_shape, normal, active, selected, disabled,
        ).pixmap(QSize(20, 20)))
        emblem.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(emblem)
        self.title = QLabel(dialog.windowTitle(), self)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet(
            f"color: {theme['title']}; font-size: 13px; font-weight: 600;"
            " background: transparent; border: none;"
        )
        self.title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        dialog.windowTitleChanged.connect(self.title.setText)
        layout.addWidget(self.title, 1)
        close = QToolButton(self)
        close.setFixedSize(30, 30)
        close.setIconSize(QSize(20, 20))
        close.setIcon(_navigation_icon(
            '<path d="m6 6 12 12M18 6 6 18"/>',
            normal, active, selected, disabled,
        ))
        from core.up_settings_logic import SettingsLogic
        tr = translate or SettingsLogic.tr
        close.setToolTip(tr('qt_cancel'))
        close.setAccessibleName(tr('qt_cancel'))
        close.setCursor(Qt.CursorShape.PointingHandCursor)
        close.setStyleSheet(
            "QToolButton { background: transparent; border: 1px solid transparent;"
            " border-radius: 6px; padding: 3px; }"
            f"QToolButton:hover {{ background: {theme['danger_hover']};"
            f" border: 1px solid {theme['danger']}; }}"
        )
        close.clicked.connect(dialog.reject)
        layout.addWidget(close)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self._dialog.windowHandle()
            if handle is not None and handle.startSystemMove():
                event.accept()
                return
            # Wayland does not allow positioning top-level windows manually.
            # Only use a manual fallback on platforms where QWidget.move works.
            if not QGuiApplication.platformName().lower().startswith("wayland"):
                self._drag_offset = (
                    event.globalPosition().toPoint()
                    - self._dialog.frameGeometry().topLeft()
                )
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self._dialog.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_offset = None
        super().mouseReleaseEvent(event)


def _install_title_bar(dialog, theme, normal, active, selected, disabled, translate=None):
    layout = dialog.layout()
    if layout is None:
        return
    dialog.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
    dialog.setObjectName("ayoFileDialog")
    dialog.setStyleSheet(
        f"QFileDialog#ayoFileDialog {{ background: {theme['bg_main']};"
        f" border: 1px solid {theme['border']}; }}"
    )
    # A layout menu bar reserves a full-width strip without changing the
    # QFileDialog's internal grid or replacing its file selection machinery.
    layout.setMenuBar(FileDialogTitleBar(
        dialog, theme, normal, active, selected, disabled, translate=translate,
    ))
    dialog.setSizeGripEnabled(True)


def create_file_dialog(parent, title, mode, filters="", *, theme_provider=None, translate=None):
    dialog = QFileDialog(parent)
    dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    dialog.setWindowTitle(title)
    dialog.setFileMode(mode)
    dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
    if mode == QFileDialog.FileMode.Directory:
        dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)
    if filters:
        dialog.setNameFilter(filters)
    # Explicit labels work even on Qt builds without a catalog for this locale.
    from core.up_settings_logic import SettingsLogic
    tr = translate or SettingsLogic.tr
    for label, key in ((QFileDialog.DialogLabel.LookIn, 'qt_look_in'),
                       (QFileDialog.DialogLabel.FileName, 'qt_file_name'),
                       (QFileDialog.DialogLabel.FileType, 'qt_files_of_type'),
                       (QFileDialog.DialogLabel.Accept, 'qt_open'),
                       (QFileDialog.DialogLabel.Reject, 'qt_cancel')):
        dialog.setLabelText(label, tr(key))
    dialog.ensurePolished()
    palette = dialog.palette()
    # Host palettes may provide only the tokens they override. Fill the
    # dialog's remaining tokens from the current Qt palette, not AyoUP's theme.
    role = QPalette.ColorRole
    defaults = {
        "name": "host",
        "bg_main": palette.color(role.Window).name(),
        "border": palette.color(role.Mid).name(),
        "title": palette.color(role.WindowText).name(),
        "icon_color": palette.color(role.WindowText).name(),
        "text_muted": palette.color(role.Mid).name(),
        "selection_text": palette.color(role.HighlightedText).name(),
        "selection_bg": palette.color(role.Highlight).name(),
        "field_alt_bg": palette.color(role.AlternateBase).name(),
        "accent": palette.color(role.Highlight).name(),
        "danger": "#B54B52",
        "danger_hover": "#87343D",
    }
    theme = {**defaults, **(theme_provider or ThemeSelectorLogic.get_theme)()}
    normal = _color(theme["icon_color"], palette, QPalette.ColorRole.WindowText)
    if theme["name"] == "emerald":
        normal = QColor("#B7BEC4")
    active = _color(theme["title"], palette, QPalette.ColorRole.WindowText)
    selected = _color(theme["selection_text"], palette, QPalette.ColorRole.HighlightedText)
    disabled = _color(theme["text_muted"], palette, QPalette.ColorRole.Mid)
    # Disabled controls remain visible, but distinctly dimmer than enabled ones.
    disabled = QColor.fromRgbF(
        0.65 * disabled.redF() + 0.35 * normal.redF(),
        0.65 * disabled.greenF() + 0.35 * normal.greenF(),
        0.65 * disabled.blueF() + 0.35 * normal.blueF(),
    )
    for name, shape in _SHAPES.items():
        button = dialog.findChild(QToolButton, name)
        if button is None:
            continue
        button.setIcon(_navigation_icon(shape, normal, active, selected, disabled))
        button.setIconSize(QSize(20, 20))
        button.setMinimumSize(30, 30)
        button.setStyleSheet(
            "QToolButton { background: transparent; border: 1px solid transparent;"
            " border-radius: 5px; padding: 3px; }"
            f"QToolButton:hover:!disabled {{ background: {theme['field_alt_bg']};"
            f" border: 1px solid {theme['border']}; }}"
            f"QToolButton:checked, QToolButton:checked:hover {{ background: {theme['selection_bg']};"
            f" border: 1px solid {theme['selection_bg']}; }}"
            f"QToolButton:pressed:!checked {{ background: {theme['field_alt_bg']};"
            f" border: 1px solid {theme['accent']}; }}"
            "QToolButton:disabled { background: transparent; }"
        )
    _install_title_bar(dialog, theme, normal, active, selected, disabled, translate)
    return dialog


def select_directory(parent, title, *, theme_provider=None, translate=None):
    dialog = create_file_dialog(parent, title, QFileDialog.FileMode.Directory, theme_provider=theme_provider, translate=translate)
    return dialog.selectedFiles()[0] if dialog.exec() and dialog.selectedFiles() else ""


def select_files(parent, title, filters, multiple=False, *, theme_provider=None, translate=None):
    mode = QFileDialog.FileMode.ExistingFiles if multiple else QFileDialog.FileMode.ExistingFile
    dialog = create_file_dialog(parent, title, mode, filters, theme_provider=theme_provider, translate=translate)
    return dialog.selectedFiles() if dialog.exec() else []
