# FormatForge decisions and handoff

## 2026-12-29 - Windows test update

The author confirmed installation and a folder drop on clean Windows 11. Windows 10, individual file drops and independent licensing review remain pending. Keep the ZIP local. [Evidence](docs/end_to_end_checks.md#windows-11-test-zip)

## 2026-12-28 - FR-37 solved

Author confirmed the low-space warning and drive-full reporting. [Evidence](docs/end_to_end_checks.md#disk-full-verification).


## Windows ZIP verification - 2026-12-28

Update 12. The [archive audit](docs/end_to_end_checks.md#windows-zip-verification---2026-12-28) found no HEIF or standalone inventory mismatch. Static linkage and notice completeness remain unconfirmed, including Tcl, libffi, OpenSSL, shapes font and VC runtime terms. Keep this ZIP local until agent verification is complete and the author plus an independent reviewer record legal review. The author verified the 17-file naming batch and disk cancellation. Rotation and scale checks are deferred.


## 2026-12-27 - Option 2 approved in comms_update_11.md

HEIC and HEIF are outside v1. The author owns [future work](docs/logs/open_tickets.md#future-heif). SO-6 FFmpeg thumbnails remain deferred. See the [revised inventory](docs/components.md).

## Option 3 investigation - 2026-12-27

The isolated pi-heif 1.4.0 prototype removed x265 and kept HEIC import. Six rotated odd-size fixtures showed edge colour errors and the wheel notices refer to older libraries than runtime. [Evidence](docs/end_to_end_checks.md#decoder-only-heif-trial). Hold adoption. The existing local release and publication limits still apply.

## 2026-12-27 - Local review for Claude

PR #56 merged at 1e70956. The release/1.0.0 branch contains the Windows x64 release preparation. The author requested local files and notes only. No release tag, upload or publication is authorised.

- [OD-4](docs/logs/closed_tickets.md#od-4-application-licence) resolved in comms_update_9.md. MIT applies to FormatForge source. [Binary review](docs/logs/open_tickets.md#binary-distribution-review) remains open for the remaining components.
- Review dist/FormatForge-1.0.0-win64.zip and its .sha256 file. The older unversioned ZIP is obsolete. Read [setup](setup.md), [release notes](RELEASE_NOTES.md), [test evidence](docs/end_to_end_checks.md#windows-release-candidate) and [open checks](docs/logs/open_tickets.md).
- Proposed GitHub About description: Batch rename and convert photos on Windows with local processing, folder previews, conflict checks and optional GPU acceleration for JPEG, PNG, WebP and AVIF.
- Next review covers clean Windows accounts, metadata, naming and legal review. Keep the user-approved presets and process diagnostics.

## 2026-12-27 - Handoff to Claude
FormatForge 1.0 application development is complete for source review on `final_touches`. The author confirmed the updated interface and FFmpeg output. The next phase is Windows packaging and release preparation.

- The six tabs now support full-height importing and status review, readable themed tables, optional underscores between naming fields and a collapsible per-file console with process IDs and exit results.
- The approved defaults are WebP 75, JPEG 85, AVIF 50 and PNG effort 6. OpenCL assists JPEG, WebP and PNG. NVENC handles AVIF quality 1-99. CPU fallback and AVIF 100 remain available.
- [Verification record](docs/end_to_end_checks.md#source-review) and [resolved decisions](docs/logs/closed_tickets.md) cover this review. [Outstanding checks](docs/logs/open_tickets.md) include metadata, full naming coverage and standalone acceptance.

Windows 10 blank installer report moved to [open tickets](docs/logs/open_tickets.md).
