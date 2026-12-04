# Official engine packages on Fedora / Linux x86-64

## Graphical engine manager

The existing + button next to the engine selector opens UpEngineManagerUI.
It shares the AyoDialog title bar and uses the host theme and file picker.
The reusable UpEngineManager service and its UI are exposed via ayoup_api.

The catalog offers the four pinned official releases. Existing catalog
packages can be verified without reinstalling. The ZIP option requires
explicit trust confirmation: testing executes the included binary under
the user's account, not in a security sandbox.

New GUI installations are staged and checked before publication:
- recognized executable and paired weights;
- 64-bit Linux ELF architecture matching the host;
- actual inference on a 64x64 image for every detected native scale;
- successful exit and decodable output with the expected dimensions.

A failed test leaves the candidate unpublished. The worker runs off the
GUI thread; the dialog displays progress and error messages and cannot
close until the finite task completes. Each inference has a 180-second
timeout. The main engine selector is refreshed after closing the manager;
the previously selected engine is preserved when still available.
Existing packages are not removed after a failed verification.

The manager currently uses the pinned catalog, not automatic discovery
of newer releases or arbitrary URLs. The older CLI installer still uses
structural checks only unless a verification callback is supplied.
Polish and English are supported, other locales fall back to English.

Tests: `python3 -m unittest discover -s tests -p test_engine_manager.py -v`.
These mock inference; a real GPU and dialog test on Fedora is still required.

Close AyoUP, then run from the project root:

```bash
python3 -m core.up_install_engines all
python3 AyoUp.py
```

The installer downloads pinned upstream release assets through GitHub's public
release API. It validates download size and SHA256 when the release supplies a
digest, safely extracts ZIP files, restores executable permission on recognized
ELF binaries and checks for supported weight pairs before publishing a package.
No sudo is required. Existing packages are not overwritten or removed.

| Entry | Source / pinned release |
| --- | --- |
| waifu2x-20250915 | nihui/waifu2x-ncnn-vulkan 20250915 |
| realcugan-20220728 | nihui/realcugan-ncnn-vulkan 20220728 |
| realesrgan-20220424-photo | xinntao/Real-ESRGAN-ncnn-vulkan v0.2.0 |
| realesrgan-20220424-animevideo | same executable release, separate model weights |
| universal-ncnn-LSDIR-20240910 | TNTwise/Universal-NCNN-Upscaler 20240910-002720 + Realistic 4xLSDIR |

Packages are installed in ~/.local/share/ayo-up/models. The old waifu2x
directory remains untouched; the newer release is selectable alongside it.
The active selection is not forcibly changed. Individual retry:
`python3 -m core.up_install_engines universal` (or waifu2x, realcugan, realesrgan).
A failed download or validation does not stop installation of other engines.
A nonzero exit means at least one requested engine failed.

Real-ESRGAN photo and anime-video are exposed separately because the default
anime-video weights would otherwise mask the photographic x4 weights.
Universal uses the upscayl-bin CLI with explicit known weight names;
4xLSDIR is the initial model. It is not a generic arbitrary-model import
mechanism yet. CPU selection is not yet exposed in the AyoUP UI.

Upstream source and releases:
- https://github.com/nihui/waifu2x-ncnn-vulkan/releases/tag/20250915
- https://github.com/nihui/realcugan-ncnn-vulkan/releases/tag/20220728
- https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan/releases/tag/v0.2.0
- https://github.com/TNTwise/Universal-NCNN-Upscaler/releases/tag/20240910-002720
- https://github.com/TNTwise/Universal-NCNN-Upscaler/releases/tag/Realistic

Upstream binaries and weights retain their own licenses; no third-party
binaries are embedded in AyoUP's source repository. Installation is local
and separate from AyoUP code. Universal-NCNN is AGPL-3.0; individual models
have their own terms. Check redistribution rights before making an installer
bundle that contains those files.

Regression tests use synthetic ZIPs and weight files:
```bash
python3 -m unittest discover -s tests -p test_engine_installer.py -v
```
They do not verify a real download or inference. Validate the first download
and one small x4 image per new engine on Fedora. Release asset naming or
availability can change; the installer reports the actual asset names if
it cannot identify a package unambiguously.
