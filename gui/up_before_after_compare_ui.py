from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from core.up_settings_logic import SettingsLogic


class BeforeAfterCompareUI(QWidget):
    def __init__(self, parent=None, *, translate=None):
        super().__init__(parent)
        self._tr = translate or SettingsLogic.tr
        self._before_path = None
        self._after_path = None
        self._before_pixmap = QPixmap()
        self._after_pixmap = QPixmap()
        self._divider_ratio = 0.5
        self._dragging = False
        self.setMouseTracking(True)

    def has_images(self) -> bool:
        return not self._before_pixmap.isNull() and not self._after_pixmap.isNull()

    def set_images(self, before_path: str, after_path: str):
        self._before_path = before_path
        self._after_path = after_path
        self._before_pixmap = QPixmap(before_path)
        self._after_pixmap = QPixmap(after_path)
        self._divider_ratio = 0.5
        self.update()

    def clear_images(self):
        self._before_path = None
        self._after_path = None
        self._before_pixmap = QPixmap()
        self._after_pixmap = QPixmap()
        self._divider_ratio = 0.5
        self.update()

    def _content_rect(self):
        return self.rect().adjusted(8, 8, -8, -8)

    def _target_rect(self):
        rect = self._content_rect()
        reference = self._after_pixmap if not self._after_pixmap.isNull() else self._before_pixmap
        if rect.width() <= 0 or rect.height() <= 0 or reference.isNull():
            return rect
        scaled = reference.size().scaled(rect.size(), Qt.AspectRatioMode.KeepAspectRatio)
        x = rect.x() + (rect.width() - scaled.width()) / 2
        y = rect.y() + (rect.height() - scaled.height()) / 2
        return rect.adjusted(
            int(x - rect.x()),
            int(y - rect.y()),
            -int(rect.width() - scaled.width() - (x - rect.x())),
            -int(rect.height() - scaled.height() - (y - rect.y())),
        )

    def _scaled_pixmap(self, pixmap: QPixmap, target_rect):
        if pixmap.isNull() or not target_rect.isValid():
            return QPixmap()
        return pixmap.scaled(
            target_rect.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _divider_x(self, target_rect):
        ratio = max(0.0, min(1.0, self._divider_ratio))
        return int(target_rect.left() + (target_rect.width() * ratio))

    def _set_divider_from_pos(self, x_pos: int):
        target_rect = self._target_rect()
        if not target_rect.isValid() or target_rect.width() <= 0:
            return
        clamped = max(target_rect.left(), min(target_rect.right(), x_pos))
        self._divider_ratio = (clamped - target_rect.left()) / max(1, target_rect.width())
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.has_images():
            self._dragging = True
            self._set_divider_from_pos(event.position().toPoint().x())
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging and self.has_images():
            self._set_divider_from_pos(event.position().toPoint().x())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._dragging:
            self._dragging = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        if not self.has_images():
            super().paintEvent(event)
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        target_rect = self._target_rect()
        if not target_rect.isValid():
            return

        before_scaled = self._scaled_pixmap(self._before_pixmap, target_rect)
        after_scaled = self._scaled_pixmap(self._after_pixmap, target_rect)
        if before_scaled.isNull() or after_scaled.isNull():
            return

        draw_rect = target_rect
        divider_x = self._divider_x(draw_rect)

        painter.save()
        painter.setClipRect(draw_rect.left(), draw_rect.top(), max(0, divider_x - draw_rect.left()), draw_rect.height())
        painter.drawPixmap(draw_rect, before_scaled)
        painter.restore()

        painter.save()
        painter.setClipRect(divider_x, draw_rect.top(), max(0, draw_rect.right() - divider_x + 1), draw_rect.height())
        painter.drawPixmap(draw_rect, after_scaled)
        painter.restore()

        painter.setPen(QPen(QColor(255, 255, 255, 210), 2))
        painter.drawLine(divider_x, draw_rect.top(), divider_x, draw_rect.bottom())

        handle_rect = draw_rect.adjusted(0, 0, 0, 0)
        center_y = handle_rect.center().y()
        painter.setBrush(QColor(255, 255, 255, 235))
        painter.setPen(QPen(QColor(16, 24, 32, 180), 1))
        painter.drawRoundedRect(divider_x - 12, center_y - 18, 24, 36, 10, 10)

        font = painter.font()
        font.setPointSize(9)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(255, 255, 255, 220))
        painter.drawText(draw_rect.adjusted(12, 10, -12, -10), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, self._tr("compare_before"))
        painter.drawText(draw_rect.adjusted(12, 10, -12, -10), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight, self._tr("compare_after"))

        super().paintEvent(event)
