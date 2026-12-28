# FormatForge end-to-end checks

## Disk full verification

2026-12-28. FR-37 passed for the warning and runtime error report. Author screenshots on Windows show F: with 11,902,976 and 4,276,224 bytes free against a 40,167,604-byte estimate. Both prompts offered a choice to continue. The WebP batch accounted for all 13 files with 9 converted, 4 failed, 0 skipped and 0 unprocessed. Each failure advised freeing space and retrying. FFmpeg reported no space left on device on the final CPU retry. The screenshots cover the continue path. Abort, temporary file cleanup and estimate accuracy across formats remain unverified.


## Windows ZIP verification - 2026-12-28

Reviewed the unchanged 20,806,059-byte candidate identified below. SHA-256 matched the sidecar and CRC passed for 1,047 entries. All 32 executable, extension, DLL and font files matched build/main.dist byte for byte. No HEIC/HEIF or x265/de265 paths, HEIF decoder strings in the binaries or HEIF modules in the Nuitka report were found.

The picker filters JPEG (.jpg, .jpeg, .jpe, .jfif), PNG, GIF, BMP, TIFF (.tif, .tiff), WebP and AVIF. Drops pass paths to the same content scanner. The drop event itself can return copy before unsupported inputs are filtered. Input and About source and the packaged README, setup guide and release notes disclose the exclusion. Verification used withdrawn windows and simulated inputs, not live Explorer.

Focused pytest (test_file_ops plus test_import_routes) passed 19 on Python 3.11.18. Python 3.14.2 passed 18 with one Tk startup skip, repeated on retry. Both import routes then passed in separate interpreters. No application changes or full-suite rerun in this audit.

The packaged inventory, MIT LICENSE and NOTICE match the checkout. Nuitka lists CustomTkinter 6.0.0, darkdetect 0.8.0, packaging 26.4, Pillow 13.0.0 and tkinterdnd2 0.7.0. All match the inventory and have licence files. Native runtime, TkDND, Pillow extensions and fonts map to [listed sources and terms](components.md). No unexpected standalone component found. Static library provenance cannot be fully established from filenames. No separate Tcl, libffi or OpenSSL notice file was found in licenses/. Verify applicable notices, shapes font coverage and VC runtime rights with the independent reviewer.


## Decoder-only HEIF trial

2026-12-27. Option 3 was tested in build/option3 on a copy of the source. The author subsequently chose Option 2. Neither HEIF plugin ships in v1.

