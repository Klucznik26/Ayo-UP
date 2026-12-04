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

        def mock_process(path, output_dir, scale):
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
