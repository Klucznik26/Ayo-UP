"""Quality settings and pipeline tests; no actual GPU required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtGui import QImage, QColor
from PySide6.QtWidgets import QApplication

from core import up_image_upscale_pipeline as pipeline
from core import up_quality_logic as quality
from core.up_core import UpCore
from core.up_scale_planner import detect_profile, noise_profiles
from gui.up_quality_settings_ui import UpQualitySettingsUI


class QualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def weights(self, *stems):
        for stem in stems:
            for ext in (".param", ".bin"):
                (self.root / (stem+ext)).touch()

    def image(self, name, size, rgba):
        image = QImage(size, size, QImage.Format.Format_RGBA8888)
        image.fill(QColor(*rgba))
        path = self.root / name
        self.assertTrue(image.save(str(path)))
        return path

    def test_native_noise_modes_and_missing_weights(self):
        self.weights("scale2.0x_model", "noise1_scale2.0x_model", "noise3_scale2.0x_model")
        (self.root / "noise2_scale2.0x_model.param").touch()
        engine = Path("waifu2x-ncnn-vulkan")
        self.assertEqual(set(noise_profiles(engine, self.root)), {"off", "low", "high"})
        self.assertEqual(detect_profile(engine, self.root, "off").args, ("-n", "-1"))
        self.assertEqual(detect_profile(engine, self.root, "high").args, ("-n", "3"))
        with self.assertRaises(ValueError):
            detect_profile(engine, self.root, "medium")
        self.weights("up2x-no-denoise", "up3x-no-denoise", "up4x-denoise1x")
        cugan = Path("realcugan-ncnn-vulkan")
        self.assertEqual(detect_profile(cugan, self.root, "off").native_scales, (2, 3))
        self.assertEqual(detect_profile(cugan, self.root, "low").native_scales, (4,))
        self.assertEqual(noise_profiles(Path("realesrgan-ncnn-vulkan"), self.root), {})

    def test_persistence_is_per_model_for_noise(self):
        data = {"language": "pl", "theme": "dark"}
        with patch.object(quality, "load_settings", side_effect=lambda: dict(data)), \
             patch.object(quality, "save_settings", side_effect=data.update):
            quality.save_quality("first", quality.QualityOptions("high", 65, True))
            self.assertEqual(quality.load_quality("first"), quality.QualityOptions("high", 65, True))
            self.assertEqual(quality.load_quality("second"), quality.QualityOptions("auto", 65, True))
            self.assertEqual(data["theme"], "dark")

    def test_invalid_options(self):
        for args in (("bad", 100, False), ("auto", -1, False), ("auto", 101, False),
                     ("auto", True, False), ("auto", 100, 1)):
            with self.assertRaises(ValueError):
                quality.QualityOptions(*args)

    def test_detail_blend_endpoints_and_midpoint(self):
        original = self.image("original.png", 4, (40, 80, 120, 255))
        ai = self.image("ai.png", 8, (140, 180, 220, 255))
        output = self.root / "output.png"
        for detail, expected in ((0, 40), (50, 90), (100, 140)):
            quality.apply_quality(original, ai, output, quality.QualityOptions("auto", detail, False))
            image = QImage(str(output))
            self.assertEqual((image.width(), image.height()), (8, 8))
            self.assertLessEqual(abs(image.pixelColor(3, 3).red()-expected), 2)

    def test_color_protection_reduces_cast_and_preserves_detail_alpha(self):
        original = self.image("original.png", 4, (100, 100, 100, 255))
        ai = QImage(8, 8, QImage.Format.Format_RGBA8888)
        ai.fill(QColor(132, 100, 80, 200))
        ai.setPixelColor(2, 2, QColor(152, 120, 100, 200))
        ai_path = self.root / "ai.png"
        self.assertTrue(ai.save(str(ai_path)))
        result_path = self.root / "corrected.png"
        quality.apply_quality(original, ai_path, result_path, quality.QualityOptions("auto", 100, True))
        corrected = QImage(str(result_path))
        a, b = corrected.pixelColor(0, 0), corrected.pixelColor(2, 2)
        self.assertLess(abs(a.red()-a.blue()), 52)
        self.assertEqual(a.alpha(), 200)
        self.assertEqual(b.alpha(), 200)
        self.assertLessEqual(abs((b.red()-a.red())-20), 1)

    def test_pipeline_uses_selected_noise_and_postprocessing(self):
        self.weights("noise2_scale2.0x_model")
        original = self.image("original.png", 4, (40, 60, 80, 255))
        target = self.root / "result.png"
        calls = []

        def fake_pass(engine, directory, source, destination, scale, args):
            calls.append((scale, args))
            image = QImage(str(source))
            result = QImage(image.width()*scale, image.height()*scale, QImage.Format.Format_RGB32)
            result.fill(QColor(140, 160, 180))
            self.assertTrue(result.save(str(destination)))

        with patch.object(pipeline, "get_active_model_config",
                          return_value=("test", Path("waifu2x-ncnn-vulkan"), self.root)), \
             patch.object(pipeline, "run_single_pass", side_effect=fake_pass):
            pipeline.run_upscale_pipeline(original, target, 2,
                                          quality=quality.QualityOptions("medium", 50, False))
        self.assertEqual(calls, [(2, ("-n", "2"))])
        self.assertLessEqual(abs(QImage(str(target)).pixelColor(0, 0).red()-90), 2)
        self.assertFalse(list(self.root.glob(".ayoup-*")))

    def test_dialog_unavailable_modes_and_apply(self):
        applied = []
        dialog = UpQualitySettingsUI(options=quality.QualityOptions("high", 75, True),
                                     noise_levels=("auto", "off", "low"),
                                     translate=lambda key: key,
                                     theme_provider=lambda: {},
                                     apply_action=lambda value: applied.append(value))
        self.addCleanup(dialog.deleteLater)
        self.assertEqual(dialog.options(), quality.QualityOptions("auto", 75, True))
        for mode in ("medium", "high"):
            self.assertFalse(dialog.noise_combo.model().item(dialog.noise_combo.findData(mode)).isEnabled())
        dialog.noise_combo.setCurrentIndex(dialog.noise_combo.findData("low"))
        dialog.detail_slider.setValue(60)
        dialog.accept()
        self.assertEqual(applied, [quality.QualityOptions("low", 60, True)])

    def test_core_locks_paused_quality_options(self):
        core = UpCore()
        core._paused = True
        with patch("core.up_core.save_quality") as save:
            self.assertFalse(core.set_quality_options(quality.QualityOptions("auto", 50, True)))
            save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