- [pi-heif 1.4.0](https://pypi.org/project/pi-heif/1.4.0/) Windows x64 wheels verified against PyPI SHA-256. CPython 3.11 digest 9b568e747e31dfc4ca09d5464e8d9475eb5958bf5289767c38280920f6454ba0 and 3.14 digest 743b971b9c0d35be8435702443596e3e9280084e68fc8d5c4de4b31fb12a1417.
- Switched the isolated Pillow registration to pi_heif. Generated test inputs separately with the existing encoder because pi-heif only decodes. The adapted suite passed 179 on Python 3.14.2 and 178 on 3.11.18 with one Tk skip. The skipped drop case passed alone. Covered scanning, preview, copy, conversion, camera fields and invalid HEIC.
- Nuitka standalone trial contained _pi_heif and no x265 or _pillow_heif files. Offline TkDND and HEIC startup passed. CPU and GPU codec checks passed with bitmap inputs. Those checks alone cannot detect HEIC edge errors.
- On Python 3.14 compare RGB and RGBA at 100 x 74, 101 x 75 and 512 x 512 with orientations 1, 3, 6 and 8. Use an orange field (203,79,11), a blue rectangle (0,87,195) from (0,0) to (32,54) exclusive and alpha 128 inside the RGBA rectangle. Save HEIF with Pillow, then compare the same files in separate decoder processes after ImageOps.exif_transpose. 18 of 24 matched. All six rotated odd-size files differed. For orientation 6 RGB, 57 pixels changed on the top and right borders. Pixel (0,0) changed from (203,78,11) to (35,121,230). Separate ICC fixtures retained profile bytes and alpha with both trial interpreters.
- Wheel notices declare LGPLv3 and reference libheif 1.18.1 and libde265 1.0.15. Both runtime probes reported [libheif 1.23.0](https://github.com/strukturag/libheif/releases/tag/v1.23.0) and [libde265 1.1.1](https://github.com/strukturag/libde265/releases/tag/v1.1.1). Verify exact matching sources, build options and notices before adoption.

## Windows release candidate

2026-12-27 · release/1.0.0 based on merge 1e70956 · Windows x64 · Nuitka 4.4.4

| Check | Result |
| --- | --- |
| Source regression | 181 passed on Python 3.11.18 and 181 on 3.14.2. Two concurrent Tk skips cleared on a separate full run. |
| Local ZIP | FormatForge-1.0.0-win64.zip, 20,806,059 bytes. All 1,047 archive entries passed CRC and the SHA-256 sidecar matched. No FFmpeg, FFprobe or settings.json found. |
| V1 inputs | Folder and individual scans accepted all seven generated formats. HEIC bytes under .HEIC, .heif and .jpg were rejected. No HEIF plugin, libde265 or x265 files in the ZIP. See [inventory](components.md). |
| Extraction | Temporary path with spaces. Setup scripts, README, notices, release notes, guide and component inventory matched their sources. |
| Offline startup | Removed Python environment variables and limited PATH to System32. The extracted --self-test returned 0 with TkDND registration and generated PNG preview. |
| Encoders | Restored the FFmpeg directory on PATH. Both --check-codecs and --check-codecs --gpu exited 0 for JPEG, PNG, WebP and AVIF. Each output reopened at 512 x 512. Hardware checks used OpenCL and AV1 NVENC with software retry disabled. |
| Setup | Disposable LocalAppData and simulated user PATH. Rejected tampered archive and modified record. Verified 9.0.2 installation, repeat install and removal with a later unrelated PATH entry preserved. |

SHA-256 `cfe928b17114e5e412db7affc0e5fc6dd08d53ac855f260b7b4a1eaa7477d7c7`

Clean Windows 10 and 11 account checks remain in [Windows acceptance](windows_setup.md).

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

### Photo corpus

#### Tagged phone JPEGs

Six realme 9 5G Speed Edition originals from New folder.zip, ordered by filename. FormatForge Encoder.encode_to_temp used fresh Settings for each format (quality 75, compression effort 6). All 24 conversions succeeded. ExifTool 13.71 compared 30 CSV rows. K means an exact match and M means missing from the output. Tag order is Make / Model / DateTimeOriginal / Orientation. All sources contained all four tags with normal orientation and no GPS coordinates. Rotated phone coverage remains open.

| Source | WebP | JPEG | PNG | AVIF |
|---|---|---|---|---|
| Phone 1 | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| Phone 2 | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| Phone 3 | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| Phone 4 | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| Phone 5 | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| Phone 6 | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |


#### Phone ZIP follow-up

2026-12-28. All 23 JPEGs converted with the same default encoder settings. ExifTool 13.71 read 115 files. GPSLatitude was also absent throughout. IDs follow archive order. M means missing for Make / Model / DateTimeOriginal / Orientation. All four fields were absent from every source.

| Source | WebP | JPEG | PNG | AVIF |
|---|---|---|---|---|
| Z01.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z02.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z03.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z04.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z05.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z06.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z07.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z08.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z09.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z10.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z11.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z12.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z13.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z14.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z15.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z16.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z17.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z18.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z19.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z20.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z21.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z22.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| Z23.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |

#### Clipboard and camera samples


FormatForge Encoder.encode_to_temp with fresh Settings per format (quality 75, effort 6). ExifTool 13.71 read 34 sources and 136 successful outputs with -Make -Model -DateTimeOriginal -Orientation -csv. Files and CSV stayed outside Git. S01 through S27 follow attachment order. All four tags were absent in those clipboard JPEGs. The [Canon 40D and Nikon GPS DSCN0010](https://github.com/ianare/exif-samples/tree/master/jpg) supplied camera fields. The edited JPEG and PNG, WebP and AVIF inputs were re-saved Nikon derivatives with EXIF. [Portrait 6](https://github.com/recurser/exif-orientation-examples/blob/master/Portrait_6.jpg) supplied rotation. Original rotated phone coverage remains open.

Cells follow Make / Model / DateTimeOriginal / Orientation. K means kept exactly, M means missing from output, C means changed or added. Only Canon, Nikon and the four derivatives had the first three fields. Those sources except the AVIF derivative had normal orientation. Portrait 6 had 90 degrees clockwise. Tag removal alone cannot establish pixel orientation.

| Source | WebP | JPEG | PNG | AVIF |
|---|---|---|---|---|
| avif.avif | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| canon_sample.jpg | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| edited.jpg | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| nikon_sample.jpg | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| png.png | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |
| rot_sample.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S01.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S02.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S03.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S04.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S05.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S06.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S07.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S08.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S09.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S10.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S11.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S12.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S13.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S14.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S15.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S16.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S17.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S18.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S19.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S20.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S21.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S22.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S23.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S24.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S25.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S26.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| S27.jpg | M/M/M/M | M/M/M/M | M/M/M/M | M/M/M/M |
| webp.webp | K/K/K/M | K/K/K/M | K/K/K/M | M/M/M/M |

| Input | Metadata checks |
| --- | --- |
| HEIC and HEIF | Not supported in v1. See the [archived decoder trial](#decoder-only-heif-trial). |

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

## 2026-12-29 Windows manual follow-up

The author reported successful GUI checks on Python 3.11 and 3.14. The 17-file batch included nine root PNGs and two folders with six and two JPEGs. Original and WebP names matched the reported previews. Missing ratings produced unknown and numbering restarted per folder. WebP quality 75 with four workers converted 17. Skip skipped 17, Rename converted 17 with _1 suffixes and Ask converted three root PNGs with _2 suffixes and skipped 14. No failures or unprocessed files in these runs.

The author repeated cancellation at the low-space warning and confirmed no new files or folders. The separate temporary-file search returned no matches. The GPS sample lost location in JPEG, PNG, WebP and AVIF according to the session report. Rotation and the 1,000-image run were deferred. Clean Windows and independent licensing checks remain open.

## Windows 11 test ZIP

The author confirmed installation and a folder drop on clean Windows 11. Windows 10, individual file drops and independent licensing review remain pending. Keep the ZIP local.

2026-12-29. FormatForge-1.0.0-win64.zip from windows-test-8cc31dd passed local CRC and extracted self-test checks. Only README.md changed across 1,047 entries compared with the previous candidate. SHA-256 d54b4758f0d7874fb8eaa351019a44b3a71b0b5b4ecbb4bbc72fbb56573b967a.
