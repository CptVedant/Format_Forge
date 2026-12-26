# Core change log

## 2026-12-26 18:30 — feat/scanning-output-planning — record integration checks and encoder questions
- Files: docs/logs/open_tickets.md, comms.md
- What changed: Recorded the preview, Dry run and worker comparison plan from 5c0e380. Added the two questions raised at the Block 5 handoff to [open tickets](open_tickets.md).
- Why: FR-72 needs end-to-end verification. SO-4 and SO-5 need author decisions on crash cleanup and orientation.
- Tests: Documentation only. GUI and worker verification remains pending.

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
