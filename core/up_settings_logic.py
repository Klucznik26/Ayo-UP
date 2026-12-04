import json
from pathlib import Path

from config.settings import load_settings, save_settings


_LANG_CACHE = {}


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
        iso_map = {'cz': 'cs', 'si': 'sl', 'ge': 'ka', 'ua': 'uk', 'ee': 'et', 'gr': 'el'}
        lang_code = iso_map.get(lang_code, lang_code)

        if lang_code in _LANG_CACHE:
            return _LANG_CACHE[lang_code]
        i18n_dir = Path(__file__).parent.parent / 'i18n'
        json_file = i18n_dir / f'up_{lang_code}.json'
        if not json_file.exists():
            json_file = i18n_dir / 'up_pl.json'
        try:
            _LANG_CACHE[lang_code] = json.loads(json_file.read_text(encoding='utf-8'))
        except Exception:
            _LANG_CACHE[lang_code] = {}
        return _LANG_CACHE[lang_code]

    @staticmethod
    def setup_qt_translations(app):
        return

    @staticmethod
    def tr(key: str) -> str:
        strings = SettingsLogic.get_translations(SettingsLogic.get_language())
        return strings.get(key, key)
