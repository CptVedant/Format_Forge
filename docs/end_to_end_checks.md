# FormatForge end-to-end checks

Run these checks in an isolated Windows test environment once the GUI is connected to the controller and conversion workers. Use a fresh copy of the fixtures for each run. Keep all files, including junction targets, inside the test workspace.

| Check | Python 3.11 | Python 3.14 | Tracking |
| --- | --- | --- | --- |
| [Output names](#output-names) | Partial | Partial | [FR-72 ticket](logs/open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion) |
| [Creation-time warning](#creation-time-warning) | Passed | Passed | [SO-3 follow-up](logs/closed_tickets.md#2026-12-05--check-the-creation-time-warning-in-a-real-batch) |
| [Crash recovery](#crash-recovery) | Partial | Partial | [SO-4](logs/closed_tickets.md#2026-12-26--temporary-output-ownership-so-4) |
| [Photo orientation](#photo-orientation) | Partial | Partial | [SO-5](logs/closed_tickets.md#2026-12-26--rotated-output-dimensions-so-5) |
| [Worker cancellation and parallel output](#worker-cancellation-and-parallel-output) | Partial | Partial | FR-30, FR-39, FR-90 |
| [Thumbnail review](#thumbnail-review) | Partial | Partial | FR-56, SO-6 |

## Output names

Backend evidence (2026-12-26): tests/test_controller.py compares the asynchronous preview, Dry run and real worker output for Skip, Rename and resolved Ask. Tests include missing ratings, nested paths, an existing target, a late collision that invalidates review and an actual run across 999 and 1000 with the first 998 rows skipped. Planning created no folders and started no FFmpeg process. tests/test_pool_manager.py separately protects a file introduced after worker dispatch. The table above tracks the remaining GUI checks.

FR-19, FR-35, FR-40, FR-70 through FR-72, FR-80 and FR-81. [Planner test results](logs/closed_tickets.md#2026-12-26--block-4-planner-checks)

- [ ] Prepare root files, two nested folders, repeated stems, missing ratings and 1,000 images in one folder. Include an existing output and a case-only conflict. Save source hashes and the initial destination contents.
- [ ] Restore the same destination snapshot before each policy. Use the same batch and settings for preview, Dry run and conversion. Check both rename-only and conversion modes.
- [ ] Compare live preview with the first Dry run row. Confirm preview and Dry run create no files or folders. Check that subfolders appear before root files.
- [ ] Check numbering from 001 per folder through 999 and 1000. Verify missing ratings render as `unknown` and flag the row. Confirm rename-only keeps original extensions and conversion uses the chosen format.
- [ ] Compare every final relative path with the resolved Dry run row. **Skip** preserves existing bytes. **Rename** uses the planned suffix. **Ask** waits for a choice. Record that choice before comparing paths.
- [ ] Introduce a collision after planning. Confirm the existing file stays intact. In a separate run, redirect a planned subfolder through a junction to an empty test directory outside the output root. Confirm that directory stays empty.
- [ ] Recheck source hashes and reconcile Status totals with files on disk.

## Creation-time warning

Backend evidence (2026-12-26): tests/test_pool_manager.py forced a creation-time failure only for the first of two files. Both converted. The log and first converted event contained the same warning, and the second event had no warning. The Status tab check passed on both interpreters. See the run record.

FR-20 and [SO-3 decision](logs/closed_tickets.md#2026-12-05--creation-time-failure-policy-so-3)

- [x] Convert at least two images. Force only the first creation-time write to fail after output verification.
- [x] Confirm the first image stays intact and the next file converts. For two otherwise successful inputs, expect two converted and zero failed.
- [x] Compare the log and Status tab. Both must identify the same file and creation-time warning.

## Crash recovery

2026-12-27 — Python 3.11.18 and 3.14.2. An isolated child exited mid-write.
The abandoned partial survived controller startup on both versions. The next
conversion to that destination removed it, preserved an unrelated lookalike
and published a valid image. A second recovery removed nothing. Startup-only
cleanup remains pending.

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

### Generated HEIC and HEIF inputs

SO-6, 2026-12-26. A generated HEVC primary image used 128 x 64 pixels, orientation 6, Make Test camera, Model Model B and DateTimeOriginal 2024:08:11 19:30:45. Both suffixes went through scanning, Pillow preview, byte-identical rename-only copying and conversion. The reopened HEIC trial gave the following results.

| Destination | Make | Model | DateTimeOriginal | Display and orientation |
| --- | --- | --- | --- | --- |
| JPEG | Test camera | Model B | 2024:08:11 19:30:45 | 64 x 128, cleared |
| PNG | Test camera | Model B | 2024:08:11 19:30:45 | 64 x 128, cleared |
| WebP | Test camera | Model B | 2024:08:11 19:30:45 | 64 x 128, cleared |
| AVIF | absent | absent | absent | 64 x 128, cleared |

[Release-corpus evidence](logs/open_tickets.md#2026-12-26--validate-heic-and-heif-release-samples) remains pending. Check a phone original with container rotation, a mirrored image, a grid and a missing-tag sample. Verify the standalone build includes the pillow-heif native binaries. Preview extraction via FFmpeg stays deferred.

### Generated JPEG input

FR-15 and FR-100. **Development evidence only.** Release-corpus validation remains [open](logs/open_tickets.md). Before the explicit copy pass, only PNG retained Make from the generated JPEG with Orientation 6. The initial test did not measure Model or DateTimeOriginal.

On 2026-12-26, tests/test_encoder.py used a 128 x 64 JPEG with Orientation 6. The encoder passed `-map_metadata 0` and applied the v1 copy attempt. Reopened values below are from the local build, not a format guarantee. A dash means the tag was absent.

| Output | Make | Model | DateTimeOriginal (EXIF sub-IFD) | Orientation | Display size |
| --- | --- | --- | --- | --- | --- |
| JPEG | Test camera | Model B | 2024:08:11 19:30:45 | Cleared | 64 x 128 |
| PNG | Test camera | Model B | 2024:08:11 19:30:45 | Cleared | 64 x 128 |
| WebP | Test camera | Model B | 2024:08:11 19:30:45 | Cleared | 64 x 128 |
| AVIF | - | - | - | Cleared | 64 x 128 |

JPEG, PNG and WebP use container metadata updates without a second image encode. The installed AVIF muxer dropped the three explicit FFmpeg metadata arguments. Keep the verified AVIF and disclose the limit. Rename-only copies retain the source bytes.

- [ ] Before publishing claims, repeat with the difficult-file corpus, including missing fields and rotated inputs. Record source and reopened values, build ID, encoder and file identifiers.
- [ ] Record the per-format limits in the UI and README. Mark other tags as unsupported for preservation. Link both disclosures and the corpus evidence before closing the ticket.

## Worker cancellation and parallel output

2026-12-27 — Withdrawn GUI on Python 3.11.18 and 3.14.2. Cancel during the
second PNG left one verified file and seven unprocessed, zero failures.
Immediate retry skipped one and converted seven. All eight planned names
matched, all decoded, and source and completed-file hashes were unchanged.
The author confirmed Explorer drops, naming and format defaults locally.

FR-30 to FR-33, FR-39, FR-84, FR-90 and Specification 13.3. Leave the default at one during these checks.

- [ ] Run the release corpus sequentially, then twice each at two and three workers. Repeat on NVENC at its session cap. Track CPU retries separately. Require matching FFmpeg decoded-stream hashes per image, successful verification and no missing outputs.
- [ ] Start a mixed batch with an existing file, a corrupt file and valid inputs. Check each final row, filename, reason, size and Status total. Inspect the raw FFmpeg console for the failed image.
- [ ] Cancel during an active conversion after the first file finishes. Confirm all child processes exit, the completed image survives, partial files are removed and the unprocessed count matches the remaining rows. Start another run immediately.
- [ ] Import a large folder during conversion. Confirm thumbnails stay responsive and the foreground can cancel without waiting for import to finish.

## Thumbnail review

FR-54, FR-56, [SO-6 scope](logs/open_tickets.md#2026-12-26--validate-heic-and-heif-release-samples).

- [ ] Import an EXIF portrait, a supported image with a misleading extension, a file Pillow cannot open and two folders with the same basename. Check the tile, filename, format and group for each.
- [ ] Verify that a failed preview shows the placeholder and leaves the conversion row available. Reimport after changing a file to check cache invalidation. Close the app and confirm no thumbnail artifacts were written.
- [ ] If a required v1 format needs FFmpeg, attach a fixture to SO-6 for author review.

## Run record

Add one row per check and interpreter. Save the preview, Dry run rows, final paths, policy choices, hashes and warning evidence with the run. Link failures to the relevant ticket and update the table above.

| Date | Commit | Python version | Check and policy | Result | Evidence or ticket |
| --- | --- | --- | --- | --- | --- |
| 2026-12-27 | feat/gui working tree | 3.11.18 | Creation-time warning, two PNG files | Passed | Withdrawn Tk batch, first write denied. Both decoded, two converted, zero failed. First Status warning matched the log. Second row clear. |
| 2026-12-27 | feat/gui working tree | 3.14.2 | Creation-time warning, two PNG files | Passed | Withdrawn Tk batch, first write denied. Both decoded, two converted, zero failed. First Status warning matched the log. Second row clear. |

## Source review

Python 3.11.18 and 3.14.2 each completed 179 tests successfully. A concurrent run also recorded an intermittent empty drop binding. Repeat runs passed. See [OD-18](logs/open_tickets.md#2026-12-27--od-18-file-drops).

On 2026-12-27 the author verified the defaults, file drops, naming, table appearance and FFmpeg console in the source application. The full checklist above also requires the remaining edge cases.

| Check | Evidence |
| --- | --- |
| Photo settings | 13 supplied photos informed the approved defaults. WebP 75, JPEG 85, AVIF 50 and PNG effort 6 supersede the provisional trial below. |
| RTX 5060 Laptop GPU | Actual AVIF output used av1_nvenc and forced CPU output used libsvtav1. A later AVIF run showed the same PID at launch and exit, code 0 and successful verification. |
| OpenCL | JPEG, PNG, lossy WebP and lossless WebP passed with retry blocked. Checks included orientation, transparency, odd dimensions, concurrent workers and exact PNG and lossless WebP fixture pixels. |
| Failure handling | Covered CPU retry, cancellation, timeout and process cleanup. See the [core log](logs/core.md) and the cancellation and recovery sections above. |
| Packaging | The earlier extracted build passed its local smoke test. Repeat on a new build using the [Windows checklist](windows_setup.md). |

## Photo and space trial

2026-12-26. One author-supplied backlit landscape JPEG, 1886 x 1415, 749,298 bytes. Measurements used a temporary copy, CPU conversion, verification and publication. The original SHA-256 was unchanged. No photo or derived image is tracked. Times are single local observations, not performance targets. PSNR compares reopened 8-bit RGB against the Pillow decode of the input. JPEG decoder differences also contribute to this metric.

| Setting | Bytes | Seconds | RGB PSNR dB |
| --- | ---: | ---: | ---: |
| JPEG 75 | 87,636 | 0.469 | 39.30 |
| WebP 70 | 62,990 | 0.768 | 39.54 |
| WebP 75 | 70,516 | 0.783 | 39.83 |
| WebP 80 | 93,032 | 0.772 | 40.54 |
| AVIF 45 | 54,284 | 0.871 | 40.51 |
| AVIF 75 | 216,814 | 0.917 | 44.77 |
| AVIF 100 CPU | 2,950,719 | 5.217 | exact |

Visual comparison at matching crop sizes: WebP 70 softened fine ripples, showed a horizontal step in the darkest area and reduced the smoothness of the sky. WebP 80 kept more shadow texture. AVIF 45 smoothed fine water detail but retained the silhouette. The clipped sun was present in the original. Keep the current settings provisionally. One image does not settle the release presets.

The old WebP quality option produced identical bytes at 45, 70, 75, 80 and 95. The stream option -q:v produced five distinct files. tests/test_encoder.py verifies distinct decoded pixels at 70, 75 and 80.

### Disk estimate (FR-37)

The controller estimated 749,298 bytes. With mocked free space of 512 KiB, the warning blocked dispatch before folder creation. With 1 MiB reported, both conversions started. Actual WebP 75 used 70,516 bytes and PNG used 2,168,024 bytes. PNG would exceed that reported capacity by 1,119,448 bytes. The output drive actually had sufficient space. This demonstrates a missed warning, not a real drive-full result.

- [ ] Repeat using a disposable small drive with measured free space. Check that a rejected warning creates nothing and insufficient space leaves no partial image. Record the result before selecting a margin.

### Manual NVENC lossless test

Use the isolated [hardware test](../tests/manual/test_nvenc_lossless_manual.py) on the GPU machine. Follow the PowerShell command in its header. It uses the application runner, an experimental encoder recipe and no CPU fallback. Keep the reported diagnostic or both RGB hashes. This tests hardware capability separately from the production CPU path.
