from pathlib import Path
from pathlib import PurePosixPath
import shutil
import zipfile

from config.settings import load_settings, save_settings
from core.up_scale_planner import detect_profile


MODELS_DIR = Path.home() / '.local' / 'share' / 'ayo-up' / 'models'
KNOWN_ENGINE_NAMES = {
    'waifu2x-ncnn-vulkan',
    'realesrgan-ncnn-vulkan',
    'realcugan-ncnn-vulkan',
}
_MODEL_DIRS_CACHE = None
_MODEL_DIRS_STAMP = None


def ensure_model_dirs() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)


def _get_models_stamp() -> tuple[tuple[str, int], ...]:
    ensure_model_dirs()
    return tuple(
        (path.name, int(path.stat().st_mtime_ns))
        for path in sorted(MODELS_DIR.iterdir())
        if path.is_dir()
    )


def find_engine_binary(model_dir: Path) -> Path | None:
    for path in sorted(model_dir.rglob('*')):
        if path.is_file() and path.name in KNOWN_ENGINE_NAMES and path.stat().st_mode & 0o111:
            return path
    return None


def find_model_directories(model_dir: Path) -> list[Path]:
    return sorted(
        path for path in model_dir.rglob('*')
        if path.is_dir() and path.name.startswith('models')
    )


def is_runnable_model(model_dir: Path) -> bool:
    engine = find_engine_binary(model_dir)
    if engine is None:
        return False
    try:
        _compatible_directory(engine, find_model_directories(model_dir))
        return True
    except RuntimeError:
        return False


def _compatible_directory(engine, model_dirs):
    for directory in model_dirs:
        try:
            detect_profile(engine, directory)
        except RuntimeError:
            continue
        return directory
    raise RuntimeError(f'No compatible weights for {engine.name}')


def get_model_directories() -> list[Path]:
    global _MODEL_DIRS_CACHE, _MODEL_DIRS_STAMP
    stamp = _get_models_stamp()
    if _MODEL_DIRS_CACHE is not None and stamp == _MODEL_DIRS_STAMP:
        return list(_MODEL_DIRS_CACHE)
    model_dirs = [path for path in sorted(MODELS_DIR.iterdir()) if path.is_dir() and is_runnable_model(path)]
    _MODEL_DIRS_CACHE = model_dirs
    _MODEL_DIRS_STAMP = stamp
    return list(model_dirs)


def get_model_names() -> list[str]:
    return [path.name for path in get_model_directories()]


def get_active_model_name() -> str:
    names = get_model_names()
    if not names:
        return ''
    settings = load_settings()
    active = settings.get('active_model', '')
    if active in names:
        return active
    active = names[0]
    settings['active_model'] = active
    save_settings(settings)
    return active


def set_active_model_name(name: str) -> None:
    if name not in get_model_names():
        return
    settings = load_settings()
    settings['active_model'] = name
    save_settings(settings)


def get_active_model_config() -> tuple[str, Path, Path]:
    active_name = get_active_model_name()
    if not active_name:
        raise RuntimeError('No runnable models installed')
    model_dir = MODELS_DIR / active_name
    engine_bin = find_engine_binary(model_dir)
    model_dirs = find_model_directories(model_dir)
    if engine_bin is None or not model_dirs:
        raise RuntimeError(f'Active model {active_name} is not runnable')
    return active_name, engine_bin, _compatible_directory(engine_bin, model_dirs)


def _validate_archive_members(archive: zipfile.ZipFile) -> None:
    for member in archive.infolist():
        parts = PurePosixPath(member.filename.replace('\\', '/')).parts
        if not parts:
            continue
        if parts[0] == '/' or '..' in parts:
            raise ValueError('The ZIP contains unsafe file paths.')


def install_model_archive(zip_path: Path) -> str:
    global _MODEL_DIRS_CACHE, _MODEL_DIRS_STAMP
    ensure_model_dirs()
    model_name = zip_path.stem
    target_dir = MODELS_DIR / model_name
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(zip_path, 'r') as archive:
            _validate_archive_members(archive)
            for member in archive.infolist():
                archive.extract(member, target_dir)
    except Exception:
        shutil.rmtree(target_dir, ignore_errors=True)
        raise
    if not is_runnable_model(target_dir):
        shutil.rmtree(target_dir, ignore_errors=True)
        raise ValueError(
            'The ZIP does not contain a runnable NCNN/Vulkan upscaler with an executable binary and model directory.'
        )
    _MODEL_DIRS_CACHE = None
    _MODEL_DIRS_STAMP = None
    set_active_model_name(model_name)
    return model_name
