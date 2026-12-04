import random

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QWidget


class PreviewFanUI(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.paths = []
        self._scaled_pixmaps = []
        self._source_cache = {}
        self.hub_compact = False
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def set_images(self, paths):
        self.paths = random.sample(paths, 5) if len(paths) > 5 else paths
        self._rebuild_scaled_pixmaps()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.paths:
            self._rebuild_scaled_pixmaps()

    def _rebuild_scaled_pixmaps(self):
        self._scaled_pixmaps = []
        count = min(len(self.paths), 5)
        if not count:
            self.update()
            return
        if self.hub_compact:
            dx, dy, margin = 10, 6, 3
        else:
            dx, dy, margin = 15, 10, 12
        image_width = self.width() - (count - 1) * dx - (margin * 2)
        image_height = self.height() - (count - 1) * dy - (margin * 2)
        if image_width <= 0 or image_height <= 0:
            self.update()
            return
        for path in self.paths[:count]:
            pixmap = self._source_cache.get(path)
            if pixmap is None:
                pixmap = QPixmap(path)
                self._source_cache[path] = pixmap
            if pixmap.isNull():
                self._scaled_pixmaps.append(QPixmap())
                continue
            self._scaled_pixmaps.append(
                pixmap.scaled(int(image_width), int(image_height), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        self.update()

    def paintEvent(self, event):
        if not self.paths:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        count = min(len(self._scaled_pixmaps), 5)
        if self.hub_compact:
            dx, dy, margin = 10, 6, 3
        else:
            dx, dy, margin = 15, 10, 12
        image_width = self.width() - (count - 1) * dx - (margin * 2)
        image_height = self.height() - (count - 1) * dy - (margin * 2)
        if image_width <= 0 or image_height <= 0:
            return
        total_width = image_width + (count - 1) * dx
        total_height = image_height + (count - 1) * dy
        start_x = (self.width() - total_width) / 2
        start_y = (self.height() - total_height) / 2 + (count - 1) * dy
        for index, pixmap in enumerate(self._scaled_pixmaps[:count]):
            if pixmap.isNull():
                continue
            slot_x = start_x + index * dx
            slot_y = start_y - index * dy
            img_x = slot_x + (image_width - pixmap.width()) / 2
            img_y = slot_y + (image_height - pixmap.height()) / 2
            painter.save()
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(255, 255, 255))
            painter.drawRoundedRect(int(img_x) - 4, int(img_y) - 4, pixmap.width() + 8, pixmap.height() + 8, 3, 3)
            painter.drawPixmap(int(img_x), int(img_y), pixmap)
            painter.restore()
