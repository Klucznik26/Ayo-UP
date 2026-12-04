from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import QLabel, QSlider

from core.up_settings_logic import SettingsLogic
from core.up_scale_planner import TARGET_SCALES


class ImageUpscaleScaleUI:
    def __init__(self, parent_layout, initial=2, *, translate=None, planner=None):
        self._tr = translate or SettingsLogic.tr
        self._planner = planner
        self._scales = TARGET_SCALES
        self.scale = initial if initial in self._scales else self._scales[0]
        self.label = QLabel()
        self.label.setObjectName('scaleLabel')
        self.label.setAlignment(Qt.AlignCenter)
        parent_layout.addWidget(self.label)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, len(self._scales)-1)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(1)
        self.slider.setTickInterval(1)
        self.slider.setTickPosition(QSlider.TicksBelow)
        self.slider.setValue(self._scales.index(self.scale))
        self.slider.valueChanged.connect(self._on_changed)
        parent_layout.addWidget(self.slider)
        self.retranslate_ui()

    def set_scales(self, scales):
        scales = tuple(s for s in TARGET_SCALES if s in scales)
        if not scales:
            return
        self._scales = scales
        if self.scale not in scales:
            self.scale = scales[0]
        with QSignalBlocker(self.slider):
            self.slider.setRange(0, len(scales)-1)
            self.slider.setValue(scales.index(self.scale))
        self.retranslate_ui()

    def _on_changed(self, index):
        self.scale = self._scales[index]
        self.retranslate_ui()

    def get(self):
        return self.scale

    def retranslate_ui(self):
        self.label.setText(f"{self._tr('scale')}: x{self.scale}")
        route = ''
        if self._planner is not None:
            try:
                plan = self._planner(self.scale)
                route = ' × '.join(str(s) for s in plan.passes)
                if plan.needs_resize:
                    route += f' → ×{plan.target}'
            except (RuntimeError, ValueError, OSError):
                pass
        self.label.setToolTip(route)
        self.slider.setToolTip(route)
