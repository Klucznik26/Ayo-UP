#!/usr/bin/env python3
"""Temporary AyoUP sidebar material lab. Run from the AyoUP project directory."""
import math
import random
import runpy
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
LAUNCHER = ROOT / 'AyoUp.py'
if not LAUNCHER.is_file():
    raise SystemExit(f'Nie znaleziono {LAUNCHER}. Uruchom tester z katalogu AyoUP.')
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QImage, QPainter, QPainterPath, QKeySequence, QShortcut
from PySide6.QtWidgets import QFrame
from gui.up_main_ui import MainUI

MATERIALS = [
    ('Oryginalny motyw', None),
    ('Jasne szczotkowane aluminium', ('metal', (170, 174, 178))),
    ('Ciemny szczotkowany tytan', ('metal', (77, 83, 91))),
    ('Szczotkowana miedź', ('metal', (145, 98, 76))),
    ('Włókno węglowe', ('carbon', (43, 46, 50))),
    ('Matowa ceramika', ('matte', (193, 195, 190))),
    ('Czarny kamień', ('stone', (37, 39, 43))),
]


def texture(path, material, width=120, height=1320):
    kind, rgb = material
    rng = random.Random(391)
    raw = bytearray(width * height * 3)
    # Vertical brushed grain and asymmetric cylindrical lighting.
    # Broad, high-contrast longitudinal scratches survive downscaling
    # from the 120px texture to the 60px sidebar.
    coarse_grain = [rng.uniform(-20, 20) for _ in range((width + 3)//4 + 1)]
    column_grain = []
    for x in range(width):
        i, fraction = divmod(x, 4)
        fraction /= 4
        broad = coarse_grain[i] * (1-fraction) + coarse_grain[i+1] * fraction
        fine = 9 * math.sin(x * 2 * math.pi / 6.5)
        column_grain.append(broad + fine + rng.gauss(0, 3.2))
    metal_profile = []
    for x in range(width):
        u = x / max(1, width - 1)
        t = 2 * u - 1
        cylinder = 26 * (1 - t*t) - 7 * abs(t)**1.7
        specular = 8 * math.exp(-((u - .34) / .11)**2)
        bevel = -5 if x < 2 or x > width - 3 else 0
        metal_profile.append(column_grain[x] + cylinder + specular + bevel)

    pos = 0
    for y in range(height):
        v = y / max(1, height - 1)
        for x in range(width):
            u = x / max(1, width - 1)
            if kind == 'metal':
                delta = metal_profile[x] + rng.gauss(0, .75)
                delta += .8 * math.sin(y * .018 + x * .03)
                delta -= 2 * abs(v - .5)**1.35
            elif kind == 'carbon':
                cell = 12
                weave = (x//cell + y//cell) % 2
                frac = (x % cell if weave else y % cell) / cell
                delta = (10 if weave else -7) + 6*math.sin(math.pi*frac) + rng.gauss(0, .9)
            elif kind == 'matte':
                delta = rng.gauss(0, 2.2) + 3*math.sin(math.pi*u) - 1
            else:
                delta = rng.gauss(0, 3) + 4*math.sin(x*.15+y*.013) + 3*math.sin(y*.08-x*.04)
            for base in rgb:
                raw[pos] = max(0, min(255, round(base+delta)))
                pos += 1
    source = QImage(bytes(raw), width, height, width*3, QImage.Format.Format_RGB888).copy()
    result = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, width, height), 27, 27)
    painter.setClipPath(clip)
    painter.drawImage(0, 0, source)
    painter.end()
    if not result.save(str(path), 'PNG'):
        raise RuntimeError(f'Nie można zapisać tekstury {path}')


with tempfile.TemporaryDirectory(prefix='ayoup-textures-') as tmp:
    # AyoUP 1.7.1 builds its workspace asynchronously via QTimer.
    # Hook the actual workspace construction rather than the window constructor.
    hook_name = '_build_ui' if hasattr(MainUI, '_build_ui') else '__init__'
    original_build = getattr(MainUI, hook_name)

    def instrumented_build(self, *args, **kwargs):
        original_build(self, *args, **kwargs)
        if hasattr(self, '_texture_lab_shortcuts'):
            return
        panel = self.findChild(QFrame, 'narrowPanel')
        if panel is None:
            print('Tester: nie znaleziono QFrame#narrowPanel; aplikacja działa bez zmian.', flush=True)
            return
        original_style = panel.styleSheet()
        index = 0

        def select(n):
            nonlocal index
            index = n % len(MATERIALS)
            name, material = MATERIALS[index]
            if material is None:
                panel.setStyleSheet(original_style)
            else:
                file = Path(tmp) / f'material-{index}.png'
                if not file.exists():
                    texture(file, material)
                panel.setStyleSheet(original_style + '\n' + (
                    'QFrame#narrowPanel {'
                    'background: transparent; border: 0px; border-radius: 0px; '
                    f'border-image: url("{file.as_posix()}") 0 0 0 0 stretch stretch;'
                    '}'
                ))
            print(f'Tekstura {index}/{len(MATERIALS)-1}: {name}', flush=True)

        self._texture_lab_shortcuts = []
        for key, action in [('F6', lambda: select(index+1)),
                            ('Shift+F6', lambda: select(index-1)),
                            ('F7', lambda: select(0))]:
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.activated.connect(action)
            self._texture_lab_shortcuts.append(shortcut)
        select(1)
        print('F6: następna | Shift+F6: poprzednia | F7: oryginalny motyw', flush=True)

    setattr(MainUI, hook_name, instrumented_build)
    sys.argv = [str(LAUNCHER)]
    runpy.run_path(str(LAUNCHER), run_name='__main__')
