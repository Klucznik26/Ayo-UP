# AyoUP modular workspace — host integration, stage 1

Status: implementation in experiment/qtquick. Public entry point: ayoup_api
(API_VERSION = 1). This is a local Python/Qt API, not yet the cross-process
AyoHUB protocol. Importing the facade alone creates no Qt application or window.

## Boundaries

| Module | Import | Public surface |
| --- | --- | --- |
| UpCore | core.up_core.UpCore | load, select, step, cycle_sort, start, request_stop, resume, state, results, preview_paths, sort_mode, progress, busy, stopping, paused, can_close, get_supported_scales, get_scale_plan, model operations |
| UpControl | gui.up_image_upscale_ui.ImageUpscaleUI | files_requested, run_requested, stop_requested, resume_requested; set_ready_state, set_run_state, set_progress, reset_progress, show_status, clear_status |
| ImageDrop | gui.up_file_drop_ui.FileDropUI | files_dropped; show_preview, show_comparison, transition_preview, reset_preview |
| ImageFan | gui.up_panels_ui.ImageFanPanel | set_files, set_current, clear_files; sort_requested, step_requested |
| FileList | gui.up_panels_ui.FileListPanel | set_files, set_current, set_result, clear_files; selection_requested |
| Signature | gui.up_signature_ui.SignatureUI | optional widget; host can replace or omit |
| AyoDialog | gui.up_file_dialog_ui | create_file_dialog, select_files, select_directory, FileDialogTitleBar |
| Controller | gui.up_controller.UpController | binds explicit panel instances to one core; owns no shell |

The queue, selected path, sort order and output mappings belong to UpCore.
The views send intentions through signals; the controller reflects snapshots in
all panels. FileListPanel blocks row signals on programmatic updates. The
standalone MainUI owns window chrome and a core, not the processing loop.
The composite PreviewUI is an optional adapter, not a required UI boundary.

## Host assembly

Create a QApplication in the host, apply the host's own style and translations,
then use the explicit core and workspace. Do not call AyoUp.main() inside a
host. Keep a strong reference to the core for the lifetime of an active job.

```python
from ayoup_api import UpCore, UpWorkspace

core = UpCore()
workspace = UpWorkspace(
    core=core,
    with_settings=False,      # no AyoUP carbon/sidebar/settings
    theme_provider=lambda: {},  # fall back to host palette for custom painting
    orbit_painter=False,      # no AyoUP orbit on the list
    signature_factory=None,   # host may provide its own or omit it
)
# Mount workspace in the host's own layout.
# Call workspace.refresh_style() when the injected palette changes.
```

For independent placement, construct ImageUpscaleUI(backend=core),
FileDropUI, ImageFanPanel and FileListPanel with the host's parent and options.
Keep an UpController(core, control, drop, fan, files, parent=host) alive.
The workspace constructor without core preserves the older passive composite
for legacy consumers; do not attach two controllers to the same panels.

The host may inject translate(key), language(), settings (get_output_dir,
set_output_dir, tr), file_picker(parent, title, filters, multiple=False),
directory_picker(parent, title), and a custom orbit_painter(painter, path,
elapsed_ms). Passing orbit_painter=False disables animated hover on the file
cards. The global button-orbit installer remains in the standalone launcher;
the workspace never installs it. Signature factory accepts a parent widget.

theme_provider() returns a palette dictionary. Fan/list/drop accept omitted
colors with QWidget palette fallbacks. AyoDialog also fills omitted color tokens from the current Qt palette. The
host may override name, bg_main, border, title, icon_color, text_muted,
selection_text, selection_bg, field_alt_bg, accent, danger and danger_hover,
or inject its own file/directory picker instead.
AyoUP still has its original default palette and QSS in standalone mode.
For full custom appearance the host supplies its own QSS; some intrinsic
drawing details, geometry and format colors remain in the widgets.

## Core lifecycle

UpCore requires a Qt event loop and can be used without creating any widgets.
Signals:
- queue_changed(state, shuffle), selection_changed(state), model_changed(state)
- busy_changed(busy), run_state_changed(), batch_started(total)
- item_started(index, total, path), item_finished(index, total, path, output, error)
- batch_finished(errors) after the worker thread has stopped

Do not change models or replace/sort the queue during a batch. Do not destroy
the core or its process while a job is active. The standalone shell defers a
requested close until the batch finishes rather than calling QThread.terminate.
request_stop() is cooperative: it lets the current image finish, then stops
before starting another. run_state_changed() exposes stopping/paused states.
After batch_finished, inspect paused: true means unprocessed paths remain.
resume() continues the original job snapshot and progress, without repeating
attempted images (including failed images). Scale, output directory and model
are frozen for the paused job. Sorting changes display order only. Loading a
new valid queue discards the paused job state, not any files already saved.
Pause state is in memory only, not a persisted checkpoint across restarts.
Do not block the GUI thread waiting for batch_finished.

The existing engines and model configuration are process-global. This stage
does not guarantee concurrent independent UpCore instances in one process.
AyoHUB's process separation and IPC/plugin discovery will be a later layer;
do not load these generic core/gui packages from multiple applications into
the same Python namespace. Existing worker pipeline and storage paths remain
in AyoUP. No separate AyoUI library or fork of the business logic is created.

## Regression checks

```bash
python3 -m compileall -q ayoup_api.py core gui tests
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -p test_modular_workspace.py -v
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -p test_scale_planner.py -v
python3 AyoUp.py
```

The smoke tests mock the upscaler, so no GPU or model is required. They cover
queue/selection/sort, asynchronous completion including a failed item, and
workspace mounting without settings/signature/orbit, repeated thread lifecycles,
stop during an image, resume, and stop before worker startup. They do not prove the
real engine works or the visual result on Wayland. Manually check the seven
themes, file/folder/drop input, fan sorting and wheel, file row selection,
real batch progress and results, comparison, and normal close. Run a small
real batch before testing larger queues.

The facade exports the eight local functional modules plus file-dialog
functions; tests cover host assembly and reattaching another view to an
existing core. The generic internal core/gui imports are intentionally not
exposed as the future IPC contract. Validate all regression tests and the
real standalone engine before declaring this stage complete. AyoHUB process
adapter and IPC remain a separate future task.

## Scaling contract

Supported target scales: 2, 3, 4, 8. get_scale_plan(target) returns an immutable
ScalePlan describing the actual neural passes and any final downsample;
get_supported_scales() lists available targets. Native scales are determined
from recognized .param/.bin weight pairs in the selected model directory.
See SCALE_PLANNER.md for engine-specific rules and limits.

## Quality settings

`QualityOptions(noise='auto', detail=100, protect_colors=False)` is immutable.
`UpCore.get_quality_options()`, `set_quality_options(options)`,
`get_noise_levels()` and `quality_changed` expose the settings to hosts.
Options are snapshotted once per batch and reused when resuming.
`UpQualitySettingsUI` is independently mountable via `ayoup_api`.
See QUALITY_SETTINGS.md for exact processing semantics.
