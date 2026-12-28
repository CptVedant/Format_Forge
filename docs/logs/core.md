# Core change log

## 2026-12-27 - release/1.0.0 - Option 2

Removed HEIF registration from app/core/__init__.py and the dependency from requirements.txt. app/core/file_ops.py checks seven Pillow decoders and excludes HEIF suffixes. tests/test_file_ops.py covers misleading content and excluded inputs. An outdated literal assertion failed after switching to PNG. The test now compares the original bytes. Real HEIC data disguised as JPEG was rejected. Python 3.11.18 and 3.14.2 each passed 181 tests. [Evidence](../end_to_end_checks.md#windows-release-candidate). [Future HEIF](open_tickets.md#future-heif).


## 2026-12-27 - release/1.0.0 - decoder investigation

Session close. Isolated trial under build/option3 only. Added results to docs/end_to_end_checks.md, docs/logs/open_tickets.md and comms.md. Python 3.14.2 passed 179, 3.11.18 passed 178 with a Tk skip that passed separately. Standalone smoke checks passed. [Open colour and version discrepancies](open_tickets.md#future-heif) prevent recommending this wheel.

## 2026-12-27 - build/windows-package - FFmpeg console session close
- app/core/external/ffmpeg_runner.py and app/core/encoder.py report filename, codec, device, child PID, exit outcome and verification. In-process PNG identifies the app PID. CPU retries have separate process entries.
- tests/test_ffmpeg_runner.py covers both exit outcomes, cancellation and timeout. Initial cancellation mock exposed a duplicate kill attempt, corrected by checking returncode. Interim Tk skips cleared on rerun. Python 3.11.18 and 3.14.2 each passed 179 tests. Real av1_nvenc PID 5828 exited 0 and the AVIF verified. Visual review pending.

## 2026-12-27 - build/windows-package - GPU assistance for JPEG, PNG and WebP
- app/core/gpu_pixels.py, encoder.py, controller.py and app/workers/pool_manager.py add a Windows OpenCL probe independent of NVENC. JPEG uses compositing and colour conversion, WebP uses chroma conversion or lossless packing, PNG uses Paeth prediction. CPU completes compression. Cap concurrent GPU preparations at two for buffer usage. Fall back for sources above 32 MP, unsupported modes or failed verification. tests/test_gpu_pixels.py covers real device outputs, concurrent jobs, opt-out, retry and cancellation.
- Python 3.11.18 and 3.14.2 each passed 175 tests, including RTX 5060 Laptop GPU checks with CPU retry blocked. The first WebP probe expected 81 instead of rounded 82 for red luma. Corrected the fixture. One intermediate 3.14 Tk initialization skip cleared on rerun. Other GPU vendors and throughput remain unverified.

## 2026-12-27 - build/windows-package - FormatForge 1.0 interface review
- Updated app/core/controller.py to expose the optional NVIDIA model in startup status and pass the requested device preference to the worker pool. Existing callers retain automatic acceleration. Verified CPU lock without GPU and at AVIF quality 100, then encoded AVIF with libsvtav1 and av1_nvenc on an RTX 5060 Laptop GPU.
- Python 3.11.18 and 3.14.2 each passed all 168 pytest tests. A separate 3.14.2 withdrawn-window check passed across both themes and four accents at Large text, including console visibility, elastic scrolling, reduced motion and real CPU/GPU AVIF outputs. Corrected the temporary visibility assertion to inspect the ScrolledText frame.
- Follow up with visual review on Windows for native effects, scaling and layout before rebuilding the package.

## 2026-12-27 00:15 — feat/gui — expose naming fields and asynchronous review
- Files: app/core/controller.py and tests/test_gui.py. Keep registry access and refreshed directory scans behind the controller. Snapshot settings and decisions before submitting work.
- Checks: 166 passed per interpreter including review and conflict resolution. The first GUI construction failure and remaining manual checks are in [GUI](gui.md).

## 2026-12-26 23:49 — feat/heif-input — fix(core): preserve decoded AVIF pixels
- Files: app/core/controller.py, app/core/planner.py, app/core/encoder.py, tests/test_controller.py, tests/test_encoder.py, tests/manual/test_nvenc_lossless_manual.py, comms.md, docs/end_to_end_checks.md, docs/logs/closed_tickets.md, docs/logs/open_tickets.md, docs/logs/core.md
- What changed: Archived the author decisions from files_fix.zip. Compare collision file identity on reviewed plans and require reviewed rows with Ask answers. Use libaom RGB for AVIF 100 and compare decoded 8-bit RGB or RGBA before publishing. Use stream quality for WebP. Integrated an opt-in NVENC diagnostic through FfmpegRunner. The application never attempts experimental lossless hardware settings.
- Why: FR-13, FR-35, FR-37, FR-72, SO-1. The previous YUV-only test missed RGB rounding. The supplied sunset fixture exposed identical WebP bytes at five requested levels. [Measured results](../end_to_end_checks.md#photo-and-space-trial) include the fix, photo evidence and constrained-space simulation.
- Attempts: Native SVT preserved YUV but changed RGB. The first disk fixture used a nested destination and was correctly refused. Moved the output beside the source and repeated with mocked free space. No actual disk was filled.
- Tests: 164 passed on Python 3.11.18 and 164 on 3.14.2, no failures or skips. Hardware probe collected zero tests by default and one when enabled in collection-only mode. Verified colour, alpha, preset differences, late collisions, and the original photo hash.
- Follow-ups: [Open checks](open_tickets.md) include real constrained storage, GPU evidence, broader quality data, metadata and phone originals. [Author acceptance](closed_tickets.md#backend-acceptance-and-launch-behaviour) permits GUI work.

## 2026-12-26 23:32 — feat/heif-input — feat(core): decode HEIC and HEIF inputs
- Files: app/core/__init__.py, app/core/file_ops.py, app/core/encoder.py, app/core/output_check.py, app/core/external/ffmpeg_runner.py, tests/test_file_ops.py, requirements.txt, comms.md, docs/logs/core.md, docs/logs/closed_tickets.md, docs/logs/open_tickets.md, docs/end_to_end_checks.md
- What changed: Recorded the [author answer](closed_tickets.md#v1-input-formats-so-6) from comms_update_7.md. Registered pillow-heif before opening inputs. Pipe normalized primary-frame pixels to FFmpeg and read tags from the original. Use Pillow to verify rename-only HEIF copies. Exclude deferred and vector suffixes.
- Why: FR-07, FR-15, FR-56, FR-100, SO-5 and SO-6. HEIF grids may require a decoder outside FFmpeg. This path does not extract previews with FFmpeg.
- Tests: 161 passed on Python 3.11.18 and 161 on 3.14.2 with no skips. The first fixture passed an EXIF object that produced unrotated stored pixels. Serialized EXIF bytes enabled the intended container transform. Both suffixes passed rotation, thumbnail, rename-only and conversion checks. [Sample evidence](../end_to_end_checks.md#metadata-by-format) includes the AVIF metadata gap.
- Follow-ups: [Real fixtures, file picker and Nuitka](open_tickets.md#2026-12-26--validate-heic-and-heif-release-samples). The in-memory conversion path uses an 8-bit RGBA intermediate. Test high-bit-depth phone images separately.

## 2026-12-26 23:21 — feat/core-controller — fix(core): copy approved camera tags
- Files: app/core/encoder.py, app/core/exif_utils.py, app/core/output_check.py, tests/test_encoder.py, tests/test_exif_utils.py, comms.md, docs/end_to_end_checks.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/core.md
- What changed: Archived the [v1 scope](closed_tickets.md#v1-exif-scope) from comms_update_6.md. Read bounded ASCII Make, Model and DateTimeOriginal, using the EXIF subdirectory for capture time. Inserted metadata in the reserved JPEG, PNG and WebP without a second pixel encode. Passed explicit AVIF metadata arguments. Kept rename-only copying separate.
- Why: FR-15 and FR-100. The original generated JPEG lost Make in three outputs. Keep SO-5 displayed dimensions and clear orientation.
- Attempts: The first JPEG marker used escaped text and failed the Make assertion. Corrected the marker to binary bytes. The installed AVIF muxer dropped all three explicit tags. Documented the limitation as approved.
- Tests: 150 passed on Python 3.11.18 and 150 passed on 3.14.2, zero failures and zero skips. Manually reopened all four generated outputs. JPEG, PNG and WebP retained all three fields. All four displayed correctly. Checked missing fields and the partial camera record. See [sample evidence](../end_to_end_checks.md#metadata-by-format).
- Follow-ups: [Release corpus, UI and README](open_tickets.md#2026-12-26--confirm-metadata-on-the-release-corpus). Implementation attempted, disclosure and release evidence pending.

## 2026-12-26 20:38 — feat/core-controller — feat(core): coordinate conversion batches
- Files: app/core/controller.py, app/core/encoder.py, app/core/file_ops.py, app/core/planner.py, app/core/validator.py, tests/test_controller.py, docs/logs/core.md, docs/logs/open_tickets.md, docs/end_to_end_checks.md
- What changed: Added AppController startup, tool status, background file and folder import, thumbnail requests, transparency checks, preset application and queued preview. Cached existing directory names separately from reservations. Dry run and conversion refresh listings, apply per-source Ask decisions in the planner and reject a changed reviewed plan before dispatch.
- Why: Spec 6.1 through 6.7 and 13.4, FR-09, FR-22, FR-35, FR-37 through FR-42, FR-50, FR-52, FR-53, FR-58, FR-59, FR-63 and FR-72. Validate settings, source files, output containment and free space before writing. Use source bytes of non-skipped rows as a size estimate and require explicit confirmation if it exceeds free space.
- Tests: 24 controller cases passed. Preview, Dry run and real paths matched under Skip, Rename and Ask. Tested missing fields, numbering through 1000, an existing file blocking a nested folder, a late collision, a low-space retry, overlapping imports and cancellation before dispatch. Real startup detected NVENC and loaded defaults in 1.06 seconds. Python 3.11.18 and 3.14.2 each passed all 149 tests with zero failures and zero skips.
- Attempts: The first read-only specification query had a missing parenthesis. The corrected query returned the startup and conversion requirements. Probing now uses the five-second detection timeout.
- Follow-ups: [UI parity checklist](../end_to_end_checks.md#output-names) and [release fixtures](open_tickets.md). Stored source sizes only approximate compressed output sizes. Pass the displayed rows as expected when starting a reviewed batch. Wait for backend review before Block 8.

## 2026-12-26 20:08 — feat/workers-thumbnails — feat(workers): run batches and load thumbnails
- Files: app/core/encoder.py, app/core/external/ffmpeg_runner.py, app/core/output_check.py, app/core/thumbnails.py, tests/test_encoder.py, tests/test_output_check.py, tests/test_thumbnails.py, comms.md, docs/logs/closed_tickets.md, docs/logs/open_tickets.md, docs/logs/core.md, docs/end_to_end_checks.md
- What changed: Serialized destination checks and folder creation inside the journal. Added cancellation during copy and before publication, queued FFmpeg diagnostics and a separate two-thread Pillow loader with orientation-aware previews, duplicate suppression, in-memory cache and placeholders.
- Why: FR-35, FR-39, FR-40, FR-54, FR-56 and FR-91. The author [approved the SO-6 design](closed_tickets.md#2026-12-26--thumbnail-fallback-approach-so-6) and deferred FFmpeg extraction until the [input scope is known](closed_tickets.md#v1-input-formats-so-6). Removed the answered question from comms.md.
- Tests: Concurrent folder setup failed 15 of 90 attempts before the fix. The shared journal passed 90 reservations afterward. The first full Python 3.11 run reported 124 passes and one failed assertion expecting the output directory after pre-cancel. Corrected it to require no directory. A separate live cancellation check verifies cleanup after partial writes. Both full suites then passed all 125 tests. Thumbnail tests covered Unicode paths, EXIF, failure, cache invalidation, eviction and shutdown.
- Follow-ups: [End-to-end checks](../end_to_end_checks.md) remain pending the GUI. Release photo tuning, metadata and the deferred NVENC driver issue remain in [open tickets](open_tickets.md).

## 2026-12-26 19:44 — feat/core-encoding — feat(core): encode and verify image outputs
- Files: app/core/encoder.py, app/core/external/ffmpeg_runner.py, app/core/output_check.py, app/core/transparency.py, app/core/logging_setup.py, tests/test_encoder.py, tests/test_ffmpeg_runner.py, tests/test_output_check.py, tests/test_transparency.py, tests/test_logging_setup.py, docs/end_to_end_checks.md, docs/logs/core.md, docs/logs/repo.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md
- What changed: Added native quality mapping, real NVENC detection, CPU retry, JPEG backgrounds, AVIF masks, cancellation and rotating diagnostics. Log temporary ownership before creation, recover abandoned files, verify decoding and displayed size before publication and copy timestamps.
- Why: FR-09 through FR-15, FR-20, FR-34 through FR-36, FR-39, FR-40, FR-46, FR-47, FR-73 through FR-78 and FR-100. Applied [SO-4](closed_tickets.md#2026-12-26--temporary-output-ownership-so-4) and [SO-5](closed_tickets.md#2026-12-26--rotated-output-dimensions-so-5).
- Attempts: FFmpeg retained stale PNG rotation. Replaced only the eXIf chunk. The first journal test read the locked byte and failed on Windows. The test now reads after the lock. Initial GPU AVIF failed to reopen in Pillow until the colour stream used YUV 4:2:0. SVT could not emit a monochrome mask. A separate libaom mask with explicit colour space passed the rotated alpha test.
- Tests: 109 passed, zero failed and zero skipped on each of Python 3.11.18 and 3.14.2 using installed FFmpeg. Tested a real process crash, NVENC availability, forced CPU retry, invalid output, cancellation, all eight EXIF orientations and four output formats. Large asymmetric WebP and AVIF fixtures reopened correctly.
- Known issues / follow-ups: [Metadata matrix](../end_to_end_checks.md#metadata-by-format), [photo tuning and hardware lossless](open_tickets.md). No photo corpus in the repository. GUI and worker checks remain pending.

## 2026-12-26 19:15 — docs/block-5-decisions — docs(core): record output safety decisions
- Files: comms.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/core.md, docs/logs/repo.md, docs/end_to_end_checks.md
- What changed: [SO-4](closed_tickets.md#2026-12-26--temporary-output-ownership-so-4) requires logging the unique sibling path before creation and cleaning only logged abandoned files. [SO-5](closed_tickets.md#2026-12-26--rotated-output-dimensions-so-5) requires reading orientation before resizing, applying it to pixels, clearing the tag and reporting displayed dimensions.
- Why: Protect unrelated files during recovery and prevent double rotation during conversion.
- Tests: Compared the decisions with the author's comms_update_4.md and reviewed ticket links.
- Known issues / follow-ups: [Crash recovery](../end_to_end_checks.md#crash-recovery) and [orientation](../end_to_end_checks.md#photo-orientation) await implementation.

## 2026-12-26 18:54 — feat/scanning-output-planning — docs(repo): reconcile block 4 tickets
- Files: comms.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/core.md, docs/logs/repo.md
- What changed: Backfilled [SO-4](closed_tickets.md#2026-12-26--temporary-output-ownership-so-4) and [SO-5](closed_tickets.md#2026-12-26--rotated-output-dimensions-so-5) from chat. Archived the verified planner checks and retained the [integration checklist](open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion).
- Why: FR-72 requires verification after the GUI and workers connect. Both encoder proposals still need an author decision.
- Tests: Reviewed the existing test evidence and ticket history. Documentation only.
- Known issues / follow-ups: Record each answer here and move its ticket to the closed log.

## 2026-12-26 18:40 — feat/scanning-output-planning — test(core): cover decoder and scan boundaries
- Files: tests/test_ffmpeg_runner.py, tests/test_file_ops.py, docs/logs/core.md
- What changed: Added runner tests for invalid JSON, audio, movies and decode timeouts. Tested traversal of a long Unicode path with a read-only source using a stub decoder.
- Why: FR-07, FR-21 and FR-53 require reliable discovery and intact inputs.
- Tests: Python 3.11.18 and 3.14.2 each passed 71 tests with zero failures or skips.
- Known issues / follow-ups: [FR-72 integration check](open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion).

## 2026-12-26 18:30 — feat/scanning-output-planning — docs(repo): clarify question and change tracking
- Files: docs/logs/open_tickets.md, docs/logs/core.md, docs/logs/repo.md, AGENTS.md
- What changed: Recorded the preview, Dry run and worker comparison plan from 5c0e380. Added the two questions raised at the Block 5 handoff to [open tickets](open_tickets.md).
- Why: FR-72 needs end-to-end verification. SO-4 and SO-5 need author decisions on crash cleanup and orientation.
- Tests: Documentation only. GUI and worker verification remains pending.
- Known issues / follow-ups: [SO-4](closed_tickets.md#2026-12-26--temporary-output-ownership-so-4) and [SO-5](closed_tickets.md#2026-12-26--rotated-output-dimensions-so-5). Both were entered directly in the open log after the first response.

## 2026-12-26 18:21 — feat/scanning-output-planning — docs(core): record planner integration checks
- Files: docs/logs/open_tickets.md
- What changed: Added the preview, Dry run and conversion checklist in 5c0e380. This entry was backfilled during the handoff audit.
- Why: FR-72 requires agreement across all three consumers.
- Tests: Documentation only. The initial diff check ran before staging.
- Known issues / follow-ups: [Run after GUI and worker integration](open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion).

## 2026-12-26 18:10 — feat/scanning-output-planning — feat(core): scan images and plan output names
- Files: app/core/file_ops.py, app/core/external/ffmpeg_runner.py, app/core/planner.py, tests/test_file_ops.py, tests/test_planner.py
- What changed: Scan recursively with FFmpeg and preserve relative paths. Plan folder-local numbers, rename-only copies, conversion names, missing fields and Skip, Rename or Ask outcomes without writing files.
- Why: FR-07, FR-19, FR-35, FR-40 and FR-70 through FR-72 require consistent names and safe destinations across consumers.
- Tests: 66 passed on Python 3.11.18 and 66 on 3.14.2. The initial pipe check missed TIFF. Seekable input passed the TIFF regression and a seven-format scan.
- Known issues / follow-ups: Connect PlanRow to the GUI and workers in their blocks. Resolve Ask before writing and recheck containment at write time.

## 2026-12-05 — feat/exif-timestamps — feat(core): preserve output timestamps
- Files: app/core/timestamp.py, app/core/external/, tests/test_timestamp.py, tests/test_win_file_times.py, comms.md, docs/logs/closed_tickets.md, docs/logs/open_tickets.md
- What changed: Copy last-write and creation times independently. Return the logged warning messages to the worker for Status delivery.
- Why: FR-20 and SO-3 allow the verified image to count as converted when creation time cannot be copied.
- Tests: 51 passed on Python 3.11.18 and 51 passed on 3.14.2, including Unicode, long paths, two drives, read-only output and simulated permission failure.
- Known issues / follow-ups: Check batch counts, continued conversion and Status display when the worker and GUI are integrated.

## 2026-12-05 — feat/exif-timestamps — feat(core): read photo capture dates
- Files: app/core/exif_utils.py, tests/test_exif_utils.py, comms.md
- What changed: Read DateTimeOriginal from the EXIF subdirectory and use the source creation time for missing or malformed dates.
- Why: FR-17 requires a reliable capture date for naming.
- Tests: 44 passed on Python 3.11.18 and 44 passed on Python 3.14.2.
- Known issues / follow-ups: SO-3 awaits author input before timestamp copying.

## 2026-12-05 00:05 — feat/core-naming-validation — feat(core): add naming and validation
- Files: app/core/, app/config/config_manager.py, tests/test_naming.py, tests/test_validator.py, tests/test_config_manager.py
- What changed: Added Appendix B naming tokens, filename checks, missing-field reporting, input validation and saved-preset integration.
- Why: FR-13, FR-33, FR-38, FR-41, FR-42, FR-44, FR-59, FR-66, FR-70, FR-71, FR-74 and FR-75.
- Tests: 39 passed on Python 3.11.18 and 39 passed on Python 3.14.2.
- Known issues / follow-ups: The planner and metadata blocks supply the actual file-context values and per-folder sequences.
