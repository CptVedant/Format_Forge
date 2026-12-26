# FormatForge end-to-end checks

Run these checks in an isolated Windows test environment once the GUI, controller and conversion workers are connected. Use a fresh copy of the fixtures for each run. Keep all files, including junction targets, inside the test workspace.

| Check | Python 3.11 | Python 3.14 | Tracking |
| --- | --- | --- | --- |
| [Output names](#output-names) | Pending | Pending | [FR-72 ticket](logs/open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion) |
| [Creation-time warning](#creation-time-warning) | Pending | Pending | [SO-3 follow-up](logs/open_tickets.md#2026-12-05--check-the-creation-time-warning-in-a-real-batch) |
| [Crash recovery](#crash-recovery) | Pending | Pending | [SO-4](logs/closed_tickets.md#2026-12-26--temporary-output-ownership-so-4) |
| [Photo orientation](#photo-orientation) | Pending | Pending | [SO-5](logs/closed_tickets.md#2026-12-26--rotated-output-dimensions-so-5) |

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

## Crash recovery

Backend evidence (2026-12-26): tests/test_output_check.py verified intent before creation, a missing file after intent, an abruptly exited child process, retries and protection of active, replaced and unrelated files. Repeat the checks below through app startup.

- [ ] Verify the run log records the unique sibling path before the encoder creates `photo.<unique-id>.ffpart.jpg`. Simulate a crash between these events and confirm restart handles the missing file.
- [ ] Interrupt a test run after temporary output appears. Mark that output abandoned in the test run log. Restart and verify cleanup removes only that abandoned file.
- [ ] Confirm active files, unrelated files with matching suffixes, final outputs and paths redirected outside the destination survive cleanup. Repeat recovery to check it is safe to retry.

## Photo orientation

Backend evidence (2026-12-26): tests/test_encoder.py checked all eight EXIF values and rotation before resizing. A separate 4032 × 3024 JPEG with a 90° tag produced 3024 × 4032 WebP and AVIF files with correct corner colours and no rotation tag.

- [ ] Use asymmetric images with marked corners and EXIF rotations of 90°, 180° and 270°. Include an unrotated control.
- [ ] Convert to WebP and AVIF. Check that a 4032 × 3024 source rotated 90° displays and reports 3024 × 4032. Confirm the output has no rotation tag and the corners are correct.
- [ ] Repeat with resizing. Check that sizing uses displayed dimensions and that reopening the image applies no second rotation. Compare rename-only copies byte for byte with their sources.

## Metadata by format

FR-15 and FR-100. On 2026-12-26 the installed FFmpeg build received `-map_metadata 0` for a generated JPEG with EXIF Make and Orientation 6. The decoder reopened all four outputs. Repeat with the release corpus and record each additional tag by source and destination format.

| Converted output | EXIF Make | Orientation | Displayed dimensions |
| --- | --- | --- | --- |
| JPEG | Dropped | Cleared | Correct |
| PNG | Preserved | Cleared | Correct |
| WebP | Dropped | Cleared | Correct |
| AVIF | Dropped | Cleared | Correct |

## Run record

Add one row per check and interpreter. Save the preview, Dry run rows, final paths, policy choices, hashes and warning evidence with the run. Link failures to the relevant ticket and update the table above.

| Date | Commit | Python version | Check and policy | Result | Evidence or ticket |
| --- | --- | --- | --- | --- | --- |
