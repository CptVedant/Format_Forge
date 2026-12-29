# FormatForge 1.0 - Handoff for Claude

28 December 2026. Local Windows x64 review candidate on release/1.0.0. Latest recorded local commit aee3fa7 follows merged PR #56. Disk and metadata evidence was added after that commit. Check git status before editing.

## What works

- Batch import, folder grouping, drag and drop, previews, naming templates, conflict review, presets and conversion status. The author inspected the redesigned interface. FFmpeg diagnostics show process IDs, encoder attempts, fallback and exit results.
- Optional GPU assistance covers JPEG, PNG, WebP and AVIF. The packaged CPU and GPU codec checks passed. WebP can use GPU preprocessing with CPU compression.
- Both Python 3.11.18 and 3.14.2 passed 181 tests in the release run. Intermittent Tk startup skips cleared on rerun.
- The author confirmed FR-37 low-space warnings on a constrained drive. The WebP batch accounted for all 13 files, with nine converted and four clear drive-full failures. Cancel and temporary-file cleanup were outside the screenshot evidence.

## Metadata results

FormatForge's encoder ran at default settings, quality 75 and compression effort 6. ExifTool 13.71 compared Make, Model, DateTimeOriginal and Orientation. The reports use separate batches and may include overlapping photos.

- First batch included 27 clipboard JPEGs without the four tags, two public camera JPEGs (Canon and Nikon), four re-saved Nikon derivatives (JPEG, PNG, WebP and AVIF) and a rotation fixture. All 136 conversions completed. The rotated fixture lost Orientation in all outputs. Displayed rotation still needs verification.
- The author set aside the first ZIP of 23 untagged JPEGs as inconclusive for retention. All 92 conversions succeeded.
- New folder.zip supplied six realme 9 5G Speed Edition JPEGs with all four fields. All 24 conversions succeeded. All sources had normal orientation and lacked coordinates.

| Output | Make, Model and DateTimeOriginal on six realme originals | Orientation tag |
| --- | --- | --- |
| WebP | All three unchanged on 6/6 | Missing on 6/6 |
| JPEG | All three unchanged on 6/6 | Missing on 6/6 |
| PNG | All three unchanged on 6/6 | Missing on 6/6 |
| AVIF | All three missing on 6/6 | Missing on 6/6 |

The six tagged Canon/Nikon samples and derivatives showed the same camera-field results. README.md and docs/end_to_end_checks.md now include the findings. Keep originals and CSV files outside Git. Original mode copies bytes unchanged.

## Packaging and decisions

The author chose MIT for FormatForge source and Option 2 for v1. Supported inputs are JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF. HEIC/HEIF is deferred to the author. The decoder-only trial produced edge colour differences in six rotated odd-size fixtures and inconsistent native library notices. FFmpeg thumbnail fallback remains deferred.

Local dist/FormatForge-1.0.0-win64.zip is 20,806,059 bytes with 1,047 entries. SHA-256 cfe928b17114e5e412db7affc0e5fc6dd08d53ac855f260b7b4a1eaa7477d7c7. CRC, checksum, extracted offline startup and codec checks passed. Archive inspection found no HEIF decoder components. FFmpeg is installed separately. The archive predates the latest README edits.

## Remaining work

- Author to record clean Windows installation, first launch and Explorer drops.
- Author and independent reviewer to review binary redistribution terms and notices, including Tcl, libffi, OpenSSL, shapes font, VC runtime and static dependencies. See NOTICE and docs/components.md.
- Verify displayed rotation with an original rotated phone photo, GPS retention with a consenting sample and live output naming coverage. Confirm per-format disclosures in the GUI.
- Reconcile the final documentation and notices with the ZIP, refresh its checksum after repackaging and repeat archive checks. Keep release files local pending recorded checks and author approval.

See comms.md, docs/end_to_end_checks.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md and docs/windows_setup.md for evidence and outstanding work.
