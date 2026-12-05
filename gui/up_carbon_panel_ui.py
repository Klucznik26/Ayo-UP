"""Experimental Qt Quick background for the existing SettingsUI widget.

Reuse the material lab's shader and QML component. No texture images and no
changes to the original QWidget buttons or application logic.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QPalette


MATERIAL_ROOT = Path(__file__).resolve().parents[1] / "experiments" / "qtquick"


def background_color(panel):
    from core.up_theme_selector_logic import ThemeSelectorLogic

    color = QColor(ThemeSelectorLogic.get_theme()["bg_main"])
    if not color.isValid():
        color = panel.palette().color(QPalette.ColorRole.Window)
    return color


def create_carbon_background(panel):
    """Return a hidden QQuickWidget, or None to retain the original QSS."""
    if os.environ.get("AYOUP_CARBON", "1") == "0":
        return None
    if os.environ.get("QT_QUICK_BACKEND", "").lower() == "software" or \
       os.environ.get("QSG_RHI_BACKEND", "").lower() == "software":
        return None

    view = None
    temporary = None
    try:
        from PySide6.QtQuickWidgets import QQuickWidget

        shader = MATERIAL_ROOT / "material.frag.qsb"
        if not shader.is_file():
            qsb = shutil.which("pyside6-qsb") or shutil.which("qsb")
            if not qsb:
                raise RuntimeError("pyside6-qsb / qsb not found")
            temporary = tempfile.TemporaryDirectory(prefix="ayoup-carbon-")
            shader = Path(temporary.name) / "material.frag.qsb"
            subprocess.run(
                [qsb, "--glsl", "100 es,120,150", "--hlsl", "50",
                 "--msl", "12", "-o", str(shader),
                 str(MATERIAL_ROOT / "material.frag")],
                check=True, capture_output=True, text=True, timeout=30,
            )
        view = QQuickWidget(panel)
        view.setObjectName("carbonBackground")
        view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        view.setClearColor(background_color(panel))
        view.setInitialProperties({
            "shaderUrl": QUrl.fromLocalFile(str(shader)),
            "materialMode": 7.0,
            "materialColor": QColor("#252a32"),
            "grainStrength": 1.0,
            "chaos": 0.65,
            "curvature": 0.82,
            "roughness": 0.36,
            "anisotropy": 0.75,
            "lightX": 0.40,
            "lightY": 0.40,
            "lightPower": 1.0,
        })
        view.setSource(QUrl.fromLocalFile(str(MATERIAL_ROOT / "MaterialPanel.qml")))
        if view.status() != QQuickWidget.Status.Ready or view.rootObject() is None:
            raise RuntimeError("; ".join(e.toString() for e in view.errors())
                               or "QML background not ready")
        # Retain the compiled shader for the lifetime of the QQuickWidget.
        view._shader_directory = temporary
        temporary = None
        return view
    except Exception as exc:
        print(f"[AyoUP] Carbon unavailable; using original panel: {exc}")
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr)
        if view is not None:
            view.hide()
            view.deleteLater()
        if temporary is not None:
            temporary.cleanup()
        return None
