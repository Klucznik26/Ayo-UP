"""Translation catalog regression checks; requires only the Python stdlib."""
import ast
import json
from pathlib import Path
from string import Formatter
import unittest

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate translation key: {key}")
        result[key] = value
    return result


def read_catalog(path):
    return json.loads(path.read_text(encoding="utf-8"),
                      object_pairs_hook=strict_object)


def fields(value):
    return sorted((field, spec, conversion or "")
                  for _, field, spec, conversion in Formatter().parse(value)
                  if field is not None)


def language_codes():
    tree = ast.parse((ROOT / "gui/up_settings_language_ui.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "LANGUAGES" for t in node.targets):
            return {code for code, _, _ in ast.literal_eval(node.value)}
    raise AssertionError("LANGUAGES not found")


class TranslationTests(unittest.TestCase):
    def setUp(self):
        self.reference = read_catalog(I18N / "up_en.json")
        self.paths = sorted(I18N.glob("up_*.json"))

    def test_every_selectable_language_has_catalog(self):
        codes = language_codes()
        self.assertEqual({p.stem[3:] for p in self.paths}, codes)
        self.assertEqual({key[5:] for key in self.reference if key.startswith("lang_")}, codes)

    def test_all_catalogs_match_reference_and_format_fields(self):
        for path in self.paths:
            with self.subTest(language=path.stem):
                data = read_catalog(path)
                self.assertEqual(set(data), set(self.reference))
                for key, value in data.items():
                    with self.subTest(key=key):
                        self.assertIsInstance(value, str)
                        self.assertTrue(value.strip())
                        self.assertEqual(fields(value), fields(self.reference[key]))

    def test_literal_translation_keys_exist(self):
        # Dynamic lang_ / sort_ / theme_ keys have separate coverage below.
        names = {"tr", "_tr", "_text", "_batch_text"}
        for directory in ("gui", "core"):
            for path in (ROOT / directory).rglob("*.py"):
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for call in ast.walk(tree):
                    if not isinstance(call, ast.Call) or not call.args:
                        continue
                    name = (call.func.id if isinstance(call.func, ast.Name)
                            else call.func.attr if isinstance(call.func, ast.Attribute)
                            else "")
                    key = call.args[0]
                    if name in names and isinstance(key, ast.Constant) and isinstance(key.value, str):
                        with self.subTest(file=path.name, line=call.lineno, key=key.value):
                            self.assertIn(key.value, self.reference)

    def test_dynamic_ui_keys(self):
        required = {
            "theme_" + key for key in ("system", "light", "dark", "creative",
                                       "relax", "arctic", "emerald")
        } | {
            "sort_" + key for key in ("name", "size", "modified", "resolution")
        } | {"quality_" + key for key in ("auto", "off", "low", "medium", "high")} | {"run", "stop", "stopping", "resume", "compare_before", "compare_after"}
        self.assertTrue(required <= set(self.reference), required - set(self.reference))

    def test_no_stale_version_in_about(self):
        for path in self.paths:
            with self.subTest(language=path.stem):
                data = read_catalog(path)
                self.assertEqual(data["info_name_up"], "AyoUP")
                self.assertNotIn("1.7.1", data["info_desc_up"])


if __name__ == "__main__":
    unittest.main()
