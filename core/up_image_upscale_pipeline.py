"""Execute an explicit model-aware scale plan; publish only complete outputs."""
import subprocess
import tempfile
from pathlib import Path

from core.up_image_upscale_models import get_active_model_config
from core.up_scale_planner import detect_profile, plan_scale, available_scales, noise_profiles
from core.up_quality_logic import QualityOptions, apply_quality, load_quality


def is_engine_available() -> bool:
    try:
        _name, engine_bin, model_dir = get_active_model_config()
        return engine_bin.exists() and bool(detect_profile(engine_bin, model_dir).native_scales)
    except (RuntimeError, OSError):
        return False


def get_noise_levels():
    try:
        _, engine, directory = get_active_model_config()
        return ('auto', *noise_profiles(engine, directory))
    except (RuntimeError, OSError):
        return ('auto',)


def _configured_profile(name, engine, directory):
    noise = load_quality(name).noise
    if noise not in noise_profiles(engine, directory):
        noise = 'auto'
    return detect_profile(engine, directory, noise)


def get_supported_scales():
    try:
        name, engine, directory = get_active_model_config()
        return available_scales(_configured_profile(name, engine, directory))
    except (RuntimeError, OSError):
        return ()


def get_scale_plan(scale):
    name, engine, directory = get_active_model_config()
    return plan_scale(_configured_profile(name, engine, directory).native_scales, scale)


def run_single_pass(engine_bin: Path, model_dir: Path, input_image: Path,
                    output_image: Path, scale=2, args=()) -> None:
    cmd = [
        str(engine_bin), '-i', str(input_image), '-o', str(output_image),
        '-s', str(scale), '-m', str(model_dir), *args,
    ]
    completed = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if completed.returncode:
        diagnostic = completed.stderr.decode('utf-8', errors='replace').strip()[-2000:]
        raise RuntimeError(f'{engine_bin.name} x{scale}: exit {completed.returncode}: {diagnostic}')
    if not output_image.is_file() or output_image.stat().st_size == 0:
        raise RuntimeError(f'{engine_bin.name} did not produce an image')


def _size(path):
    from PySide6.QtGui import QImageReader
    reader = QImageReader(str(path))
    size = reader.size()
    if not size.isValid() or size.isEmpty():
        raise RuntimeError(f'Cannot read image dimensions: {path}')
    return size


def _resize(source, destination, width, height):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage
    image = QImage(str(source))
    if image.isNull():
        raise RuntimeError(f'Cannot decode intermediate image: {source}')
    result = image.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)
    if result.isNull() or not result.save(str(destination)):
        raise RuntimeError(f'Cannot save resized image: {destination}')


def run_upscale_pipeline(input_image: str | Path, output_image: str | Path, scale: int, *, quality=None) -> None:
    _, engine_bin, model_dir = get_active_model_config()
    quality = quality if quality is not None else QualityOptions()
    profile = detect_profile(engine_bin, model_dir, quality.noise)
    plan = plan_scale(profile.native_scales, scale)
    input_path = Path(input_image).resolve()
    output_path = Path(output_image).resolve()
    if input_path == output_path:
        raise ValueError('Input and output image must differ')
    original = _size(input_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Same filesystem as the output: atomic replace, no partial result visible.
    # All non-final intermediates are lossless PNG.
    with tempfile.TemporaryDirectory(prefix='.ayoup-', dir=output_path.parent) as temp_dir:
        temp = Path(temp_dir)
        final = temp / ('result' + output_path.suffix)
        neural_final = temp / 'neural.png' if quality.needs_postprocessing else final
        source = input_path
        expected = 1
        for index, factor in enumerate(plan.passes):
            last = index == len(plan.passes) - 1
            dest = neural_final if last and not plan.needs_resize else temp / f'pass-{index}.png'
            run_single_pass(engine_bin, model_dir, source, dest, factor, profile.args)
            expected *= factor
            actual = _size(dest)
            if actual.width() != original.width()*expected or actual.height() != original.height()*expected:
                raise RuntimeError(f'Unexpected image dimensions after x{factor}: {actual.width()}x{actual.height()}')
            source = dest
        if plan.needs_resize:
            _resize(source, neural_final, original.width()*scale, original.height()*scale)
        if quality.needs_postprocessing:
            apply_quality(input_path, neural_final, final, quality)
        actual = _size(final)
        if actual.width() != original.width()*scale or actual.height() != original.height()*scale:
            raise RuntimeError('Output dimensions do not match requested scale')
        final.replace(output_path)
