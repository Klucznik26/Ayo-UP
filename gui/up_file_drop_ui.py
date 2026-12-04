from PySide6.QtCore import QPropertyAnimation, QEasingCurve, Signal
from PySide6.QtGui import QColor, Qt, QPixmap
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QSizePolicy, QStackedLayout, QVBoxLayout

from core.up_settings_logic import SettingsLogic
from gui.up_before_after_compare_ui import BeforeAfterCompareUI
from gui.up_file_drop_widgets import FileDropImageUI


class FileDropUI(QFrame):
    files_dropped = Signal(list)

    def __init__(self, parent=None, *, translate=None, theme_provider=None):
        super().__init__(parent)
        self._tr = translate or SettingsLogic.tr
        self._preview_cache = {}
        self._preview_anim = None
        self._preview_path = None
        self._empty_key = 'open_image'
        self.setObjectName('rightPanel')
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumWidth(240)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30); shadow.setOffset(0, 6); shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        layout = QVBoxLayout(self); layout.setContentsMargins(15, 15, 15, 15)
        self.stack_host = QFrame(self)
        self.stack_host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.stack_host.setStyleSheet('background: transparent; border: none;')
        self.stack_layout = QStackedLayout(self.stack_host)
        self.stack_layout.setContentsMargins(0, 0, 0, 0)
        self.stack_layout.setStackingMode(QStackedLayout.StackingMode.StackOne)
        self.preview_label = FileDropImageUI(on_drop=self.files_dropped.emit, theme_provider=theme_provider)
        self.preview_label.setObjectName('dropArea')
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setWordWrap(True)
        self.preview_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.compare_widget = BeforeAfterCompareUI(self.stack_host, translate=self._tr)
        self.compare_widget.setObjectName('dropArea')
        self.compare_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.stack_layout.addWidget(self.preview_label)
        self.stack_layout.addWidget(self.compare_widget)
        self.stack_layout.setCurrentWidget(self.preview_label)
        layout.addWidget(self.stack_host, 1)
        self.preview_label.viewport_resized.connect(self._resize_preview)
        self.retranslate_ui()

    def _resize_preview(self):
        # The layout determines the viewport; never derive width from height.
        # Keep the comparison widget and its divider intact on window resize.
        if self.stack_layout.currentWidget() is not self.preview_label:
            return
        if self._preview_path and self.preview_label.width() > 0 and self.preview_label.height() > 0:
            self._stop_preview_animation()
            self.preview_label.setPixmap(self._get_preview_pixmap(self._preview_path))

    def _stop_preview_animation(self):
        if self._preview_anim is not None:
            self._preview_anim.stop()
        self.preview_label._next_pixmap = None
        self.preview_label.set_rotation(0)

    def show_preview(self, image_path: str):
        self._stop_preview_animation()
        self._preview_path = image_path
        self.stack_layout.setCurrentWidget(self.preview_label)
        pixmap = self._get_preview_pixmap(image_path)
        self.preview_label.current_path = image_path
        self.preview_label.setPixmap(pixmap)
        self.preview_label.set_rotation(0)
        self.compare_widget.clear_images()
        self.stack_layout.setCurrentWidget(self.preview_label)

    def show_comparison(self, before_path: str, after_path: str):
        self._stop_preview_animation()
        self._preview_path = before_path
        self.preview_label.current_path = before_path
        self.compare_widget.set_images(before_path, after_path)
        self.stack_layout.setCurrentWidget(self.compare_widget)

    def transition_preview(self, image_path: str):
        if self.stack_layout.currentWidget() is not self.preview_label:
            self.show_preview(image_path)
            return
        self._preview_path = image_path
        pixmap = self._get_preview_pixmap(image_path)
        current = self.preview_label.pixmap()
        if current is None or current.isNull() or image_path == self.preview_label.current_path:
            self.preview_label.current_path = image_path
            self.preview_label.setPixmap(pixmap)
            self.preview_label.set_rotation(0)
            return
        if self._preview_anim is not None:
            self._preview_anim.stop()
        self.preview_label.current_path = image_path
        self.preview_label.set_next_pixmap(pixmap)
        self._preview_anim = QPropertyAnimation(self.preview_label, b'rotation', self)
        self._preview_anim.setDuration(180)
        self._preview_anim.setStartValue(0.0)
        self._preview_anim.setEndValue(-88.0)
        self._preview_anim.setEasingCurve(QEasingCurve.InOutCubic)
        self._preview_anim.finished.connect(self.preview_label.apply_next_image)
        self._preview_anim.start()

    def _get_preview_pixmap(self, image_path: str) -> QPixmap:
        key = (image_path, self.preview_label.width(), self.preview_label.height())
        pixmap = self._preview_cache.get(key)
        if pixmap is None:
            pixmap = QPixmap(image_path).scaled(self.preview_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self._preview_cache[key] = pixmap
            if len(self._preview_cache) > 16:
                self._preview_cache.pop(next(iter(self._preview_cache)))
        return pixmap

    def reset_preview(self):
        if self._preview_anim is not None:
            self._preview_anim.stop()
        self._preview_path = None
        self.preview_label.current_path = None
        self.preview_label.clear()
        self.preview_label._next_pixmap = None
        self.preview_label.set_rotation(0)
        self.compare_widget.clear_images()
        self.stack_layout.setCurrentWidget(self.preview_label)
        self._empty_key = 'completed'
        self.preview_label.setText(self._tr(self._empty_key))

    def retranslate_ui(self):
        if not self.preview_label.pixmap() or self.preview_label.pixmap().isNull():
            self.preview_label.setText(self._tr(self._empty_key))
        self.compare_widget.update()
