# FormatForge GUI handoff · Block 8

**Start here in the next session.** The author accepted the backend for GUI work in the Block 7 review. Build the Windows desktop interface in Block 8. The first useful milestone is to import a folder, see its first proposed filename and inspect the same rows in Dry run without creating any output. The next milestone is a verified conversion and a responsive Status tab.

**Copy this into the new chat:**

> Continue Block 8 from docs/gui_handoff.md in this repository. Read the root contributor instructions, current Session 5 references and author decisions first. Verify PR #31 and branch from the latest completed code. Build the GUI in the specified order, using the existing AppController and real backend. Keep the reviewed plan attached to conversion. Test with isolated fixtures and update the module logs and tickets in the same commits. Do not push or merge without my approval. Leave packaging for Block 9.

**Workspace at handoff:** `D:\Self Projects\Format_Forge`. Open this project in the next session so the relative links work.

## 1. Establish the correct starting point

Snapshot at 2026-12-26 23:55 local time. The checkout was clean on `feat/heif-input` and matched its remote. [PR #30](https://github.com/CptVedant/Format_Forge/pull/30) merged the controller and metadata work. The fetched `origin/main` was still `ed968be`. [PR #31](https://github.com/CptVedant/Format_Forge/pull/31) has the HEIF backend plus [the latest review fixes](https://github.com/CptVedant/Format_Forge/commit/ec27ffd) at `ec27ffd`. That commit was outside main at handoff. Recheck before coding. This file is a later documentation change.

```powershell
git status -sb
git branch -vv
git fetch origin main
git log -3 --oneline origin/main
git ls-remote origin refs/heads/feat/heif-input refs/pull/31/head
git merge-base --is-ancestor ec27ffd origin/main
```

- If the last command succeeds, create the new branch from `origin/main`. If GitHub used squash or rebase, verify the merged PR and compare the actual code before choosing the base.
- If #31 is still under review, start from its verified tip including ec27ffd. Keep GUI commits separate. Retain earlier feature branches. Avoid relying on a stale local `main`. Preserve unrelated edits.
- Suggested command after checking the base: `git switch --no-track -c feat/gui-widgets origin/main`. For an unmerged #31, substitute the verified HEIF tip. Carry this document forward if it exists only locally.
- Check for existing GitHub issues by module path before creating one per new module. Follow [AGENTS.md](../AGENTS.md) and directive §§10–14. Include code, tests and matching logs in each commit. Use real issue numbers, a reason and the required co-author trailer. Verify the remote after any approved push.

## 2. Read in this order

1. [Project rules](../AGENTS.md), then [Claude_AGENTS.md](Session%205%20%28latest%29/Claude_AGENTS.md), especially §§2–7 and §§10–14. Use the latest Session 5 folder. The author owns the requirements and specification documents.
2. [FormatForge_SRS_v2_0.docx](Session%205%20%28latest%29/FormatForge_SRS_v2_0.docx) for feature behavior, tabs, appearance and acceptance criteria. [FormatForge_System_Specification_v2_0.docx](Session%205%20%28latest%29/FormatForge_System_Specification_v2_0.docx) for exact file layout, interfaces, threading, flows and tests. Start with §§3–6 and 13. Check proposed items against the author decisions before using them.
3. [Author review](backend_review.md), [closed decisions](logs/closed_tickets.md), [open tickets](logs/open_tickets.md) and [GUI run checklist](end_to_end_checks.md). The latest author answers supersede the historical review questions. The backend is accepted, and the outstanding release checks have separate owners and triggers.
4. [Controller](../app/core/controller.py) and [its integration tests](../tests/test_controller.py) are the best working examples. Read [config](logs/config.md), [core](logs/core.md), [workers](logs/workers.md), [GUI](logs/gui.md) and [repository history](logs/repo.md) as needed.

## 3. Scope and build order

The CustomTkinter package was missing from the development environment at handoff. Check both interpreters and the approved stack in Spec §2 before implementation. The current [requirements file](../requirements.txt) covers backend image dependencies. The author approved [tkinterdnd2 for Windows](logs/closed_tickets.md#od-18-windows-drop-dependency). Keep picker fallback available. Record unresolved decisions in [comms.md](../comms.md) when asking the author. Continue with unaffected parts.

1. Build reusable components under `app/gui/widgets/` in the directive's layout: thumbnail grid, file list, folder row, naming editor, field picker, quality control, background selector, Dry run table, progress panel, console view, preset bar and appearance preview.
2. Build `app/gui/tabs/` in this order: Input, Customize, Output, Status, Settings, About. Customize is a labelled placeholder. Do not invent an editor, extra formats or unrelated features.
3. Compose `app/gui/main_window.py` and then the small root `main.py`. The GUI imports the backend only through `app.core.controller`. Keep conversion rules in core and all Tk work on the UI thread. Where a facade is missing, add a narrow controller method and a test instead of importing the planner, runner or worker internals from a widget.
4. Stop after the GUI report for review. Block 9 owns install/uninstall scripts, Nuitka standalone distribution, native HEIF libraries and release documentation. No desktop capture or control of the author's input devices. Use isolated test windows or emulation.

## 4. Controller wiring that matters

| User action | Existing backend contract | GUI responsibility |
| --- | --- | --- |
| Launch | `AppController().startup()` returns a future. Read `missing`, `gpu_available` and `message`. Loaded settings and presets are available through `controller.config`. | Show missing-tool guidance separately from CPU fallback. Initialize Default after startup. Keep the window responsive during the real hardware probe. |
| Picker or drop | `import_paths(paths)` returns a future of `ImportBatch` with `files`, `sizes`, `suggested_destination` and `transparent`. Pass native Path objects. | Group by source-relative folder, display root items under Main folder, use the suggested sibling only until the user chooses a destination. Keep the user's chosen folder when format changes. |
| Thumbnail | The import already requests previews. Drain `controller.thumbnails.results`. Each result has path, format, image and placeholder. | Match by full path, ignore removed rows, create Tk images on the UI thread and keep references while displayed. A placeholder never disqualifies a conversion. |
| Edit output | `apply_preset(settings, preset)` returns updated settings. `preview(files, settings, destination, decisions=...)` returns a future for all rows. | Debounce edits and ignore stale futures. Use the first planned row for the live comparison. Show JPEG background choices only when the batch actually contains transparency. |
| Dry run | `start_dry_run` refreshes the destination synchronously. `build_plan` is the shared planner entry. | Schedule the refresh off the UI thread. Add an async controller wrapper if necessary. Display all rows below Dry run and above Convert. Planning must never create folders, encode files or start FFmpeg. |
| Convert | `start_run` returns a future. Its successful result is the active worker pool, not a completed conversion. | Handle preflight exceptions before showing conversion as active. Keep the pool handle to drain its queues. Disable overlapping starts. |
| Cancel and exit | `cancel()` stops the current preflight or conversion. `close()` shuts down imports, thumbnails and the active pool. | Keep polling for final counts and cleanup. Avoid blocking the UI during shutdown. Do not destroy widgets while callbacks still target them. |

**The reviewed-plan contract is essential.** Rows carry source, relative folder, output, collision state, result, missing fields and an optional file identity. Keep the complete row objects, including the identity. Do not rebuild paths from table text. A change to a conflicting file can require another review even when the name has not changed.

```python
# Run the synchronous Dry run call off the Tk event loop.
rows = controller.start_dry_run(files, settings, destination, decisions=choices)
# Show these resolved rows. Dispatch only after review.
launch = controller.start_run(
    files, settings, destination, decisions=choices, expected=rows,
)
```

Use `choices` keyed by source Path. Unresolved Ask rows need Skip or Rename. Recompute and show the resolved plan before submitting those answers. If the listing changed, invalidate the shown rows and refresh Dry run. Never add a Replace action. If `DiskSpaceWarning` is raised, show `folder`, `required` and `free`. Only a deliberate confirmation may retry the same reviewed job with `allow_low_space=True`. The estimate is based on non-skipped source bytes and can underestimate PNG size.

Poll with Tk `after()` about every 100 ms. Do not wait on a pending future or use blocking queue reads from Tk. Cap work per tick for large batches. Handle cancellation and exceptions on the UI thread, and discard results for superseded import or preview requests.

- `pool.progress` carries one-based plan indices, filenames, statuses, reasons, sizes and warnings. Files may finish out of order. Count only terminal rows. Preserve file-specific warnings even on converted rows.
- `pool.console` carries raw FFmpeg diagnostic strings. Keep that surface dark in both themes. Use plain language in the normal activity list.
- `pool.finished` carries `BatchSummary` with `total`, `converted`, `skipped`, `failed`, `unprocessed`, `size`. Drain remaining events before rendering totals. Failures route to Status; clean completion stays on Output with the output-folder and details actions. Show unprocessed files separately on cancellation. [Message definitions](../app/workers/events.py) · [Worker examples](../tests/test_pool_manager.py)

## 5. Author choices to carry into the GUI

- **Launch:** Default is a separate byte-preserving copy with the same format, Skip and one worker. Multi-core remains experimental. Never alter the source. Read the [preset store](../app/config/presets.py) for labels and values instead of copying strings into the UI. The current conversion presets are `Pic for web` (WebP 80), `High compression` (AVIF 45), `Moderate compression` (WebP 70). Presets leave destination, conflicts and worker count alone.
- **Naming:** Keep the shared pattern and picker. Fields the backend cannot read, including ratings, colour labels, categories and frame data, show `unknown` with a warning. Keep numbering per folder from 001 past 999. Show subfolders before the main folder. [Planner](../app/core/planner.py) · [Naming tests](../tests/test_naming.py)
- **Input:** Support Pillow-readable photos and HEIC/HEIF via pillow-heif. No RAW, JPEG XL or JPEG XR in v1. SVG and CDR are excluded. The optional FFmpeg thumbnail fallback is deferred. Conversion from the Pillow bridge currently uses an 8-bit intermediate.
- **Output:** JPEG, PNG, WebP and AVIF. Balanced 75 remains provisional. PNG uses its own effort control. WebP quality now uses the verified stream option. AVIF 100 uses CPU and compares decoded 8-bit RGB/RGBA before publishing. The opt-in hardware lossless test must not become a startup action or a default CI test.
- **Fidelity:** Normalize orientation on conversion, keep rename-only copies intact. The three EXIF targets are Make, Model and DateTimeOriginal. Generated fixtures retained all three in JPEG, PNG and WebP; AVIF dropped all three. Verify the release corpus before making UI preservation claims. Treat other tags as unsupported. [Metadata evidence](end_to_end_checks.md#metadata-by-format)
- **Warnings:** Creation-time failure after verification is a converted file with a warning in the log and Status. Preserve verified outputs on cancellation. Never delete temporary files by pattern. The journal owns recovery.
- **Appearance:** Use the complete palettes and preferences in [appearance](../app/config/appearance.py). Theme: System, Light, Dark. Accent: Terracotta, Blue, Indigo, Teal. Motion: Follow system, On, Reduced. TextSize: Standard, Large. Check contrast, keyboard order, large text and reduced motion in both themes. Check [closed decisions](logs/closed_tickets.md) before changing colours, preset management or token names.

## 6. Verification and outstanding evidence

As of `ec27ffd`, **164 tests passed on each of Python 3.11.18 and 3.14.2**, zero failures and skips. The previous HEIF checkpoint had 161 per version. These are backend results from the prior run. Rerun sequentially to avoid competing hardware sessions.

```powershell
.venv/test311/Scripts/python.exe -m pytest -q -rs --tb=short
.venv/Scripts/python.exe -m pytest -q -rs --tb=short
```

1. Start with [controller parity and cancellation](../tests/test_controller.py). Use a disposable nested batch with a late collision. Check the visible preview, Dry run, final names, source hashes and the review-again path under Skip, Rename and Ask.
2. Use the [end-to-end run record](end_to_end_checks.md) for both interpreters. Verify the creation-time warning, active cancellation, restart, stale temporary ownership, rotated portraits, large imports, failed previews and console display. Leave GUI rows pending until actually observed. Keep fixtures and private photos out of the repository.
3. Keep the [open tickets](logs/open_tickets.md) visible. A mocked 1 MiB capacity missed a 2,168,024-byte PNG from a 749,298-byte JPEG. The author wants a real constrained-volume trial before choosing a margin. Do not fill a working drive. Photo quality still needs more diverse subjects. The [manual NVENC probe](../tests/manual/test_nvenc_lossless_manual.py) is for the target GPU later. Original HEIF fixtures and the release metadata matrix are outstanding.
4. Log changes and failures in [GUI](logs/gui.md), [core](logs/core.md), [workers](logs/workers.md), [config](logs/config.md) or [repo](logs/repo.md) in the same commit as the relevant change. Ask new author questions in chat and [comms.md](../comms.md) in the same turn. Archive answered decisions and keep remaining follow-ups linked. Report the branch, changes, counts, checks that could not run and any review blockers. Wait for publication and merge approval.

**Definition of a useful first GUI review:** The author can import photos, see the planned output and resolve a collision, then cancel or finish a real batch without the interface freezing. Show that final paths match reviewed rows, warnings reach the correct file, and the source bytes are unchanged. Record what was actually exercised before moving to packaging.
