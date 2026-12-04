"""Module integration smoke tests; no installed upscaler or GPU required."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from core.up_core import UpCore
from core.up_quality_logic import QualityOptions
from core.up_image_upscale_logic import ImageUpscaleLogic
from gui.up_workspace_ui import UpWorkspaceUI


class ModularWorkspaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.paths = []
        for name, width in (("b.png", 24), ("a.png", 8)):
            path = self.root / name
            image = QImage(width, 12, QImage.Format.Format_RGB32)
            image.fill(0xff267faa)
            self.assertTrue(image.save(str(path)))
            self.paths.append(str(path))

    def test_core_queue_and_selection(self):
        core = UpCore()
        events = []
        core.queue_changed.connect(lambda state, shuffle: events.append((state, shuffle)))
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True):
            self.assertTrue(core.load(self.paths))
            self.assertEqual(core.state().input_files, sorted(self.paths))
            core.select(1)
            active = core.state().current_input_path
            self.assertTrue(core.cycle_sort())
            self.assertEqual(core.state().current_input_path, active)
            self.assertEqual([shuffle for _, shuffle in events], [False, True])
            self.assertTrue(core.can_close())

    def test_batch_without_widgets(self):
        core = UpCore()
        events = []
        errors = []
        loop = QEventLoop()

        def mock_process(path, output_dir, scale, *, quality=None):
            if Path(path).name == "b.png":
                raise ValueError("synthetic error")
            output = str(Path(output_dir) / ("result-" + Path(path).name))
            Path(output).write_bytes(Path(path).read_bytes())
            return output

        def done(messages):
            errors.extend(messages)
            events.append("finished")
            loop.quit()

        core.busy_changed.connect(lambda busy: events.append(busy))
        core.batch_finished.connect(done)
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True), \
             patch.object(ImageUpscaleLogic, "process_single_image", side_effect=mock_process):
            self.assertTrue(core.load(self.paths))
            self.assertTrue(core.start(2, str(self.root)))
            self.assertFalse(core.can_close())
            self.assertFalse(core.start(2, str(self.root)))
            self.assertFalse(core.load(self.paths))
            timer = QTimer()
            timer.setSingleShot(True)
            timer.timeout.connect(loop.quit)
            timer.start(5000)
            loop.exec()
            timer.stop()
            # Never destroy a running QThread even when the smoke test fails.
            if core.busy:
                core._thread.wait()
                self.app.processEvents()
                self.fail("Batch completion signal timed out")
        self.assertEqual(events, [True, False, "finished"])
        self.assertEqual(core.progress, (2, 2))
        self.assertTrue(core.can_close())
        self.assertEqual(len(errors), 1)
        self.assertEqual(len(core.results()), 2)
        self.assertTrue(core.results()[self.paths[0]][1])
        self.assertTrue(core.results()[self.paths[1]][0])

    def test_repeated_batch_thread_lifecycle(self):
        core = UpCore()
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        finished = []

        def done(errors):
            finished.append(list(errors))
            loop.quit()

        core.batch_finished.connect(done)
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True), \
             patch.object(ImageUpscaleLogic, "process_single_image", return_value="result.png"):
            self.assertTrue(core.load(self.paths))
            for iteration in range(10):
                self.assertTrue(core.start(2, str(self.root)))
                timer.start(5000)
                loop.exec()
                timer.stop()
                if core.busy:
                    core._thread.wait()
                    self.app.processEvents()
                    self.fail("Batch thread did not finish")
                self.assertTrue(core.can_close())
                self.assertEqual(len(finished), iteration+1)
                self.assertEqual(finished[-1], [])
                self.app.processEvents()

    def test_stop_resume_at_image_boundary(self):
        from threading import Event

        core = UpCore()
        release = Event()
        processed = []
        completed = []
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        requested = []
        qualities = []
        initial_quality = QualityOptions('auto', 65, True)

        def mock_process(path, output_dir, scale, *, quality=None):
            processed.append((path, output_dir, scale))
            qualities.append(quality)
            if len(processed) == 1 and not release.wait(5):
                raise RuntimeError("Test did not release first image")
            output = str(Path(output_dir) / ("result-" + Path(path).name))
            Path(output).write_bytes(Path(path).read_bytes())
            return output

        def stop_after_start(index, total, path):
            if index == 1 and not requested:
                requested.append(core.request_stop())
                requested.append(core.stopping)
                requested.append(core.request_stop())
                release.set()

        def done(errors):
            completed.append(list(errors))
            loop.quit()

        core.item_started.connect(stop_after_start)
        core.batch_finished.connect(done)

        def await_batch():
            timer.start(8000)
            loop.exec()
            timer.stop()
            if core.busy:
                release.set()
                core._thread.request_stop()
                core._thread.wait()
                self.app.processEvents()
                self.fail("Batch completion timed out")

        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True), \
             patch.object(UpCore, "get_active_model_name", return_value="test"), \
             patch.object(core, "get_quality_options", return_value=initial_quality) as get_quality, \
             patch.object(ImageUpscaleLogic, "process_single_image", side_effect=mock_process):
            self.assertTrue(core.load(self.paths))
            self.assertTrue(core.start(2, str(self.root)))
            await_batch()
            self.assertEqual(requested, [True, True, False])
            self.assertTrue(core.paused)
            self.assertFalse(core.busy)
            self.assertFalse(core.stopping)
            self.assertEqual(core.progress, (1, 2))
            self.assertEqual(len(core.results()), 1)
            self.assertEqual(len(processed), 1)
            first = processed[0][0]
            self.assertTrue(Path(core.results()[first][0]).exists())
            self.assertFalse(core.start(4, str(self.root)))
            # Display sorting must not reorder or restart the saved job.
            self.assertTrue(core.cycle_sort())
            self.assertFalse(core.set_quality_options(QualityOptions('auto', 10, False)))
            get_quality.return_value = QualityOptions('auto', 10, False)
            self.assertTrue(core.resume())
            await_batch()
            self.assertFalse(core.paused)
            self.assertEqual(core.progress, (2, 2))
            self.assertEqual([p for p, _, _ in processed], sorted(self.paths))
            self.assertTrue(all(scale == 2 for _, _, scale in processed))
            self.assertEqual(qualities, [initial_quality, initial_quality])
            self.assertEqual(len(core.results()), 2)
            self.assertEqual(completed, [[], []])
            self.assertFalse(core.resume())

    def test_stop_before_thread_start_and_replace_queue(self):
        core = UpCore()
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        core.batch_finished.connect(lambda errors: loop.quit())

        def stop_immediately(busy):
            if busy:
                core.request_stop()

        core.busy_changed.connect(stop_immediately)
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True), \
             patch.object(UpCore, "get_active_model_name", return_value="test"), \
             patch.object(ImageUpscaleLogic, "process_single_image") as process:
            self.assertTrue(core.load(self.paths))
            self.assertTrue(core.start(2, str(self.root)))
            timer.start(5000)
            loop.exec()
            timer.stop()
            if core.busy:
                core._thread.request_stop()
                core._thread.wait()
                self.app.processEvents()
                self.fail("Batch completion timed out")
            process.assert_not_called()
            self.assertTrue(core.paused)
            self.assertEqual(core.progress, (0, 2))
            self.assertTrue(core.load([self.paths[0]]))
            self.assertFalse(core.paused)
            self.assertFalse(core.resume())
            self.assertEqual(core.progress, (0, 0))

    def test_public_api_and_independent_panel_assembly(self):
        import ayoup_api as api

        self.assertEqual(api.API_VERSION, 1)
        self.assertIs(api.UpCore, UpCore)
        core = api.UpCore()
        host = api.UpWorkspace(core=core, with_settings=False,
                               theme_provider=lambda: {}, orbit_painter=False,
                               signature_factory=None)
        self.addCleanup(host.deleteLater)
        host.show()
        self.app.processEvents()
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True):
            self.assertTrue(core.load(self.paths))
            core.select(1)
            active = core.state().current_input_path
            # A second host is assembled after loading; it must restore the
            # session snapshot, not reset the queue or selection.
            restored = api.UpWorkspace(core=core, with_settings=False,
                                       theme_provider=lambda: {}, orbit_painter=False,
                                       signature_factory=None)
            self.addCleanup(restored.deleteLater)
            restored.show()
            self.app.processEvents()
            self.assertEqual(restored.preview_ui.file_list.count(), 2)
            self.assertEqual(restored.preview_ui.file_list.currentRow(), 1)
            self.assertEqual(restored.file_drop_ui._preview_path, active)
            self.assertIsNone(restored.settings_ui)
            self.assertIsNone(restored.preview_ui.signature)
            restored.close()
            host.close()

    def test_scale_slider_discrete_targets(self):
        from PySide6.QtWidgets import QWidget, QVBoxLayout
        from gui.up_image_upscale_scale_ui import ImageUpscaleScaleUI

        host = QWidget()
        self.addCleanup(host.deleteLater)
        scale = ImageUpscaleScaleUI(QVBoxLayout(host))
        for index, expected in enumerate((2, 3, 4, 8)):
            scale.slider.setValue(index)
            self.assertEqual(scale.get(), expected)
        scale.set_scales((2, 4))
        self.assertIn(scale.get(), (2, 4))
        scale.slider.setValue(1)
        self.assertEqual(scale.get(), 4)

    def test_workspace_resize_grows_image_not_file_column(self):
        core = UpCore()
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True), \
             patch.object(UpCore, "get_model_names", return_value=["test"]), \
             patch.object(UpCore, "get_active_model_name", return_value="test"):
            view = UpWorkspaceUI(core=core, with_settings=False,
                                   theme_provider=lambda: {}, orbit_painter=False,
                                   signature_factory=None)
            self.addCleanup(view.deleteLater)
            view.resize(1050, 700)
            view.show()
            self.app.processEvents()
            drop = view.file_drop_ui
            self.assertTrue(core.load(self.paths))
            # The wide 24x12 test image should exploit extra horizontal space.
            drop.show_preview(self.paths[0])
            narrow_width = drop.width()
            queue_width = view.preview_ui.width()
            old_image_width = drop.preview_label.pixmap().width()
            view.resize(1500, 700)
            self.app.processEvents()
            self.assertEqual(view.preview_ui.width(), queue_width)
            self.assertGreater(drop.width(), narrow_width)
            pixmap = drop.preview_label.pixmap()
            self.assertGreater(pixmap.width(), old_image_width)
            self.assertLessEqual(abs(pixmap.width() - 2*pixmap.height()), 1)
            drop.show_comparison(self.paths[0], self.paths[0])
            drop.compare_widget._divider_ratio = 0.3
            view.resize(1100, 700)
            self.app.processEvents()
            self.assertIs(drop.stack_layout.currentWidget(), drop.compare_widget)
            self.assertTrue(drop.compare_widget.has_images())
            self.assertAlmostEqual(drop.compare_widget._divider_ratio, 0.3)
            self.assertEqual(view.preview_ui.width(), queue_width)
            view.close()

    def test_host_workspace_and_panel_signals(self):
        core = UpCore()
        with patch.object(ImageUpscaleLogic, "is_model_ready", return_value=True), \
             patch.object(UpCore, "get_model_names", return_value=["test"]), \
             patch.object(UpCore, "get_active_model_name", return_value="test"):
            view = UpWorkspaceUI(core=core, with_settings=False,
                                   theme_provider=lambda: {}, orbit_painter=False,
                                   signature_factory=None)
            self.addCleanup(view.deleteLater)
            view.resize(1050, 700)
            view.show()
            self.app.processEvents()
            self.assertIsNone(view.settings_ui)
            self.assertIsNone(view.preview_ui.signature)
            self.assertFalse(view.preview_ui.file_list.orbit_painter)
            self.assertTrue(core.load(self.paths))
            self.assertEqual(view.preview_ui.file_list.count(), 2)
            self.assertEqual(view.preview_ui.fan_ui.paths, core.state().input_files)
            view.preview_ui.file_list.setCurrentRow(1)
            self.assertEqual(core.state().current_index, 1)
            active = core.state().current_input_path
            view.preview_ui.fan_panel.sort_requested.emit()
            self.assertEqual(core.state().current_input_path, active)
            self.assertEqual(view.preview_ui.file_list.currentRow(), core.state().current_index)
            self.assertEqual(view.file_drop_ui._preview_path, active)
            view.refresh_style()
            view.close()


if __name__ == "__main__":
    unittest.main()
