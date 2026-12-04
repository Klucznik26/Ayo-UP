#!/usr/bin/env python3
"""
Ayo Up — application launcher
"""

import sys
import os

# Upewnij się, że katalog projektu jest na PYTHONPATH
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFontDatabase

def main():
    app = QApplication(sys.argv)

    # Wybierz jedną dostępną rodzinę zamiast całego stosu fallbacków,
    # bo Qt potrafi wtedy generować hałaśliwe warningi z font db.
    font = app.font()
    families = set(QFontDatabase.families())
    preferred = ['DejaVu Sans', 'Noto Sans', 'Liberation Sans']
    selected = next((name for name in preferred if name in families), font.family())
    font.setFamily(selected)
    app.setFont(font)

    # Ładowanie warstwy logicznej zgodnie z konwencją {app}_{component}_logic
    from core.up_theme_selector_logic import ThemeSelectorLogic
    from core.up_settings_logic import SettingsLogic
    from gui.up_main_ui import MainUI
    
    ThemeSelectorLogic.apply(app)
    SettingsLogic.setup_qt_translations(app)

    from gui.up_silver_orbit_ui import install_silver_orbit
    install_silver_orbit(app)

    window = MainUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
