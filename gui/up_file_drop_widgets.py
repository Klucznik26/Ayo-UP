import re

from PySide6.QtCore import Property, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QRadialGradient
from PySide6.QtWidgets import QLabel

from core.up_theme_selector_logic import ThemeSelectorLogic


THEME_DROP_RECIPES = {
    'dark': {'base_key': 'bg_panel_alt', 'primary_key': 'accent', 'secondary_key': 'button_hover', 'border_key': 'border'},
    'light': {'base_key': 'bg_panel_alt', 'primary_key': 'accent', 'secondary_key': 'button_hover', 'border_key': 'border'},
    'creative': {'base_key': 'bg_panel_alt', 'primary_key': 'accent', 'secondary_key': 'button_pressed', 'border_key': 'border'},
    'relax': {'base_key': 'bg_panel_alt', 'primary_key': 'accent', 'secondary_key': 'button_hover', 'border_key': 'border'},
    'arctic': {'base_key': 'bg_panel_alt', 'primary_key': 'accent_hover', 'secondary_key': 'accent', 'border_key': 'border'},
    'system': {'base_key': 'field_bg', 'primary_key': 'accent', 'secondary_key': 'hover', 'border_key': 'border'},
}


class FileDropImageUI(QLabel):
    viewport_resized = Signal()

    def __init__(self, parent=None, on_drop=None, *, theme_provider=None):
        super().__init__(parent)
        self.theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self.on_drop = on_drop
        self.setAcceptDrops(True)
        self.current_path = None
        self._rotation = 0.0
        self._next_pixmap = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.viewport_resized.emit()

    @staticmethod
    def _parse_color(value: str | None, fallback: QColor) -> QColor:
        if not value:
            return QColor(fallback)
        color = QColor(value)
        if color.isValid():
            return color
        match = re.fullmatch(r"rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([0-9.]+))?\)", value.strip())
        if not match:
            return QColor(fallback)
        red, green, blue = (int(match.group(i)) for i in range(1, 4))
        alpha_group = match.group(4)
        alpha = 255
        if alpha_group is not None:
            alpha = round(float(alpha_group) * 255) if '.' in alpha_group else int(alpha_group)
        return QColor(red, green, blue, max(0, min(255, alpha)))

    @staticmethod
    def _parse_radius(value: str | None, fallback: float = 12.0) -> float:
        if not value:
            return fallback
        match = re.search(r"(\d+(?:\.\d+)?)", value)
        return float(match.group(1)) if match else fallback

    def _paint_drop_background(self):
        theme = self.theme_provider()
        recipe = THEME_DROP_RECIPES.get(theme.get('name', 'dark'), THEME_DROP_RECIPES['dark'])
        base_color = self._parse_color(theme.get(recipe['base_key']) or theme.get('bg_panel_alt'), self.palette().color(self.backgroundRole()))
        accent_color = self._parse_color(theme.get(recipe['primary_key']) or theme.get('accent'), self.palette().color(self.foregroundRole()))
        secondary_color = self._parse_color(theme.get(recipe['secondary_key']) or theme.get('button_hover') or theme.get('accent_hover'), accent_color)
        border_color = self._parse_color(theme.get(recipe['border_key']) or theme.get('border'), self.palette().color(self.foregroundRole()))
        radius = self._parse_radius(theme.get('drop_radius'), 12.0)

        accent_glow = QColor(accent_color)
        accent_glow.setAlpha(78)
        accent_mid = QColor(accent_color)
        accent_mid.setAlpha(24)
        secondary_glow = QColor(secondary_color)
        secondary_glow.setAlpha(62)
        secondary_mid = QColor(secondary_color)
        secondary_mid.setAlpha(18)
        transparent_base = QColor(base_color)
        transparent_base.setAlpha(0)
        frame_color = QColor(border_color)
        frame_color.setAlpha(115)

        rect = self.rect().adjusted(1, 1, -1, -1)
        if rect.width() <= 0 or rect.height() <= 0:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)
        painter.setClipPath(path)
        painter.fillPath(path, base_color)

        glow_radius = max(rect.width(), rect.height()) * 0.95
        top_left = QRadialGradient(rect.topLeft(), glow_radius)
        top_left.setColorAt(0.0, accent_glow)
        top_left.setColorAt(0.38, accent_mid)
        top_left.setColorAt(1.0, transparent_base)
        painter.fillPath(path, top_left)

        bottom_right = QRadialGradient(rect.bottomRight(), glow_radius)
        bottom_right.setColorAt(0.0, secondary_glow)
        bottom_right.setColorAt(0.38, secondary_mid)
        bottom_right.setColorAt(1.0, transparent_base)
        painter.fillPath(path, bottom_right)

        painter.setClipping(False)
        painter.setPen(frame_color)
        painter.drawRoundedRect(rect, radius, radius)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [url.toLocalFile() for url in event.mimeData().urls()]
        if paths and self.on_drop:
            self.on_drop(paths)

    def get_rotation(self):
        return self._rotation

    def set_rotation(self, angle):
        self._rotation = angle
        self.update()

    rotation = Property(float, get_rotation, set_rotation)

    def set_next_pixmap(self, pixmap):
        self._next_pixmap = pixmap
        self.update()

    def apply_next_image(self):
        if self._next_pixmap:
            self.setPixmap(self._next_pixmap)
            self._next_pixmap = None
        else:
            self.clear()
        self._rotation = 0.0
        self.update()

    def paintEvent(self, event):
        self._paint_drop_background()
        if not self.pixmap() or self.pixmap().isNull():
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        if self._next_pixmap and not self._next_pixmap.isNull():
            x = (self.width() - self._next_pixmap.width()) // 2
            y = (self.height() - self._next_pixmap.height()) // 2
            painter.drawPixmap(x, y, self._next_pixmap)
        painter.save()
        if self._rotation < 0:
            opacity = 1.0 - (abs(self._rotation) / 90.0)
            painter.setOpacity(max(0.0, min(1.0, opacity)))
        pivot_y = self.height()
        painter.translate(0, pivot_y)
        painter.rotate(self._rotation)
        painter.translate(0, -pivot_y)
        current = self.pixmap()
        x = (self.width() - current.width()) // 2
        y = (self.height() - current.height()) // 2
        painter.drawPixmap(x, y, current)
        painter.restore()
