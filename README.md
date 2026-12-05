# AyoUP 1.9.0

**Multi-engine AI image upscaling for Linux**

[Polska wersja](README_PL.md) · [Ayo Ecosystem](https://klucznik26.github.io/AyoWWW/)

![Version 1.9.0](https://img.shields.io/badge/version-1.9.0-49BE9E) ![Linux](https://img.shields.io/badge/platform-Linux-303D50) ![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![49 languages](https://img.shields.io/badge/languages-49-49BE9E)

AyoUP is a desktop application for enlarging photographs, digital art and AI-generated images using compatible NCNN/Vulkan engines. It combines model-aware scaling, adjustable reconstruction, batch processing and a responsive, customizable Qt interface. Images are processed locally; downloading new engines requires an internet connection.

![AyoUP 1.9.0 — Black & Emerald](screenshots/1.9.0/emerald.webp)

*Black & Emerald theme, carbon sidebar, image preview, animated thumbnail fan and file queue. Screenshots show the Polish interface.*

## What's new in 1.9.0

- Redesigned interface with seven themes, a carbon sidebar, animated image fan, file cards and animated AyoUP signature.
- Before/after image comparison and an expandable image workspace.
- Four target scales: **×2, ×3, ×4 and ×8**. The planner prefers native neural-network scales and uses multiple passes or resizing when necessary.
- Built-in engine manager: download supported packages, install trusted ZIP archives, verify compatibility and refresh the engine list.
- Quality settings: native noise reduction where supported, adjustable detail reconstruction and optional color protection.
- Stop and resume a batch at image boundaries without repeating completed images.
- 49 interface languages with consistent translation catalogs and automated localization checks.
- Modular processing core, independently embeddable UI components and public Python API designed for future AyoHUB integration.

## Interface gallery

| Dark | Light |
| :---: | :---: |
| ![Dark](screenshots/1.9.0/dark.webp) | ![Light](screenshots/1.9.0/light.webp) |
| **Creative** | **Arctic** |
| ![Creative](screenshots/1.9.0/creative.webp) | ![Arctic](screenshots/1.9.0/arctic.webp) |

<details>
<summary>System theme</summary>

![System theme](screenshots/1.9.0/system.webp)

</details>

The seventh theme, Relax, is also available in the application.

### Settings and localization

<table>
<tr><th>49 languages</th><th>Quality settings</th></tr>
<tr><td width="50%" valign="top"><img src="screenshots/1.9.0/languages.webp" alt="Language selector" width="440"></td><td width="50%" valign="top"><img src="screenshots/1.9.0/settings.webp" alt="Quality settings" width="440"></td></tr>
</table>

The gear icon opens general settings, including the theme selector and image reconstruction options.

## Supported engines

| Engine | Model capabilities |
| --- | --- |
| [Waifu2x](https://github.com/nihui/waifu2x-ncnn-vulkan) | Native ×2; noise reduction with matching weights |
| [Real-CUGAN](https://github.com/nihui/realcugan-ncnn-vulkan) | Native ×2/×3/×4 depending on weights; selectable noise profiles |
| [Real-ESRGAN NCNN Vulkan](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan) | Separate photo ×4 and anime-video model families |
| [Universal-NCNN-Upscaler](https://github.com/TNTwise/Universal-NCNN-Upscaler) | Recognized weight families, including LSDIR ×4 |

AyoUP plans the requested scale using the weights actually installed. Not every target scale is native to every model; for example, ×8 may require more than one inference pass and intermediate resizing.

The **+** button next to the engine selector opens the manager. New GUI installations are staged and verified using architecture checks, paired weights and a real 64 × 64 pixel inference test for each detected native scale. The catalog uses pinned releases, rather than automatically discovering new versions. Local archives must be trusted: the compatibility test executes the included binary under your user account, not in a sandbox.

See [engine installation details](docs/ENGINE_INSTALLER.md) and [scale planning](docs/SCALE_PLANNER.md).

## Reconstruction controls

| Control | Purpose |
| --- | --- |
| Noise reduction | Auto, Off, Low, Medium or High, when matching native weights are available |
| Detail reconstruction | 0–100% blend between conventional interpolation and the neural-network result |
| Original color protection | Optional, bounded global chromatic cast correction without spatial blurring |

Defaults preserve the standard AI output: automatic noise profile, 100% detail reconstruction and color protection off. Color protection is not a guarantee of local color or ICC fidelity. Quality settings are captured when a batch starts and retained when it resumes.

See [quality settings](docs/QUALITY_SETTINGS.md) for precise processing behavior.

## Run from source

### Requirements

- Linux, Python 3.10 or later and PySide6 (Qt for Python).
- A Vulkan-capable GPU and working Vulkan drivers for the supported GPU engines.
- The built-in download catalog targets Linux x86-64.
- Sufficient RAM, VRAM and disk space for intermediate images, especially with ×8 scaling.

### Installation

```bash
git clone https://github.com/Klucznik26/Ayo-UP.git
cd Ayo-UP
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install PySide6
python3 AyoUp.py
```

In AyoUP, click **+**, choose a supported engine, and download and install it. Alternatively, select a trusted compatible ZIP package. No administrator privileges are required for engine installation.

The command-line installer is also available (close AyoUP first):

```bash
python3 -m core.up_install_engines all
```

The CLI checks package structure; the graphical manager additionally performs real test inference. Third-party binaries and weights are distributed separately and retain their upstream license terms.

Models are installed in `~/.local/share/ayo-up/models/`; preferences are stored in `~/.config/ayo-up/settings.json`.

### Basic workflow

1. Open images or a folder, or drag and drop files into the central workspace.
2. Choose the output folder, installed engine and target scale.
3. Optionally adjust reconstruction quality in Settings.
4. Start processing. Stop completes the current image before pausing; Resume continues the remaining queue.
5. Select a processed image to compare the original and the result.

Supported input extensions: PNG, JPG, JPEG and WebP. Folder selection includes recursive scanning. Outputs use a scale suffix such as `_AUPx4` and are published only after the pipeline completes successfully. Paused jobs are held in memory and do not survive closing the application.

## Supported languages (49)

| | | | |
| --- | --- | --- | --- |
| Albanian | Danish | Hungarian | Polish |
| Armenian | Dutch | Icelandic | Portuguese |
| Azerbaijani | English | Interslavic | Romanian |
| Basque | Estonian | Irish | Serbian |
| Bosnian | Finnish | Italian | Slovak |
| Bulgarian | French | Japanese | Slovenian |
| Catalan | Galician | Kazakh | Spanish |
| Corsican | Georgian | Latvian | Swahili |
| Croatian | German | Lithuanian | Swedish |
| Czech | Greek | Luxembourgish | Tajik |
| Hindi | Macedonian | Maltese | Turkish |
| Moldovan locale | Montenegrin | Norwegian Bokmål | Ukrainian |
| Uzbek | | | |

Each application catalog contains 143 keys. Some system-provided Qt strings depend on installed Qt translation catalogs; external engine diagnostics may appear in their original language. Native-speaker review remains valuable.

## Architecture and development

AyoUP uses Python, PySide6, Qt Widgets and Qt Quick/QML, with external NCNN/Vulkan inference engines. The core and UI modules are independently reusable through `ayoup_api.py`.

- `UpCore` — queue, processing lifecycle and model/quality configuration.
- `UpEngineManager` — package installation and validation.
- `UpQualitySettingsUI` and `QualityOptions` — quality controls and immutable batch options.
- `UpWorkspace`, `UpControl`, `ImageDrop`, `ImageFan`, `FileList`, `Signature` — independently embeddable interface components.

For developers: [modular workspace API](docs/MODULAR_WORKSPACE.md), [localization](docs/TRANSLATIONS.md), [quality pipeline](docs/QUALITY_SETTINGS.md).

Run the regression suite without a GPU:

```bash
python3 -m compileall -q ayoup_api.py config core gui tests
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The tests cover synthetic engine fixtures, queue lifecycle, scale planning, quality processing and translation consistency. Real GPU inference and visual quality should also be checked on the target system.

## Ayo Ecosystem

AyoUP is part of a family of standalone applications being developed for a shared modular ecosystem:

- [AyoARCHI](https://github.com/Klucznik26/AyoARCHI) — browse images inside archives without extracting them.
- [AyoCONVERT](https://github.com/Klucznik26/AyoCONVERT) — image format conversion.
- [AyoSORT](https://github.com/Klucznik26/AyoSORT) — image organization.
- [AyoMONITOR](https://github.com/Klucznik26/AyoMONITOR) — system resource monitoring.
- **AyoHUB** — planned unified workspace integrating independent Ayo applications.

[Explore the Ayo Ecosystem](https://klucznik26.github.io/AyoWWW/)
