"""Install pinned upstream Linux engines into the user model directory.

Run with AyoUP closed: python3 -m core.up_install_engines
No sudo, no writes to the source tree, no replacement of existing packages.
"""
import argparse
import hashlib
import json
import platform
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from core import up_image_upscale_models as models

UNIVERSAL = "TNTwise/Universal-NCNN-Upscaler"
RELEASES = {
    "waifu2x": ("nihui/waifu2x-ncnn-vulkan", "20250915", "waifu2x-20250915"),
    "realcugan": ("nihui/realcugan-ncnn-vulkan", "20220728", "realcugan-20220728"),
    "realesrgan": ("xinntao/Real-ESRGAN-ncnn-vulkan", "v0.2.0", "realesrgan-20220424"),
    "universal": (UNIVERSAL, "20240910-002720", "universal-ncnn-LSDIR-20240910"),
}


def request(url):
    return urlopen(Request(url, headers={"User-Agent": "AyoUP-engine-installer",
                                         "Accept": "application/vnd.github+json"}), timeout=90)


def release_assets(repo, tag):
    with request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}") as response:
        payload = json.load(response)
    if payload.get("tag_name") != tag:
        raise RuntimeError(f"Unexpected release: {repo}/{tag}")
    return payload["assets"]


def choose_linux_zip(assets):
    matches = []
    for asset in assets:
        name = asset["name"].lower()
        if not name.endswith(".zip") or not any(s in name for s in ("linux", "ubuntu", "manylinux")):
            continue
        if any(s in name for s in ("arm", "aarch", "riscv", "loong", "i686", "32bit", "android")):
            continue
        matches.append(asset)
    if len(matches) != 1:
        raise RuntimeError("Expected exactly one x86-64 Linux ZIP; assets: " +
                           ", ".join(a["name"] for a in assets))
    return matches[0]


def download(asset, directory):
    name = asset["name"]
    if Path(name).name != name or name in (".", ".."):
        raise ValueError("Invalid asset filename")
    url = asset["browser_download_url"]
    if not url.startswith("https://github.com/"):
        raise ValueError("Unexpected asset origin")
    target = directory / name
    checksum = hashlib.sha256()
    size = 0
    print(f"  Download: {name}", flush=True)
    with request(url) as response, target.open("wb") as stream:
        while chunk := response.read(1024 * 1024):
            stream.write(chunk)
            checksum.update(chunk)
            size += len(chunk)
    if size != asset["size"]:
        raise RuntimeError(f"Incorrect download size: {name}")
    digest = asset.get("digest")
    if digest and digest.startswith("sha256:") and digest[7:] != checksum.hexdigest():
        raise RuntimeError(f"SHA256 mismatch: {name}")
    return target


def fetch_archive(repo, tag, temporary, staged):
    asset = choose_linux_zip(release_assets(repo, tag))
    models.extract_model_zip(download(asset, temporary), staged)


def add_lsdir(temporary, staged):
    if any((directory / "4xLSDIR.param").is_file() and
           (directory / "4xLSDIR.bin").is_file()
           for directory in models.find_model_directories(staged)):
        return
    assets = release_assets(UNIVERSAL, "Realistic")
    # Upstream lists 4xLSDIR as a native x4 model. Never pick a similarly
    # named Plus variant by accident or infer scale from an unknown file.
    archives = [a for a in assets if a["name"].lower() in
                ("4xlsdir.zip", "4xlsdir-ncnn.zip", "4xlsdir_ncnn.zip")]
    weights = staged / "models"
    weights.mkdir(exist_ok=True)
    if len(archives) == 1:
        unpacked = temporary / "lsdir"
        unpacked.mkdir()
        models.extract_model_zip(download(archives[0], temporary), unpacked)
        for ext in (".param", ".bin"):
            found = [p for p in unpacked.rglob("*")
                     if p.is_file() and p.name.lower() == "4xlsdir" + ext]
            if len(found) != 1:
                raise RuntimeError(f"Missing unambiguous LSDIR weight: {ext}")
            shutil.copy2(found[0], weights / ("4xLSDIR" + ext))
    else:
        for ext in (".param", ".bin"):
            found = [a for a in assets if a["name"].lower() == "4xlsdir" + ext]
            if len(found) != 1:
                raise RuntimeError("Could not identify upstream LSDIR weights; assets: " +
                                   ", ".join(a["name"] for a in assets))
            shutil.copy2(download(found[0], temporary), weights / ("4xLSDIR" + ext))


def select_esrgan_family(staged, *, photo):
    """Keep distinct photographic and anime-video packages selectable."""
    for path in staged.rglob("*"):
        if not path.is_file() or path.suffix not in (".param", ".bin"):
            continue
        anime = path.stem.startswith("realesr-animevideov3-")
        if (photo and anime) or (not photo and not anime):
            path.unlink()


def package_names(key):
    name = RELEASES[key][2]
    return (name + '-photo', name + '-animevideo') if key == 'realesrgan' else (name,)


def install(key, *, verify=None):
    repo, tag, name = RELEASES[key]
    models.ensure_model_dirs()
    desired = package_names(key)
    missing = [entry for entry in desired if not (models.MODELS_DIR / entry).exists()]
    if not missing:
        for entry in desired:
            if not models.is_runnable_model(models.MODELS_DIR / entry):
                raise RuntimeError(f"Existing package is incomplete: {entry}; move it aside before retrying")
        print("  Already installed: " + ", ".join(desired))
        if verify is not None:
            for entry in desired:
                verify(models.MODELS_DIR / entry)
        return desired
    with tempfile.TemporaryDirectory(prefix=".install-", dir=models.MODELS_DIR) as temp:
        temporary = Path(temp)
        staged = temporary / "package"
        staged.mkdir()
        if key == "realesrgan":
            # Official upstream user-facing project also hosts this binary.
            try:
                fetch_archive(repo, tag, temporary, staged)
            except Exception:
                shutil.rmtree(staged)
                staged.mkdir()
                fetch_archive("xinntao/Real-ESRGAN", "v0.2.5.0", temporary, staged)
        else:
            fetch_archive(repo, tag, temporary, staged)
        if key == "universal":
            add_lsdir(temporary, staged)
        if key == "realesrgan":
            variants = []
            for entry in missing:
                variant = temporary / entry
                shutil.copytree(staged, variant)
                select_esrgan_family(variant, photo=entry.endswith("-photo"))
                if not models.is_runnable_model(variant):
                    raise RuntimeError(f"Release lacks recognized weights for {entry}")
                if verify is not None:
                    verify(variant)
                variants.append((variant, entry))
            for variant, entry in variants:
                models.publish_model_directory(variant, entry)
                print(f"  Installed: {entry}")
        else:
            if verify is not None:
                verify(staged)
            models.publish_model_directory(staged, name)
            print(f"  Installed: {name}")
    return desired


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engines", nargs="*", choices=[*RELEASES, "all"],
                        default=None)
    args = parser.parse_args(argv)
    if sys.platform != "linux" or platform.machine().lower() not in ("x86_64", "amd64"):
        parser.error("This installer currently targets Linux x86-64.")
    requested = args.engines or ["all"]
    keys = list(RELEASES) if "all" in requested else list(dict.fromkeys(requested))
    failed = []
    for key in keys:
        print(f"{key}:", flush=True)
        try:
            install(key)
        except Exception as exc:
            failed.append(key)
            print(f"  FAILED: {exc}", file=sys.stderr, flush=True)
    print("Available packages:", ", ".join(models.get_model_names()))
    if failed:
        print("Failed: " + ", ".join(failed), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
