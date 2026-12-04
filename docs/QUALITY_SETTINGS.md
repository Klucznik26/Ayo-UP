# Quality settings

The existing gear opens general settings. The theme button opens the original
theme selector and applies its theme independently of quality Apply/Cancel.
Quality options are saved on Apply only and locked during running or paused jobs.
Defaults (Auto, 100%, color protection off) preserve the old pipeline behavior.

## Native noise reduction

Auto selects the recognized default profile. Explicit modes are enabled only
when matching paired weights are present in the selected model directory.
Waifu2x: off=-1, low=1, medium=2, high=3. Real-CUGAN: off=0, low=1,
medium=2, high=3. Real-ESRGAN and Universal-NCNN currently expose Auto only.
Noise preferences are stored per installed package; detail/color are global.
If a saved mode becomes unavailable, Auto is shown and used. The selected
native noise profile can change available native scales and the pass plan.
In multipass processing each pass uses the selected profile.

## Detail and color

Detail is a postprocessing blend, not a neural model strength parameter.
0% is conventional smooth interpolation, 100% is the AI result, intermediate
values blend in premultiplied RGBA. The AI pass still runs at 0%.
Optional color protection estimates alpha-weighted RGB means on small
thumbnails, removes a bounded global chromatic cast (up to 24 channel levels),
and approximately preserves luminance. It does not blur spatial detail, but
clipping can affect extremes. It does not guarantee local hue, saturation,
identity or ICC fidelity. The working space for postprocessing is sRGB;
untagged AI output is assumed to use the original image's color space.
The normal no-postprocessing path is unchanged. Processing can allocate
additional full-size image buffers; very large x8 output needs enough RAM.

The output remains staged and atomically published only after dimensions
and processing are validated. Postprocessing uses a lossless PNG intermediate.
Qt only: no additional dependencies.

The synthetic tests validate flags, format and dimensions, color correction,
blending, option persistence and batch snapshot. Real model inference and
visual quality remain to be tested on Fedora.
