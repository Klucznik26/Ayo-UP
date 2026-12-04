"""Immutable quality options, persisted separately from the UI."""
from dataclasses import dataclass
from config.settings import load_settings, save_settings

NOISE_LEVELS = ("auto", "off", "low", "medium", "high")


@dataclass(frozen=True)
class QualityOptions:
    noise: str = "auto"
    detail: int = 100
    protect_colors: bool = False

    def __post_init__(self):
        if self.noise not in NOISE_LEVELS:
            raise ValueError("Invalid noise level")
        if type(self.detail) is not int or not 0 <= self.detail <= 100:
            raise ValueError("Detail must be an integer from 0 to 100")
        if type(self.protect_colors) is not bool:
            raise ValueError("Color protection must be boolean")

    @property
    def needs_postprocessing(self):
        return self.detail != 100 or self.protect_colors


def load_quality(model_name=""):
    data = load_settings()
    noise_by_model = data.get("quality_noise_by_model", {})
    if not isinstance(noise_by_model, dict):
        noise_by_model = {}
    noise = noise_by_model.get(model_name, "auto")
    detail = data.get("quality_detail", 100)
    colors = data.get("quality_protect_colors", False)
    return QualityOptions(
        noise if isinstance(noise, str) and noise in NOISE_LEVELS else "auto",
        detail if type(detail) is int and 0 <= detail <= 100 else 100,
        colors if type(colors) is bool else False,
    )


def save_quality(model_name, options):
    if not isinstance(options, QualityOptions):
        raise TypeError("Expected QualityOptions")
    data = load_settings()
    noise_by_model = data.get("quality_noise_by_model", {})
    if not isinstance(noise_by_model, dict):
        noise_by_model = {}
    if model_name:
        noise_by_model[model_name] = options.noise
    data.update(quality_noise_by_model=noise_by_model,
                quality_detail=options.detail,
                quality_protect_colors=options.protect_colors)
    save_settings(data)


def _mean_rgb(image):
    """Alpha-weighted mean on a bounded thumbnail; no full-image Python loop."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage
    sample = image.scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)
    sample = sample.convertToFormat(QImage.Format.Format_RGBA8888)
    data = sample.constBits()
    sums = [0, 0, 0]
    weight = 0
    for y in range(sample.height()):
        row = data[y*sample.bytesPerLine():y*sample.bytesPerLine()+sample.width()*4]
        for x in range(0, len(row), 4):
            alpha = row[x+3]
            weight += alpha
            for channel in range(3):
                sums[channel] += row[x+channel]*alpha
    return tuple(value/weight for value in sums) if weight else None


def _correct_cast(reference, image):
    """Remove a bounded global chromatic cast; do not blur AI detail."""
    from PySide6.QtGui import QImage
    original = _mean_rgb(reference)
    result = _mean_rgb(image)
    if original is None or result is None:
        return image
    difference = [a-b for a, b in zip(original, result)]
    # Retain approximate encoded luminance; correct chromatic drift only.
    luminance = sum(a*b for a, b in zip(difference, (.2126, .7152, .0722)))
    delta = [round(max(-24, min(24, value-luminance))) for value in difference]
    if not any(delta):
        return image
    corrected = image.convertToFormat(QImage.Format.Format_RGBA8888)
    corrected.detach() if hasattr(corrected, "detach") else None
    data = corrected.bits()
    tables = [bytes(max(0, min(255, v+d)) for v in range(256)) for d in delta]
    # Process one row at a time; the C-level bytes.translate handles the LUT.
    for y in range(corrected.height()):
        start = y*corrected.bytesPerLine()
        stop = start + corrected.width()*4
        row = bytearray(data[start:stop])
        for channel in range(3):
            row[channel::4] = row[channel::4].translate(tables[channel])
        data[start:stop] = row
    return corrected


def apply_quality(original_path, ai_path, destination, options):
    """Blend classic interpolation and AI, optionally correct global color cast.

    0% = classic interpolation of the original; 100% = neural result.
    Color protection corrects average chromatic drift, not a local ICC guarantee.
    Intermediate files are lossless; only the final image is encoded to its
    requested format. No extra image-processing dependencies are required.
    """
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColorSpace, QImage, QPainter

    original = QImage(str(original_path))
    result = QImage(str(ai_path))
    if original.isNull() or result.isNull():
        raise RuntimeError("Cannot decode image for quality processing")
    srgb = QColorSpace(QColorSpace.NamedColorSpace.SRgb)
    source_space = original.colorSpace()
    if not source_space.isValid():
        source_space = srgb
        original.setColorSpace(source_space)
    if not result.colorSpace().isValid():
        result.setColorSpace(source_space)
    if original.colorSpace() != srgb:
        original.convertToColorSpace(srgb)
    if result.colorSpace() != srgb:
        result.convertToColorSpace(srgb)
    if options.detail != 100:
        base = original.scaled(result.size(), Qt.AspectRatioMode.IgnoreAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
        if base.isNull():
            raise RuntimeError("Cannot allocate reference image")
        if options.detail == 0:
            result = base
        else:
            base = base.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
            result = result.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
            painter = QPainter(base)
            if not painter.isActive():
                raise RuntimeError("Cannot blend reconstructed image")
            try:
                painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
                painter.setOpacity(options.detail/100)
                painter.drawImage(0, 0, result)
            finally:
                painter.end()
            result = base
    if options.protect_colors:
        result = _correct_cast(original, result)
    if result.isNull() or not result.save(str(destination)):
        raise RuntimeError("Cannot save quality-adjusted image")
