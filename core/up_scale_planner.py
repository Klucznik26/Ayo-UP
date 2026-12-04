"""Model-weight capabilities and deterministic integer scale planning.

A CLI accepting -s 4 is not necessarily a native x4 neural model:
waifu2x uses x2 weights even for newer multi-scale commands.
"""
from dataclasses import dataclass
from math import prod
from pathlib import Path

TARGET_SCALES = (2, 3, 4, 8)


@dataclass(frozen=True)
class ModelProfile:
    native_scales: tuple[int, ...]
    args: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScalePlan:
    passes: tuple[int, ...]
    target: int

    @property
    def ai_scale(self):
        return prod(self.passes)

    @property
    def needs_resize(self):
        return self.ai_scale != self.target


def _pair(directory, stem):
    return all((directory / (stem + ext)).is_file() for ext in (".param", ".bin"))


def noise_profiles(engine_bin: Path, model_dir: Path):
    """Explicit native denoise modes; never infer support from the CLI alone."""
    profiles = {}
    if engine_bin.name == "waifu2x-ncnn-vulkan":
        for label, noise in (("off", -1), ("low", 1), ("medium", 2), ("high", 3)):
            stem = "scale2.0x_model" if noise == -1 else f"noise{noise}_scale2.0x_model"
            if _pair(model_dir, stem):
                profiles[label] = ModelProfile((2,), ("-n", str(noise)))
    elif engine_bin.name == "realcugan-ncnn-vulkan":
        for label, noise, suffix in (("off", 0, "no-denoise"), ("low", 1, "denoise1x"),
                                     ("medium", 2, "denoise2x"), ("high", 3, "denoise3x")):
            scales = tuple(s for s in (2, 3, 4) if _pair(model_dir, f"up{s}x-{suffix}"))
            if scales:
                profiles[label] = ModelProfile(scales, ("-n", str(noise)))
    return profiles


def detect_profile(engine_bin: Path, model_dir: Path, noise="auto") -> ModelProfile:
    """Recognize known upstream weight layouts and optional native denoise."""
    engine = engine_bin.name
    modes = noise_profiles(engine_bin, model_dir)
    if noise != "auto":
        if noise not in modes:
            raise ValueError(f"Native denoise mode {noise} unavailable in {model_dir}")
        return modes[noise]
    if engine == "waifu2x-ncnn-vulkan":
        if _pair(model_dir, "noise0_scale2.0x_model"):
            return ModelProfile((2,), ("-n", "0"))
        if modes:
            return next(iter(modes.values()))
    elif engine == "realcugan-ncnn-vulkan":
        conservative = tuple(s for s in (2, 3, 4) if _pair(model_dir, f"up{s}x-conservative"))
        candidates = ([ModelProfile(conservative, ("-n", "-1"))] if conservative else [])
        candidates.extend(modes.values())
        if candidates:
            return max(candidates, key=lambda profile: len(profile.native_scales))
    elif engine == "realesrgan-ncnn-vulkan":
        scales = tuple(s for s in (2, 3, 4)
                       if _pair(model_dir, f"realesr-animevideov3-x{s}"))
        if scales:
            return ModelProfile(scales, ("-n", "realesr-animevideov3"))
        for name in ("realesrgan-x4plus", "realesrgan-x4plus-anime",
                     "realesrnet-x4plus", "esrgan-x4"):
            if _pair(model_dir, name):
                return ModelProfile((4,), ("-n", name))
    elif engine == "upscayl-bin":
        # Explicit known weight names only; arbitrary filenames do not prove scale.
        for name, scale in (("4xLSDIR", 4), ("4xLSDIRPlus", 4),
                            ("spanx2_ch52", 2), ("spanx4_ch52", 4)):
            if _pair(model_dir, name):
                return ModelProfile((scale,), ("-n", name))
    raise RuntimeError(f"No recognized paired upscaling weights in {model_dir}")


def plan_scale(native_scales, target):
    """Prefer exact AI scaling, then the smallest overshoot and downsample.

    At most three passes, and at most x16 intermediate size. No ordinary
    interpolation is presented as native AI scaling.
    """
    if target not in TARGET_SCALES:
        raise ValueError(f"Unsupported target scale: {target}")
    scales = sorted(set(native_scales) & {2, 3, 4, 8}, reverse=True)
    candidates = []

    def search(passes, factor):
        if factor >= target:
            candidates.append(ScalePlan(passes, target))
            return
        if len(passes) == 3:
            return
        for scale in scales:
            if factor * scale <= 16:
                search(passes + (scale,), factor * scale)

    search((), 1)
    if not candidates:
        raise RuntimeError(f"No safe scale path for x{target} with {scales}")
    return min(candidates, key=lambda p: (
        p.needs_resize, p.ai_scale, len(p.passes), tuple(-s for s in p.passes)
    ))


def available_scales(profile):
    targets = []
    for scale in TARGET_SCALES:
        try:
            plan_scale(profile.native_scales, scale)
        except RuntimeError:
            continue
        targets.append(scale)
    return tuple(targets)
