"""Stable local AyoUP module entry point (API v1).

Importing this module alone does not start Qt, install a theme, or create
a window. A host should use one application process per Ayo application.
"""
API_VERSION = 1

_EXPORTS = {
    "UpEngineManager": ("core.up_engine_manager", "UpEngineManager"),
    "UpEngineManagerUI": ("gui.up_engine_manager_ui", "UpEngineManagerUI"),
    "UpQualitySettingsUI": ("gui.up_quality_settings_ui", "UpQualitySettingsUI"),
    "QualityOptions": ("core.up_quality_logic", "QualityOptions"),
    "UpCore": ("core.up_core", "UpCore"),
    "UpController": ("gui.up_controller", "UpController"),
    "UpControl": ("gui.up_image_upscale_ui", "ImageUpscaleUI"),
    "ImageDrop": ("gui.up_file_drop_ui", "FileDropUI"),
    "ImageFan": ("gui.up_panels_ui", "ImageFanPanel"),
    "FileList": ("gui.up_panels_ui", "FileListPanel"),
    "Signature": ("gui.up_signature_ui", "SignatureUI"),
    "UpWorkspace": ("gui.up_workspace_ui", "UpWorkspaceUI"),
    "select_files": ("gui.up_file_dialog_ui", "select_files"),
    "select_directory": ("gui.up_file_dialog_ui", "select_directory"),
    "create_file_dialog": ("gui.up_file_dialog_ui", "create_file_dialog"),
}
__all__ = ["API_VERSION", *_EXPORTS]


def __getattr__(name):
    from importlib import import_module

    if name not in _EXPORTS:
        raise AttributeError(name)
    module, symbol = _EXPORTS[name]
    return getattr(import_module(module), symbol)
