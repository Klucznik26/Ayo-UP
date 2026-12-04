import os
from dataclasses import dataclass

from core.up_image_upscale_logic import ImageUpscaleLogic


@dataclass(slots=True)
class UpSessionState:
    input_files: list[str]
    current_index: int
    current_input_path: str | None
    current_output_path: str | None
    has_files: bool
    is_ready_to_run: bool


class UpSessionLogic:
    def __init__(self):
        self.input_files: list[str] = []
        self.output_files: dict[str, str] = {}
        self.current_index = -1
        self.sort_index = 0

    def load_paths(self, paths: list[str]) -> list[str]:
        valid_files = ImageUpscaleLogic.filter_valid_images(paths)
        if valid_files:
            self.input_files = sorted(valid_files, key=lambda path: (
                os.path.basename(path).casefold(), path.casefold(), path))
            self.output_files = {}
            self.current_index = 0
            self.sort_index = 0
        return valid_files

    def clear(self) -> None:
        self.input_files = []
        self.output_files = {}
        self.current_index = -1

    SORT_MODES = (
        ('name', False), ('size', False), ('size', True),
        ('name', True), ('modified', False), ('modified', True),
        ('resolution', False), ('resolution', True),
    )

    def cycle_sort(self) -> UpSessionState:
        if len(self.input_files) < 2:
            return self.state()
        active = self.get_current_input_path()
        self.sort_index = (self.sort_index + 1) % len(self.SORT_MODES)
        mode, descending = self.SORT_MODES[self.sort_index]

        def name_key(path):
            return (os.path.basename(path).casefold(), path.casefold(), path)

        def metadata(path):
            try:
                if mode == 'size':
                    return os.stat(path).st_size
                if mode == 'modified':
                    return os.stat(path).st_mtime_ns
                if mode == 'resolution':
                    from PySide6.QtGui import QImageReader
                    size = QImageReader(path).size()
                    return size.width() * size.height() if size.isValid() else None
            except OSError:
                return None

        paths = sorted(self.input_files, key=name_key)
        if mode == 'name':
            paths.sort(key=name_key, reverse=descending)
        else:
            values = [(path, metadata(path)) for path in paths]
            known = [(path, value) for path, value in values if value is not None]
            known.sort(key=lambda pair: pair[1], reverse=descending)
            paths = [path for path, _ in known] + [path for path, value in values if value is None]
        self.input_files = paths
        self.current_index = paths.index(active) if active in paths else 0
        return self.state()

    def state(self) -> UpSessionState:
        current_input_path = self.get_input_path(self.current_index)
        current_output_path = self.output_files.get(current_input_path) if current_input_path else None
        has_files = bool(self.input_files)
        return UpSessionState(
            input_files=list(self.input_files),
            current_index=self.current_index,
            current_input_path=current_input_path,
            current_output_path=current_output_path,
            has_files=has_files,
            is_ready_to_run=has_files and ImageUpscaleLogic.is_model_ready(),
        )

    def set_current_index(self, index: int) -> UpSessionState:
        if 0 <= index < len(self.input_files):
            self.current_index = index
        return self.state()

    def get_input_path(self, index: int) -> str | None:
        if 0 <= index < len(self.input_files):
            return self.input_files[index]
        return None

    def get_current_input_path(self) -> str | None:
        return self.get_input_path(self.current_index)

    def get_current_output_path(self) -> str | None:
        current_input_path = self.get_current_input_path()
        if current_input_path is None:
            return None
        return self.output_files.get(current_input_path)

    def register_output(self, input_path: str, output_path: str, error: str) -> None:
        if output_path and not error:
            self.output_files[input_path] = output_path

    def has_output_for_index(self, index: int) -> bool:
        input_path = self.get_input_path(index)
        if input_path is None:
            return False
        output_path = self.output_files.get(input_path)
        return bool(output_path and os.path.exists(output_path))

    def get_preview_paths(self, index: int) -> tuple[str | None, str | None]:
        input_path = self.get_input_path(index)
        if input_path is None:
            return None, None
        output_path = self.output_files.get(input_path)
        if output_path and os.path.exists(output_path):
            return input_path, output_path
        return input_path, None
