# FormatForge end-to-end checks

Run these checks in an isolated Windows test environment once the GUI, controller and conversion workers are connected. Use a fresh copy of the fixtures for each run. Keep all files, including junction targets, inside the test workspace.

| Check | Python 3.11 | Python 3.14 | Tracking |
| --- | --- | --- | --- |
| [Output names](#output-names) | Pending | Pending | [FR-72 ticket](logs/open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion) |
| [Creation-time warning](#creation-time-warning) | Pending | Pending | [SO-3 follow-up](logs/open_tickets.md#2026-12-05--check-the-creation-time-warning-in-a-real-batch) |

## Output names

FR-19, FR-35, FR-40, FR-70 through FR-72, FR-80 and FR-81. [Planner test results](logs/closed_tickets.md#2026-12-26--block-4-planner-checks)

- [ ] Prepare root files, two nested folders, repeated stems, missing ratings and 1,000 images in one folder. Include an existing output and a case-only conflict. Save source hashes and the initial destination contents.
- [ ] Restore the same destination snapshot before each policy. Use the same batch and settings for preview, Dry run and conversion. Check both rename-only and conversion modes.
- [ ] Compare live preview with the first Dry run row. Confirm preview and Dry run create no files or folders. Check that subfolders appear before root files.
- [ ] Check numbering from 001 per folder through 999 and 1000. Verify missing ratings render as `unknown` and flag the row. Confirm rename-only keeps original extensions and conversion uses the chosen format.
- [ ] Compare every final relative path with the resolved Dry run row. **Skip** preserves existing bytes. **Rename** uses the planned suffix. **Ask** waits for a choice. Record that choice before comparing paths.
- [ ] Introduce a collision after planning. Confirm the existing file stays intact. In a separate run, redirect a planned subfolder through a junction to an empty test directory outside the output root. Confirm that directory stays empty.
- [ ] Recheck source hashes and reconcile Status totals with files on disk.

## Creation-time warning

FR-20 and [SO-3 decision](logs/closed_tickets.md#2026-12-05--creation-time-failure-policy-so-3)

- [ ] Convert at least two images. Force only the first creation-time write to fail after output verification.
- [ ] Confirm the first image stays intact and the next file converts. For two otherwise successful inputs, expect two converted and zero failed.
- [ ] Compare the log and Status tab. Both must identify the same file and creation-time warning.

## Run record

Add one row per check and interpreter. Save the preview, Dry run rows, final paths, policy choices, hashes and warning evidence with the run. Link failures to the relevant ticket and update the table above.

| Date | Commit | Python version | Check and policy | Result | Evidence or ticket |
| --- | --- | --- | --- | --- | --- |
