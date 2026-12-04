"""Engine manager regression tests without external downloads or GPU."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from core import up_image_upscale_models as models
from core import up_engine_manager as manager


class EngineManagerTests(unittest.TestCase):
    def test_catalog_lists_all_four_engines(self):
        self.assertEqual(len(manager.UpEngineManager.catalog()), 4)

    def test_failed_probe_does_not_publish_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "bad.zip"
            with ZipFile(archive, "w") as package:
                package.writestr("waifu2x-ncnn-vulkan", b"\x7fELFtest")
                package.writestr("models/noise0_scale2.0x_model.param", "test")
                package.writestr("models/noise0_scale2.0x_model.bin", b"test")
            with patch.object(models, "MODELS_DIR", root / "installed"):
                with patch.object(manager, "verify_engine", side_effect=ValueError("incompatible")):
                    with self.assertRaisesRegex(ValueError, "incompatible"):
                        manager.UpEngineManager.install_archive(archive)
                self.assertFalse((models.MODELS_DIR / "bad").exists())
                self.assertEqual(list(models.MODELS_DIR.iterdir()), [])

    def test_verified_archive_is_published_without_switching_active_model(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "valid.zip"
            with ZipFile(archive, "w") as package:
                package.writestr("waifu2x-ncnn-vulkan", b"\x7fELFtest")
                package.writestr("models/noise0_scale2.0x_model.param", "test")
                package.writestr("models/noise0_scale2.0x_model.bin", b"test")
            with patch.object(models, "MODELS_DIR", root / "installed"), \
                 patch.object(manager, "verify_engine") as verify, \
                 patch.object(models, "set_active_model_name") as activate:
                self.assertEqual(manager.UpEngineManager.install_archive(archive), "valid")
                verify.assert_called_once()
                activate.assert_not_called()
                self.assertTrue((models.MODELS_DIR / "valid").is_dir())


if __name__ == "__main__":
    unittest.main()
