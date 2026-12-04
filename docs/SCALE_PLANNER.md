# Scale planner

AyoUP target scales: x2, x3, x4, x8. The slider has four discrete positions,
and its tooltip describes the planned passes. The target is not necessarily
the native scale of the neural model.

## Model recognition

The selected package's executable and paired .param/.bin files determine
the capabilities. No version string or CLI -s option by itself proves native
support.

| Engine / recognized weights | Native scales |
| --- | --- |
| waifu2x-ncnn-vulkan: noise0_scale2.0x_model or scale2.0x_model | x2 |
| realesrgan-ncnn-vulkan: realesr-animevideov3-x2/x3/x4 | installed pairs, x2/x3/x4 |
| realesrgan-ncnn-vulkan: known x4plus/x4 models | x4 |
| realcugan-ncnn-vulkan: up2x/up3x/up4x with the same noise suffix | installed pairs, x2/x3/x4 |

Waifu2x defaults to noise 0 when that pair is present; otherwise it uses the
scale-only weights. Real-CUGAN selects one consistent noise profile with the
most available native scales, preferring the conservative default on ties.
Real-ESRGAN prefers its upstream default animevideo family when present and
otherwise recognized x4 models. No silent mixing of different weight families.
Unknown or incomplete model layouts are not advertised as runnable.

Sources:
- https://github.com/nihui/waifu2x-ncnn-vulkan/blob/master/src/main.cpp
- https://github.com/nihui/realcugan-ncnn-vulkan/blob/master/src/main.cpp
- https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan/blob/master/src/main.cpp

## Planning

Prefer an exact neural scale. Among exact routes minimize passes and prefer
larger native factors first. When exact multiplication is impossible, use
the smallest reachable overshoot and downsample once to the target dimensions.

| Native scale(s) | Target x2 | Target x3 | Target x4 | Target x8 |
| --- | --- | --- | --- | --- |
| x2 | 2 | 2 × 2 → 3 | 2 × 2 | 2 × 2 × 2 |
| x2, x3, x4 | 2 | 3 | 4 | 4 × 2 |
| x4 only | 4 → 2 | 4 → 3 | 4 | 4 × 4 → 8 |

An arrow denotes conventional downsampling, not an additional neural pass.
Plans are limited to three passes and at most x16 linear intermediate scale.
A model with only native x4 may therefore use a large x16 intermediate for
target x8 (256 times the original pixel count); the engine or Qt image decoder
may reject large images due to memory limits. This is not a VRAM guarantee.
The tooltip exposes the route before starting. Start with small images.

## Execution

Temporary intermediates are PNG. The final image uses the requested output
extension. Every pass is checked for its expected dimensions. The result is
written in a temporary directory on the destination filesystem, validated,
then atomically moved to its final path. On failure, a preexisting destination
is preserved. Cooperative Stop still acts between complete images, not
between neural passes. The selected model, target scale and output folder
remain locked while the job is paused.

## Validation

The automated tests use synthetic paired weights and mock engine processing;
they do not execute external Vulkan binaries. Confirm actual output sizes on
the installed models, native x4 with a real x4 weight pair, x3 fallback, x8
memory use, stop/resume and preservation of old output on failure.
