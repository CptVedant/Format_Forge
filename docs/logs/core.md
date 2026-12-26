# Core change log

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
