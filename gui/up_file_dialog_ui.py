"""Themed Qt file picker navigation icons (independent of desktop icon theme)."""
from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFileDialog, QToolButton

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


def create_file_dialog(parent, title, mode, filters=""):
    dialog = QFileDialog(parent)
    dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    dialog.setWindowTitle(title)
    dialog.setFileMode(mode)
    dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
    if mode == QFileDialog.FileMode.Directory:
        dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)
    if filters:
        dialog.setNameFilter(filters)
    dialog.ensurePolished()
    theme = ThemeSelectorLogic.get_theme()
    palette = dialog.palette()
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
    return dialog


def select_directory(parent, title):
    dialog = create_file_dialog(parent, title, QFileDialog.FileMode.Directory)
    return dialog.selectedFiles()[0] if dialog.exec() and dialog.selectedFiles() else ""


def select_files(parent, title, filters, multiple=False):
    mode = QFileDialog.FileMode.ExistingFiles if multiple else QFileDialog.FileMode.ExistingFile
    dialog = create_file_dialog(parent, title, mode, filters)
    return dialog.selectedFiles() if dialog.exec() else []
