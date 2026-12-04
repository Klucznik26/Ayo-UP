from pathlib import Path
from pathlib import PurePosixPath
import shutil
import stat
import tempfile
import zipfile

from config.settings import load_settings, save_settings
from core.up_scale_planner import detect_profile


MODELS_DIR = Path.home() / '.local' / 'share' / 'ayo-up' / 'models'
KNOWN_ENGINE_NAMES = {
    'waifu2x-ncnn-vulkan',
    'realesrgan-ncnn-vulkan',
    'realcugan-ncnn-vulkan',
    'upscayl-bin',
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
    model_dirs = [path for path in sorted(MODELS_DIR.iterdir()) if path.is_dir() and not path.name.startswith('.') and is_runnable_model(path)]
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


def extract_model_zip(zip_path: Path, destination: Path) -> None:
    """Extract only normal files/directories and restore executable mode."""
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.infolist():
            name = member.filename.replace('\\', '/')
            parts = PurePosixPath(name).parts
            mode = (member.external_attr >> 16) & 0xffff
            kind = stat.S_IFMT(mode)
            if (not parts or name.startswith('/') or '..' in parts
                    or ':' in parts[0] or kind not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError(f'Unsafe archive member: {member.filename}')
            target = destination.joinpath(*parts)
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as source, target.open('wb') as output:
                shutil.copyfileobj(source, output)
            if target.name in KNOWN_ENGINE_NAMES:
                # ZIP extract() loses Unix mode. Only known engine names
                # receive executable permission, and only for Linux ELF files.
                with target.open('rb') as binary:
                    if binary.read(4) == b'\x7fELF':
                        target.chmod(0o755)
            elif mode & 0o111:
                target.chmod(0o755)


def publish_model_directory(staged: Path, model_name: str, *, activate=False) -> str:
    global _MODEL_DIRS_CACHE, _MODEL_DIRS_STAMP
    if not model_name or model_name in ('.', '..') or Path(model_name).name != model_name:
        raise ValueError('Invalid model package name')
    ensure_model_dirs()
    target = MODELS_DIR / model_name
    if target.exists() or target.is_symlink():
        raise FileExistsError(f'Model package already exists: {target}')
    if not is_runnable_model(staged):
        raise ValueError('No recognized Linux engine and compatible model weights')
    # Installer stages beneath MODELS_DIR, so publication is an atomic rename.
    staged.rename(target)
    _MODEL_DIRS_CACHE = None
    _MODEL_DIRS_STAMP = None
    if activate:
        set_active_model_name(model_name)
    return model_name


def install_model_archive(zip_path: Path, *, verify=None, activate=True) -> str:
    ensure_model_dirs()
    with tempfile.TemporaryDirectory(prefix='.install-', dir=MODELS_DIR) as temporary:
        staged = Path(temporary) / 'package'
        staged.mkdir()
        extract_model_zip(zip_path, staged)
        if verify is not None:
            verify(staged)
        return publish_model_directory(staged, zip_path.stem, activate=activate)
