# FormatForge new decisions and questions

## 2026-12-26 — V1 input formats (SO-6 follow-up)
- Type: decision
- Where: System Specification 3.6, FR-56 and backend review question 3.
- Problem: Identify the required inputs and decide whether FFmpeg thumbnail extraction is necessary.
- Options: Use Pillow with pillow-heif for v1. Retain the placeholder when previews fail.
- Status: Answered by author in comms_update_7.md. [Input scope closed](docs/logs/closed_tickets.md#v1-input-formats-so-6). FFmpeg thumbnail extraction remains deferred. [Corpus, GUI filtering and packaging](docs/logs/open_tickets.md#2026-12-26--validate-heic-and-heif-release-samples) remain open.

## 2026-12-26 — Metadata preservation by format (FR-15, FR-100)

- Type: decision
- Where: Specification 11.4 and 13.2, [sample matrix](docs/end_to_end_checks.md#metadata-by-format).
- Problem: The initial fixture retained Make only in PNG. The explicit copy trial now retains all three tags in JPEG, PNG and WebP. AVIF dropped all three. Release-corpus validation is pending.
- Options: The author selected one bounded explicit copy attempt per format with documented limits.
- Status: Answered by author in comms_update_6.md. Target Make, Model and DateTimeOriginal for JPEG, PNG, WebP and AVIF. Keep SO-5 orientation handling. A format-specific failure does not block shipment. Test before making claims and state the measured limits in the UI and README. Treat other tags as unsupported for preservation.
- Tracking: [Decision](docs/logs/closed_tickets.md#v1-exif-scope) and [remaining implementation and evidence](docs/logs/open_tickets.md#2026-12-26--confirm-metadata-on-the-release-corpus). The release check stays open.

## 2026-12-26 — Backend review before Block 8

- Type: decision
- Where: [Session 5 build order, §7](docs/Session%205%20%28latest%29/Claude_AGENTS.md), [requirements](docs/Session%205%20%28latest%29/FormatForge_SRS_v2_0.docx), [system specification](docs/Session%205%20%28latest%29/FormatForge_System_Specification_v2_0.docx) and [controller issue #29](https://github.com/CptVedant/Format_Forge/issues/29).
- Problem: Decide whether the implemented backend reflects the intended Windows batch converter closely enough to start the desktop interface. The last backend block is available locally for review.
- Options: Accept the backend for GUI integration, request specific backend revisions, or require additional evidence for particular formats or workflows first.
- Status: Open for author review. This handoff records the evidence and the choices still outstanding. No approval to publish, merge or begin Block 8 is assumed.

### What you can evaluate today

**Review version:** PR #30 merged the Block 7 controller and metadata attempt. [Sample evidence](docs/end_to_end_checks.md#metadata-by-format) includes the subsequent HEIC trial.

**The backend can take real images from import through verified output.** You can review the names it plans, the files it writes, the original files it leaves intact, what happens on a partial failure, and the events it sends back. The desktop tabs, dialogs, buttons and installer are future work. The backend tests do not establish how the finished app looks or feels.

**Review history:** Blocks 1 through 7 are merged via PR #30 and its predecessors. The [controller](app/core/controller.py) and [controller tests](tests/test_controller.py) are now on main. The input scope update above follows that merge.

**Fastest review route:** Start with [the example batch](#example-batch), then compare [the decisions and trade-offs](#decisions-and-trade-offs) with [the remaining work](#remaining-work). The [review questions](#review-questions) at the end can serve as a meeting agenda.

**How to compare against the original brief**

| Requirement | Review the behavior here | Acceptance boundary |
| --- | --- | --- |
| FR-19, FR-35, FR-70 to FR-72 | [Planner](app/core/planner.py) and [controller](tests/test_controller.py) | Same relative paths, numbers and collision actions through the worker. Verify the displayed rows later. |
| FR-22, FR-37, FR-38, FR-40, FR-59 | [Validation](app/core/validator.py) and [preflight](app/core/controller.py) | Dry run stays read-only. Unsafe destinations block execution. Low space requires confirmation. |
| FR-34, FR-36, FR-78, SO-4 and SO-5 | [Output verification and ownership](app/core/output_check.py) | Only verified, correctly oriented files reach the final name. Recovery respects ownership. |
| FR-20, FR-39, FR-84, FR-88 to FR-91 | [Worker evidence](tests/test_pool_manager.py) and [messages](app/workers/events.py) | Check warnings, counts, cancellation and remaining files at the queue boundary. GUI routing still needs a human check. |
| FR-15, FR-100 | [Metadata evidence](docs/end_to_end_checks.md#metadata-by-format) | The sample has a known retention gap. Require a release-corpus result before promising tag preservation. |

### Delivery history

The [Git setup PR](https://github.com/CptVedant/Format_Forge/pull/8) established the feature-branch workflow. The counts below are cumulative suite sizes at each checkpoint, measured per interpreter. Do not add the rows together.

| Block and main implementation | What it contributed | Tests per interpreter | Review record |
| --- | --- | ---: | --- |
| 1 · [Configuration](app/config/presets.py) | Remember appearance and saved presets while giving every launch a safe starting point. | 19 | [PR #9](https://github.com/CptVedant/Format_Forge/pull/9) |
| 2 · [Naming and validation](app/core/validator.py) | Validate settings and naming tokens before a file operation. Flag missing values. | 39 | [PR #10](https://github.com/CptVedant/Format_Forge/pull/10) |
| 3 · [Dates and timestamps](app/core/timestamp.py) | Separate camera capture dates from creation and modification times on disk. | 51 | [PR #14](https://github.com/CptVedant/Format_Forge/pull/14) |
| 4 · [Import and planning](app/core/planner.py) | Discover decodable images, mirror folders and reserve names once per plan. | 66 | [PR #18](https://github.com/CptVedant/Format_Forge/pull/18) |
| 5 · [Encoding and verification](app/core/encoder.py) | Encode, reopen, verify and publish outputs. Recover abandoned temporary files. | 109 | [PR #23](https://github.com/CptVedant/Format_Forge/pull/23) |
| 6 · [Workers and thumbnails](app/workers/pool_manager.py) | Run bounded batches, report progress and cancel safely. Load previews separately. | 125 | [PR #28](https://github.com/CptVedant/Format_Forge/pull/28) |
| 7 · [Controller](app/core/controller.py) | Connect imports, settings, plans, preflight, conversion, cancellation and shutdown. | 149 | Local `68f3b3a` · [#29](https://github.com/CptVedant/Format_Forge/issues/29) |

The [repository log](docs/logs/repo.md) records branch handoffs and failed attempts. The [config](docs/logs/config.md), [core](docs/logs/core.md) and [workers](docs/logs/workers.md) logs explain why individual changes were made. The [closed log](docs/logs/closed_tickets.md) records the author's answers and verified results. The [open log](docs/logs/open_tickets.md) tracks the remaining parts of those decisions.

The [Session 5 exceptions](docs/Session%205%20%28latest%29/Claude_AGENTS.md) put external calls behind two helpers and use JSON for settings. Settings and logs prefer the application directory and fall back to the user profile when necessary. The [configuration tests](tests/test_config_manager.py) cover recovery from invalid saved values. The [preset tests](tests/test_presets.py) cover protected built-ins and duplicate names.

### Example batch

Suppose you select a folder containing `Trip/Day 1/IMG_17.jpg`, `Trip/Day 1/IMG_23.jpg` and `Trip/cover.jpg`. Select PNG and the pattern `{Number}-{Rating}`. Assume all three ratings are missing and the destination already contains `Day 1/001-unknown.png`.

| Source relative to Trip | Planned relative output with Skip | Why |
| --- | --- | --- |
| `Day 1/IMG_17.jpg` | `Day 1/001-unknown.png` | Skip preserves the existing file. The row still flags Rating. |
| `Day 1/IMG_23.jpg` | `Day 1/002-unknown.png` | The skipped row keeps its number. This image converts to PNG. |
| `cover.jpg` | `001-unknown.png` | Root files come last. Numbering starts again in the root. |

This is a worked example of the planning rules. **Rename** would reserve the next available suffix for the first row. **Ask** would wait for a Skip or Rename decision for that source. A missing value and an existing-file conflict can both be visible on the same row. No option authorizes a silent overwrite.

The [parity tests](tests/test_controller.py) compare the entire asynchronous preview plan, the refreshed Dry run and actual paths on disk. The GUI should render the first row for the live comparison and all rows for the table. It should pass the reviewed rows as `expected` on conversion so a later collision requires another review. The caller must supply those rows to enable that comparison. Publication still refuses to replace a file that arrives after dispatch.

### How the parts connect

1. **Start and load settings.** [AppController](app/core/controller.py) starts background work, sets up [rotating logs](app/core/logging_setup.py), loads [JSON configuration](app/config/config_manager.py), checks for FFmpeg and FFprobe and asks the encoder to produce a throwaway hardware frame. A missing tool gets installation guidance. An unavailable GPU selects CPU encoding. A working encoder listing alone is insufficient.
2. **Choose inputs.** [FileScanner](app/core/file_ops.py) uses the [FFmpeg runner](app/core/external/ffmpeg_runner.py) to probe and decode. It scans nested folders, avoids linked entries and deduplicates overlapping file and folder choices. The controller reports source sizes, actual pixel transparency and a suggested sibling output folder. It queues [thumbnails](app/core/thumbnails.py) independently of conversion. Selecting a destination does not create it.
3. **Configure the job.** [Defaults](app/config/defaults.py), [saved and built-in presets](app/config/presets.py), [appearance values](app/config/appearance.py) and [validation](app/core/validator.py) separate persistent preferences from batch choices. The controller applies a preset without changing worker count or collision policy. The batch and destination are separate inputs.
4. **Calculate names once per plan.** [Naming fields](app/core/naming.py) and [EXIF dates](app/core/exif_utils.py) feed the [planner](app/core/planner.py). It orders subfolders before root files, numbers each folder independently, identifies missing fields and reserves names case-insensitively against disk and other rows. Preview can reuse destination listings. Dry run refreshes them, writes nothing and launches no FFmpeg process.
5. **Check the batch before writing.** The controller checks settings, source existence, destination placement, path containment, unresolved Ask rows and available space. Its estimate sums source bytes for files that will run. A format change can make real output larger or smaller. Low space prompts for explicit confirmation. Required directories are created only after preflight passes.
6. **Dispatch work.** [ConversionTask](app/workers/task.py) snapshots each resolved row. [WorkerPool](app/workers/pool_manager.py) limits concurrent jobs, isolates individual failures and exposes [progress events and batch totals](app/workers/events.py) through queues. The controller prevents overlapping conversion runs. An individual failure can coexist with successful rows.
7. **Convert and verify.** [Encoder](app/core/encoder.py) builds the argument list. Only [FfmpegRunner](app/core/external/ffmpeg_runner.py) starts FFmpeg and FFprobe. [Transparency handling](app/core/transparency.py) inspects the pixels before JPEG compositing. [OutputJournal and OutputVerifier](app/core/output_check.py) reserve a sibling temporary file, check ownership, verify exit status and size, decode the output and compare dimensions before publishing it.
8. **Finish or stop.** [Timestamp copying](app/core/timestamp.py) runs after publication. Only the [Windows helper](app/core/external/win_file_times.py) sets creation time. The worker returns warnings, file sizes and separate converted, skipped, failed and unprocessed counts. Cancel stops batch-owned processes, checks large copies between chunks and checks again before publication. Shutdown waits for cleanup.

The next GUI should call the controller, poll the queues and render results. It should keep file access, validation, encoder calls and output naming in the backend. Preview and import return futures. Dry run refreshes directory information synchronously, so the GUI must schedule large refreshes off its event loop. The [layer rules](docs/Session%205%20%28latest%29/Claude_AGENTS.md) also require argument lists for subprocesses and offline operation without telemetry.

### Decisions and trade-offs

| Decision | Implemented behavior | What it means in practice |
| --- | --- | --- |
| Default job | `Default` and `Renaming batch picture` preserve the source format and write a separate copy. The default pattern is `{Filename}`, existing files default to Skip and worker count starts at one. | The first run can copy without recompression. A rename-only copy keeps its original encoded bytes and EXIF orientation. |
| Output choices | JPEG, PNG, WebP and AVIF. `Pic for web` uses WebP 80, `High compression` uses AVIF 45 and `Moderate compression` uses WebP 70. | Balanced starts at 75. PNG has a separate 0–9 effort scale. Representative-photo tuning is still open. Saved preset names cannot silently replace an existing choice. |
| Naming and missing data | `{Number}` starts at 001 and widens. A missing rating or other unavailable field becomes `unknown` and flags the row. Capture dates fall back to file creation time. | The field picker can expose more fields than the current backend extracts. A recognised token alone does not guarantee that the source supplies a value. |
| GPU and CPU | AVIF can use NVENC below quality 100. A failed hardware attempt gets one CPU retry. AVIF 100 uses CPU lossless. WebP 100 requests lossless explicitly. | The hardware indicator describes a successful probe. It cannot guarantee that every file or lossless mode will work. The GPU session cap defaults to three when hardware is active. |
| Temporary ownership, SO-4 | Record intent before exclusive creation of `photo.<unique-id>.ffpart.jpg` beside the target. Record identity and lock the journal. Recovery checks containment, ownership and abandonment before removing a file. | A matching suffix alone does not authorize cleanup. The journal recovers on the first reservation for the output root. Full application restart behavior still needs a GUI test. |
| Orientation, SO-5 | Read EXIF before resizing, transform converted pixels once, clear the rotation tag and verify displayed dimensions. | Portraits should reopen upright without a second rotation. This is distinct from copying camera and date metadata. |
| Timestamp warnings, SO-3 | A verified output stays converted when creation-time copying fails. The same warning reaches the log and worker event. | The batch continues. The forthcoming Status tab must display the warning without raising the failed count. |
| Thumbnails, SO-6 | Two Pillow threads, a bounded memory cache and a neutral placeholder. Failed previews keep the original eligible for conversion. | The optional FFmpeg frame fallback is approved in principle and deferred until a required format demonstrates the need. |

See [author decisions](docs/logs/closed_tickets.md) for the full preset, palette, orientation, timestamp, lossless and recovery records. The approved colours and appearance settings are defined in code. Their visual fidelity remains a GUI review item.

### What the tests actually establish

The last **code** run recorded in the [core log](docs/logs/core.md) passed **149 tests on each of Python 3.11.18 and 3.14.2**, with zero failures and zero skips. This includes 24 controller cases. A separate installed-tool check loaded defaults and reported GPU availability in 1.06 seconds on the development machine. GitHub listed no automated checks for PR #28. These are local results, not a CI or release certification.

| Question for the review | Evidence and its limits |
| --- | --- |
| Can a preview accidentally start a conversion? | [Controller tests](tests/test_controller.py) compared the filesystem before and after planning and blocked process launches. Preview and Dry run agreed. Scanning and startup are separate actions that do use the tools. |
| Does the user get the names they reviewed? | [Controller cases](tests/test_controller.py) exercised nested folders, missing ratings, all three collision policies, unresolved Ask, an output added after review and a blocked subfolder. The 1,000-row run skipped 998 existing targets and copied rows 999 and 1000 byte for byte. This tests numbering and dispatch, not 1,000 full re-encodes. |
| Does the app protect the originals? | [Planning](tests/test_planner.py), [output checks](tests/test_output_check.py) and [encoder tests](tests/test_encoder.py) cover traversal, junctions, late arrivals, empty or corrupt output, wrong dimensions and source preservation. A real child process exited mid-write. Recovery kept active, replaced and unrelated files and tolerated a second cleanup. |
| What happens on cancel or a broken file? | [Batch tests](tests/test_pool_manager.py) cancelled a live FFmpeg process after an earlier file completed. The completed output remained, partial work was removed, unfinished rows were counted and another batch started. A bad input did not stop the next valid file. [Controller tests](tests/test_controller.py) also cancelled preflight before any folder was created. |
| Is parallel mode ready to be the default? | [Parallel tests](tests/test_pool_manager.py) compared decoded MD5s for 1, 2, 3, 2 and 3 workers on four generated inputs across CPU and hardware runs. The generated fixtures matched. The full release corpus and UI responsiveness still need review. Sequential stays the launch default. |
| Are dimensions, alpha and dates correct? | [Encoder tests](tests/test_encoder.py) check all eight orientations and orientation before resizing. [Transparency tests](tests/test_transparency.py) check actual alpha, JPEG backgrounds and the AVIF mask. [Timestamp tests](tests/test_timestamp.py) and [worker tests](tests/test_pool_manager.py) cover a forced creation-time warning and continuation. Camera metadata is a separate question below. |
| Can users still convert an image without a preview? | [Thumbnail tests](tests/test_thumbnails.py) cover orientation, a misleading extension, placeholders, duplicate requests, invalidation, eviction and shutdown. The input list is settled. GUI tile checks remain pending. |

**Failures that changed the implementation**

- A pipe-based decode missed a TIFF. A seekable local file fixed the issue. [Scanner regression](tests/test_file_ops.py)
- PNG could retain the old EXIF orientation after its pixels had already rotated. The encoder clears the stale tag while preserving the encoded image data. A separate large portrait check reopened correctly in WebP and AVIF. [Orientation evidence](docs/end_to_end_checks.md#photo-orientation)
- A parallel run intermittently rejected valid Windows paths. Reproduction failed 15 times in 90 attempts. Workers now serialize folder setup and keep the actual conversion parallel. The 90-reservation regression passed. [Folder reservation tests](tests/test_output_check.py)
- The first AVIF hardware output had a decoder compatibility problem, and the original mask encoder could not supply the required single plane. The backend now uses a compatible hardware colour format and a separate monochrome mask. [Encoder history](docs/logs/core.md) · [Alpha tests](tests/test_transparency.py)

### Remaining work

All six [open tickets](docs/logs/open_tickets.md) are represented here. Each row gives a concrete condition for closing or revisiting it.

| Item | Already demonstrated | What would settle it |
| --- | --- | --- |
| Thumbnail fallback (SO-6) | Pillow and pillow-heif cover v1 previews. The neutral placeholder leaves the original eligible for conversion. | FFmpeg preview extraction remains deferred. [Real-file checks and packaging](docs/logs/open_tickets.md#2026-12-26--validate-heic-and-heif-release-samples) remain pending. |
| Output-name parity | The controller, planner and actual worker outputs agreed on tested batches. | In the GUI, compare the first visible preview, all Dry run rows and final paths for the same inputs and choices. Repeat on both interpreters. [Checklist](docs/end_to_end_checks.md#output-names) |
| Creation-time warning | A forced warning on the first of two images appeared in the converted event and the log. Both images counted as converted. | Show the same file-specific message in the Status tab and confirm the totals. [Checklist](docs/end_to_end_checks.md#creation-time-warning) |
| Metadata by format | The explicit trial retained Make, Model and DateTimeOriginal in JPEG, PNG and WebP. AVIF dropped all three. Orientation was cleared on all four. | [Sample evidence](docs/end_to_end_checks.md#metadata-by-format). Test the release corpus before the UI and README describe preservation. Format-specific drops are nonblocking. |
| NVENC AVIF lossless | A normal GPU encode worked. Hardware lossless failed on this machine. CPU lossless and retry were tested. | Resume the deferred driver investigation when appropriate. Verify the decoded samples before claiming hardware lossless. The suspected driver cause remains unconfirmed. |
| Photo quality | Native codec controls and explicit lossless paths were checked on generated samples. | Compare representative portraits, textures and low-light photos at the proposed settings. Record size, visual defects and speed. Confirm or revise Balanced 75 and the presets. |

**Additional integration and release boundaries**

- The [end-to-end run record](docs/end_to_end_checks.md#run-record) is ready for evidence. The GUI checks for crash recovery, displayed orientation, progress, cancellation, console output and thumbnail behavior remain pending. Check late collisions, active ownership and unexpected shutdown through the actual app.
- Disk estimation currently uses the source size. A small compressed source can expand significantly. Validate the warning on a constrained test drive and decide whether v1 needs a more conservative estimate for conversions.
- Rating, colour labels, categories and frame fields have a defined missing-value route. Review which fields should be populated from actual files at launch. The [planner context](app/core/planner.py) shows exactly which values the backend supplies.
- Block 8 covers widgets, tabs, main window and `main.py`. Block 9 covers installation, uninstallation, standalone packaging and release documentation. The [build order](docs/Session%205%20%28latest%29/Claude_AGENTS.md) places both after this review. The existing README and a working developer checkout do not demonstrate a clean-machine installation.

### How to reproduce the review

Use Windows, the project virtual environments and the installed FFmpeg and FFprobe build. In the repository root, record `git status -sb` and `git log -1 --oneline`. Run the suites **one at a time** so simultaneous GPU tests do not compete for the same session limit.

```powershell
.venv\test311\Scripts\python.exe -m pytest -q -rs --tb=short
.venv\Scripts\python.exe -m pytest -q -rs --tb=short
```

For a shorter walkthrough, run `.venv\Scripts\python.exe -m pytest -q tests/test_controller.py`. The tests generate isolated files. Review the [planner](tests/test_planner.py), [controller](tests/test_controller.py), [worker](tests/test_pool_manager.py) and [journal](tests/test_output_check.py) cases together to trace a row across layers. The recorded full-suite counts above come from the code checkpoint. This documentation review checked references and did not rerun conversion tests.

### Review questions

1. **Default experience:** Should launch still produce a separate, unchanged-format copy with Skip and one worker? Try explaining the difference between this and selecting a conversion preset to a first-time user.
2. **Naming and conflict handling:** Does the example batch match your expectation for nested folders, missing fields and skipped numbers? Is another Dry run acceptable when a reviewed output changes? The GUI needs to pass the reviewed plan and return Ask choices keyed by source.
3. **Fidelity:** The three v1 EXIF tags are settled. The [v1 input list](docs/logs/closed_tickets.md#v1-input-formats-so-6) is settled. Identify one real fixture for each requirement that the generated samples do not cover. This also determines whether to revisit SO-6.
4. **Warnings and recovery:** Are the low-space confirmation, nonfatal timestamp warnings, cancellation counts and ownership checks sufficient for your workflow? Verify that the interface makes the consequences clear before approving the release.
5. **Next step:** Record the backend review outcome and any corrections here. Keep publication and merge approval explicit. Begin the GUI only after author sign-off. A GUI handoff can proceed with documented release follow-ups if the author accepts those boundaries.

For each answer, record the date, decision, affected requirement and evidence. Move resolved decisions to the [closed log](docs/logs/closed_tickets.md), keep unfinished checks in the [open log](docs/logs/open_tickets.md) and update the affected module log in the same change. Only the author revises the SRS and System Specification.

See [the open ticket log](docs/logs/open_tickets.md) for ongoing items and [the closed ticket log](docs/logs/closed_tickets.md) for resolved items.
