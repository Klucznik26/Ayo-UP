#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
ROOT="$PWD"
PYTHON="${PYTHON:-/usr/bin/python3}"
APPIMAGETOOL="${APPIMAGETOOL:-$ROOT/../AyoMONITOR/.build-tools/appimagetool-x86_64.AppImage}"
[[ "$(uname -m)" == x86_64 ]] || { echo "x86_64 required" >&2; exit 1; }
"$PYTHON" -c 'import PySide6.QtQuickWidgets, PyInstaller'
[[ -x "$APPIMAGETOOL" ]] || { echo "Missing executable: $APPIMAGETOOL" >&2; exit 1; }
VERSION="$("$PYTHON" -c 'from config.version import VERSION; print(VERSION)')"
QSB="${QSB:-}"
if [[ -z "$QSB" ]]; then
    for candidate in /usr/lib64/qt6/bin/qsb /usr/lib/qt6/bin/qsb; do
        if [[ -x "$candidate" ]]; then QSB="$candidate"; break; fi
    done
fi
if [[ -z "$QSB" ]]; then QSB="$(command -v pyside6-qsb || command -v qsb || true)"; fi
[[ -n "$QSB" ]] || { echo "Missing Qt shader compiler" >&2; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
SHADER="$WORK/material.frag.qsb"
"$QSB" --glsl "100 es,120,150" --hlsl 50 --msl 12 -o "$SHADER" "experiments/qtquick/material.frag"
"$PYTHON" -m PyInstaller --noconfirm --clean --onedir --name "AyoUP" \
    --distpath "$WORK/dist" --workpath "$WORK/build" --specpath "$WORK" \
    --paths "$ROOT" --hidden-import PySide6.QtQuickWidgets --hidden-import PySide6.QtQml \
    --hidden-import PySide6.QtSvg --add-data "$ROOT/assets:assets" --add-data "$ROOT/i18n:i18n" \
    --add-data "$ROOT/gui/PreviewFan.qml:gui" --add-data "$ROOT/experiments/qtquick/MaterialPanel.qml:experiments/qtquick" --add-data "$SHADER:experiments/qtquick" "$ROOT/AyoUp.py"
APPDIR="$WORK/AppDir"
mkdir -p "$APPDIR/usr/bin" "$ROOT/dist"
cp -a "$WORK/dist/AyoUP/." "$APPDIR/usr/bin/"
cp "$ROOT/assets/AUP.png" "$APPDIR/AyoUP.png"
ln -s "AyoUP.png" "$APPDIR/.DirIcon"
cat > "$APPDIR/AyoUP.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=AyoUP
Exec=AyoUP
Icon=AyoUP
Categories=Graphics;
Terminal=false
DESKTOP
cat > "$APPDIR/AppRun" <<'RUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/AyoUP" "$@"
RUN
chmod +x "$APPDIR/AppRun"
OUT="$ROOT/dist/AyoUP-$VERSION-x86_64.AppImage"
ARCH=x86_64 "$APPIMAGETOOL" --appimage-extract-and-run "$APPDIR" "$WORK/output.AppImage"
chmod +x "$WORK/output.AppImage"
mv -f "$WORK/output.AppImage" "$OUT"
echo "Built $OUT"
