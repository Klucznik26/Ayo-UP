"""Independent engine-management service, no widgets or application shell."""
from pathlib import Path
import platform
import struct
import subprocess
import sys
import tempfile

from core import up_image_upscale_models as models
from core import up_install_engines as installer
from core.up_scale_planner import detect_profile


CATALOG = (
    ("waifu2x", "Waifu2x", "20250915"),
    ("realcugan", "Real-CUGAN", "20220728"),
    ("realesrgan", "Real-ESRGAN Photo / Anime", "20220424"),
    ("universal", "Universal-NCNN / LSDIR", "20240910"),
)


def verify_engine(package, progress=lambda message: None, *, translate=None):
    """Check ELF architecture and perform a small real inference per native scale.

    This executes the supplied binary as the current user. It is not a
    sandbox or a malware scan. Only run packages from trusted sources.
    """
    from PySide6.QtGui import QImage, QImageReader

    engine = models.find_engine_binary(package)
    if engine is None:
        raise ValueError("No recognized executable engine")
    with engine.open("rb") as stream:
        header = stream.read(20)
    if len(header) < 20 or header[:4] != b'\x7fELF' or header[4:6] != b'\x02\x01':
        raise ValueError("Expected a 64-bit little-endian Linux ELF binary")
    machine = struct.unpack_from("<H", header, 18)[0]
    expected = {"x86_64": 62, "amd64": 62, "aarch64": 183, "arm64": 183}
    if sys.platform != "linux" or machine != expected.get(platform.machine().lower()):
        raise ValueError("Engine architecture does not match this computer")
    directory = models._compatible_directory(engine, models.find_model_directories(package))
    profile = detect_profile(engine, directory)
    with tempfile.TemporaryDirectory(prefix="ayoup-probe-") as temp:
        source = Path(temp) / "probe.png"
        image = QImage(64, 64, QImage.Format.Format_RGB32)
        image.fill(0xff7094b8)
        if not image.save(str(source)):
            raise RuntimeError("Cannot create test image")
        for scale in profile.native_scales:
            label = translate("engine_verify") if translate else "Verify compatibility"
            progress(f"{label}: {engine.name} ×{scale}")
            output = Path(temp) / f"result-{scale}.png"
            command = [str(engine.resolve()), "-i", str(source), "-o", str(output),
                       "-s", str(scale), "-m", str(directory.resolve()), *profile.args]
            try:
                result = subprocess.run(command, cwd=engine.parent, capture_output=True,
                                        timeout=180, check=False)
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError(f"Engine test x{scale} timed out") from exc
            if result.returncode:
                detail = result.stderr.decode("utf-8", errors="replace")[-2000:]
                raise RuntimeError(f"Engine test x{scale} failed: {detail}")
            reader = QImageReader(str(output))
            decoded = reader.read()
            if decoded.isNull() or decoded.width() != 64*scale or decoded.height() != 64*scale:
                raise RuntimeError(f"Engine produced invalid x{scale} test image")
    return profile


class UpEngineManager:
    @staticmethod
    def catalog():
        return [(key, label, version, installer.package_names(key))
                for key, label, version in CATALOG]

    @staticmethod
    def installed():
        return tuple(models.get_model_names())

    @staticmethod
    def install_catalog(key, progress=lambda message: None, *, translate=None):
        label = translate("engine_download") if translate else "Download and install"
        if all(name in models.get_model_names() for name in installer.package_names(key)):
            label = translate("engine_verify") if translate else "Verify compatibility"
        progress(f"{label}: {key}…")
        return installer.install(key, verify=lambda path: verify_engine(path, progress, translate=translate))

    @staticmethod
    def install_archive(path, progress=lambda message: None, *, translate=None):
        archive = Path(path)
        label = translate("engine_verify") if translate else "Verify compatibility"
        progress(f"{label}: {archive.name}…")
        return models.install_model_archive(
            archive, verify=lambda staged: verify_engine(staged, progress, translate=translate), activate=False
        )
