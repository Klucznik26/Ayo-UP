# AyoUP localization (1.9.0 development branch)

The 49 supported UI locales each have 143 string keys. The English catalog
defines the key set and placeholder contract. Every language includes the
49 language names, the source selector, stop/resume, sorting, Emerald theme,
comparison, engine manager and quality settings. About text describes the four target scales.
The version lives in config/version.py, not in translated text.

Run before release and whenever a UI key is added:

```bash
python3 -m unittest discover -s tests -p test_translations.py -v
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The catalog tests are independent of Qt and check language coverage, duplicate
keys, parity, format fields, empty strings, and literal/dynamic UI keys.
They are not a linguistic certification. Review low-resource language
translations with native speakers and manually inspect long labels at the
minimum window size.

Common file-dialog labels are taken from the application dictionaries.
Other built-in Qt strings still depend on the Qt translation catalogs
installed on the host. Missing Qt catalogs are reported by SettingsLogic.
External binary diagnostics, OS error details, paths and filenames are kept
in their original form for troubleshooting; manager progress and the
error/success headings are localized. The full range of Qt dialogs and
language/font rendering must still be verified on Fedora.
