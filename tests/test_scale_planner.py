"""Model scale planning and pipeline regression tests; no GPU or engine needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.up_scale_planner import detect_profile, plan_scale, available_scales
from core import up_image_upscale_pipeline as pipeline


class ScalePlannerTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def weights(self, *stems):
        for stem in stems:
            for ext in (".bin", ".param"):
                (self.root / (stem + ext)).touch()

    def test_native_four_preferred(self):
        self.weights("realesr-animevideov3-x2", "realesr-animevideov3-x3",
                     "realesr-animevideov3-x4")
        profile = detect_profile(Path("realesrgan-ncnn-vulkan"), self.root)
        self.assertEqual(profile.native_scales, (2, 3, 4))
        self.assertEqual(plan_scale(profile.native_scales, 4).passes, (4,))
        self.assertEqual(plan_scale(profile.native_scales, 3).passes, (3,))
        self.assertEqual(plan_scale(profile.native_scales, 8).passes, (4, 2))

    def test_waifu2x_is_not_native_four(self):
        self.weights("noise0_scale2.0x_model")
        profile = detect_profile(Path("waifu2x-ncnn-vulkan"), self.root)
        self.assertEqual(profile.native_scales, (2,))
        self.assertEqual(available_scales(profile), (2, 3, 4, 8))
        self.assertEqual(plan_scale(profile.native_scales, 4).passes, (2, 2))
        self.assertEqual(plan_scale(profile.native_scales, 8).passes, (2, 2, 2))
        plan = plan_scale(profile.native_scales, 3)
        self.assertEqual(plan.passes, (2, 2))
        self.assertTrue(plan.needs_resize)
        self.assertEqual(plan.ai_scale, 4)

    def test_real_cugan_does_not_mix_noise_profiles(self):
        self.weights("up2x-conservative", "up2x-no-denoise",
                     "up3x-no-denoise", "up4x-no-denoise")
        profile = detect_profile(Path("realcugan-ncnn-vulkan"), self.root)
        self.assertEqual(profile.native_scales, (2, 3, 4))
        self.assertEqual(profile.args, ("-n", "0"))
        self.assertEqual(plan_scale(profile.native_scales, 4).passes, (4,))

    def test_x4_only_weights_and_missing_pair(self):
        self.weights("realesrgan-x4plus")
        (self.root / "realesr-animevideov3-x2.param").touch()
        profile = detect_profile(Path("realesrgan-ncnn-vulkan"), self.root)
        self.assertEqual(profile.native_scales, (4,))
        self.assertEqual(profile.args, ("-n", "realesrgan-x4plus"))
        self.assertEqual(plan_scale(profile.native_scales, 8).passes, (4, 4))
        self.assertTrue(plan_scale(profile.native_scales, 8).needs_resize)
        (self.root / "realesrgan-x4plus.bin").unlink()
        with self.assertRaises(RuntimeError):
            detect_profile(Path("realesrgan-ncnn-vulkan"), self.root)

    def test_pipeline_exact_dimensions_and_atomic_failure(self):
        from PySide6.QtGui import QImage
        self.weights("noise0_scale2.0x_model")
        engine = Path("waifu2x-ncnn-vulkan")
        source = self.root / "source.png"
        target = self.root / "output.png"
        image = QImage(12, 8, QImage.Format.Format_RGB32)
        image.fill(0xff478fa5)
        self.assertTrue(image.save(str(source)))
        calls = []

        def fake_pass(engine, directory, src, dst, scale, args):
            calls.append((scale, src.suffix, dst.suffix))
            image = QImage(str(src))
            self.assertTrue(image.scaled(image.width()*scale,
                                         image.height()*scale).save(str(dst)))

        with patch.object(pipeline, "get_active_model_config",
                          return_value=("test", engine, self.root)), \
             patch.object(pipeline, "run_single_pass", side_effect=fake_pass):
            pipeline.run_upscale_pipeline(source, target, 3)
        result = QImage(str(target))
        self.assertEqual((result.width(), result.height()), (36, 24))
        self.assertEqual([call[0] for call in calls], [2, 2])
        previous = target.read_bytes()
        with patch.object(pipeline, "get_active_model_config",
                          return_value=("test", engine, self.root)), \
             patch.object(pipeline, "run_single_pass", side_effect=RuntimeError("engine failed")):
            with self.assertRaises(RuntimeError):
                pipeline.run_upscale_pipeline(source, target, 4)
        self.assertEqual(target.read_bytes(), previous)
        self.assertFalse(list(self.root.glob(".ayoup-*")))

    def test_pipeline_native_four_one_invocation(self):
        from PySide6.QtGui import QImage
        self.weights("up4x-conservative")
        source = self.root / "source.png"
        target = self.root / "output.png"
        image = QImage(10, 6, QImage.Format.Format_RGB32)
        image.fill(0xff5d7ca6)
        self.assertTrue(image.save(str(source)))

        def fake_pass(engine, directory, src, dst, scale, args):
            image = QImage(str(src))
            self.assertTrue(image.scaled(image.width()*scale,
                                         image.height()*scale).save(str(dst)))

        with patch.object(pipeline, "get_active_model_config",
                          return_value=("test", Path("realcugan-ncnn-vulkan"), self.root)), \
             patch.object(pipeline, "run_single_pass", side_effect=fake_pass) as run:
            pipeline.run_upscale_pipeline(source, target, 4)
            self.assertEqual(run.call_count, 1)
            self.assertEqual(run.call_args.args[4], 4)
        result = QImage(str(target))
        self.assertEqual((result.width(), result.height()), (40, 24))


if __name__ == "__main__":
    unittest.main()
