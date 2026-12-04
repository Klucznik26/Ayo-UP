#!/usr/bin/env python3
"""Build a Qt 6 shader locally and run the standalone material lab."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QUrl, qVersion
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

ROOT = Path(__file__).resolve().parent

def main():
    qsb = shutil.which("pyside6-qsb") or shutil.which("qsb")
    if not qsb:
        print("Brak pyside6-qsb / qsb w PATH.", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory(prefix="ayoup-qml-") as tmp:
        shader = Path(tmp) / "material.frag.qsb"
        try:
            subprocess.run([qsb, "--glsl", "100 es,120,150", "--hlsl", "50",
                            "--msl", "12", "-o", str(shader),
                            str(ROOT / "material.frag")], check=True)
        except subprocess.CalledProcessError as exc:
            print("Kompilacja shadera nie powiodła się.", file=sys.stderr)
            return exc.returncode or 1
        print(f"Qt {qVersion()} | Shader: {shader}", flush=True)
        app = QGuiApplication(sys.argv)
        engine = QQmlApplicationEngine()
        engine.setInitialProperties({"shaderUrl": QUrl.fromLocalFile(str(shader))})
        engine.load(QUrl.fromLocalFile(str(ROOT / "Main.qml")))
        if not engine.rootObjects():
            return 2
        return app.exec()

if __name__ == "__main__":
    sys.exit(main())
