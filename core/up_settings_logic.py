import json
from pathlib import Path

from config.settings import load_settings, save_settings


_LANG_CACHE = {}
_ISO_MAP = {'cz': 'cs', 'si': 'sl', 'ge': 'ka', 'ua': 'uk', 'ee': 'et', 'gr': 'el'}


class SettingsLogic:
    @staticmethod
    def load() -> dict:
        return load_settings()

    @staticmethod
    def save(settings: dict) -> None:
        save_settings(settings)

    @staticmethod
    def get_language() -> str:
        return SettingsLogic.load().get('language', 'pl')

    @staticmethod
    def set_language(code: str) -> None:
        settings = SettingsLogic.load()
        settings['language'] = code
        SettingsLogic.save(settings)

    @staticmethod
    def get_theme() -> str:
        return SettingsLogic.load().get('theme', 'system')

    @staticmethod
    def set_theme(code: str) -> None:
        settings = SettingsLogic.load()
        settings['theme'] = code
        SettingsLogic.save(settings)

    @staticmethod
    def get_output_dir() -> str:
        return SettingsLogic.load().get('output_dir', '')

    @staticmethod
    def set_output_dir(path: str) -> None:
        settings = SettingsLogic.load()
        settings['output_dir'] = path
        SettingsLogic.save(settings)

    @staticmethod
    def get_translations(lang_code: str) -> dict:
        # Mapowanie starszych/niestandardowych kodów na standardowe pliki ISO
        lang_code = _ISO_MAP.get(lang_code, lang_code)

        if lang_code in _LANG_CACHE:
            return _LANG_CACHE[lang_code]
        i18n_dir = Path(__file__).parent.parent / 'i18n'
        json_file = i18n_dir / f'up_{lang_code}.json'
        if not json_file.exists():
            json_file = i18n_dir / 'up_en.json'
        try:
            _LANG_CACHE[lang_code] = json.loads(json_file.read_text(encoding='utf-8'))
        except Exception:
            _LANG_CACHE[lang_code] = {}
        return _LANG_CACHE[lang_code]

    @staticmethod
    def setup_qt_translations(app):
        """Install Qt's own dialog translations for the selected AyoUP language."""
        from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator

        if app is None:
            return

        # Keep a Python reference: installTranslator does not take ownership.
        previous = getattr(app, '_ayoup_qt_translators', [])
        for translator in previous:
            app.removeTranslator(translator)
        app._ayoup_qt_translators = []

        code = SettingsLogic.get_language()
        code = _ISO_MAP.get(code, code)
        qt_code = {'cg': 'sr_Latn_ME', 'mo': 'ro_MD', 'no': 'nb_NO',
                   'sr': 'sr_Latn_RS'}.get(code, code)
        locale = QLocale(qt_code)
        if locale.language() in (QLocale.Language.C, QLocale.Language.English):
            # Qt's original strings are English; remove the previous catalog.
            return

        paths = [
            Path(__file__).resolve().parent.parent / 'i18n' / 'qt',
            Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)),
            Path('/usr/share/qt6/translations'),
            Path('/usr/lib64/qt6/translations'),
            Path('/usr/lib/qt6/translations'),
        ]
        for catalog in ('qtbase', 'qtdeclarative'):
            translator = QTranslator()
            for directory in dict.fromkeys(paths):
                if directory.is_dir() and translator.load(
                    locale, catalog, '_', str(directory)
                ):
                    if app.installTranslator(translator):
                        app._ayoup_qt_translators.append(translator)
                        break
            else:
                if catalog == 'qtbase':
                    print(f"[AyoUP] Missing Qt translations for {code}: {catalog}")


    @staticmethod
    def tr(key: str) -> str:
        strings = SettingsLogic.get_translations(SettingsLogic.get_language())
        if key in strings:
            return strings[key]
        # Emergency fallback only; direct JSON parity is enforced by tests.
        return SettingsLogic.get_translations('en').get(key, key)
