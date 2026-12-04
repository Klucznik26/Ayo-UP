"""Tests for package installation without network or executing downloads."""
from pathlib import Path
from tempfile import TemporaryDirectory
import stat
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

from core import up_image_upscale_models as models
from core import up_install_engines as installer
from core.up_scale_planner import detect_profile


class EngineInstallerTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_select_linux_asset(self):
        assets = [{"name": name} for name in (
            "engine-windows.zip", "engine-macos.zip",
            "engine-ubuntu.zip", "engine-linux-aarch64.zip")]
        self.assertEqual(installer.choose_linux_zip(assets)["name"], "engine-ubuntu.zip")
        with self.assertRaises(RuntimeError):
            installer.choose_linux_zip(assets[:2])

    def test_zip_permissions_and_no_overwrite(self):
        root = self.root / "installed"
        root.mkdir()
        package = self.root / "test.zip"
        with ZipFile(package, "w") as archive:
            archive.writestr("waifu2x-ncnn-vulkan", b"\x7fELFtest")
            archive.writestr("models/noise0_scale2.0x_model.param", "test")
            archive.writestr("models/noise0_scale2.0x_model.bin", b"test")
        with patch.object(models, "MODELS_DIR", root):
            staged = root / ".stage"
            staged.mkdir()
            models.extract_model_zip(package, staged)
            self.assertTrue(models.is_runnable_model(staged))
            self.assertTrue((staged / "waifu2x-ncnn-vulkan").stat().st_mode & 0o111)
            models.publish_model_directory(staged, "test")
            another = root / ".another"
            another.mkdir()
            models.extract_model_zip(package, another)
            with self.assertRaises(FileExistsError):
                models.publish_model_directory(another, "test")
            self.assertTrue((root / "test" / "waifu2x-ncnn-vulkan").exists())

    def test_reject_unsafe_zip(self):
        for name, mode in (("../outside", stat.S_IFREG),
                           ("link", stat.S_IFLNK)):
            package = self.root / "bad.zip"
            with ZipFile(package, "w") as archive:
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = (mode | 0o777) << 16
                archive.writestr(entry, b"unsafe")
            staged = self.root / "stage"
            staged.mkdir(exist_ok=True)
            with self.assertRaises(ValueError):
                models.extract_model_zip(package, staged)
        self.assertFalse((self.root / "outside").exists())

    def test_universal_requires_known_pair(self):
        for ext in (".param", ".bin"):
            (self.root / ("4xLSDIR" + ext)).touch()
        profile = detect_profile(Path("upscayl-bin"), self.root)
        self.assertEqual(profile.native_scales, (4,))
        self.assertEqual(profile.args, ("-n", "4xLSDIR"))
        (self.root / "4xLSDIR.bin").unlink()
        with self.assertRaises(RuntimeError):
            detect_profile(Path("upscayl-bin"), self.root)

    def test_photo_and_anime_are_distinct(self):
        for stem in ("realesrgan-x4plus", "realesr-animevideov3-x2"):
            for ext in (".param", ".bin"):
                (self.root / (stem + ext)).touch()
        installer.select_esrgan_family(self.root, photo=True)
        profile = detect_profile(Path("realesrgan-ncnn-vulkan"), self.root)
        self.assertEqual(profile.args, ("-n", "realesrgan-x4plus"))
        self.assertEqual(profile.native_scales, (4,))


if __name__ == "__main__":
    unittest.main()
