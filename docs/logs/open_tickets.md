# FormatForge open implementation tickets

## Windows ZIP verification - 2026-12-28

Update 12. The [archive audit](../end_to_end_checks.md#windows-zip-verification---2026-12-28) found no HEIF or standalone inventory mismatch. Static linkage and notice completeness remain unconfirmed, including Tcl, libffi, OpenSSL, shapes font and VC runtime terms. Keep this ZIP local until agent verification is complete and the author plus an independent reviewer record legal review. The author verified the 17-file naming batch and disk cancellation. Rotation and scale checks are deferred.


## Future HEIF

Author-owned after v1. Preserve the [decoder trial](../end_to_end_checks.md#decoder-only-heif-trial). Revisit odd rotated edges, actual phone files, high bit depth, metadata and matching notices before restoring support. FFmpeg thumbnails remain deferred.

## Binary distribution review

- Source licence [OD-4](closed_tickets.md#od-4-application-licence) is resolved. The author requested local review only.
- Review the [remaining components](../components.md), native codecs, fonts and runtime notices before publication.
- [Local package checks](../end_to_end_checks.md#windows-release-candidate) passed. Complete clean-account acceptance, forced fallback checks and signing review before author approval for publication.

## 2026-12-27 — Windows review build
- Where: Spec 7, 8 and 13.7. [Windows acceptance](../windows_setup.md).
- Ensure the final clean-account checks include both Windows versions, Explorer drops, rejection of unsupported inputs, first-launch behavior and real user PATH preservation. The local smoke test uses a withdrawn Tk interpreter and generated PNG.
- See [binary distribution review](#binary-distribution-review).

## 2026-12-27 — OD-18 file drops
- During concurrent validation one native binding query returned empty. Repeat runs passed. Check startup and actual Explorer drops on the packaged build.
- Where: FR-52, FR-53 and FR-07. [Dependency approved](closed_tickets.md#od-18-windows-drop-dependency) in comms_update_8.md.
- [x] Block 8: Add tkinterdnd2 on Windows. Keep Add files and Add folder usable when native initialization fails. Show the empty drop zone and route picker and drop paths through the same controller import.
- [x] Verify individual files, recursive folder drops and unavailable-extension fallback. Compare counts and relative folder groups with picker import, including Main folder.
- [ ] Block 9: Verify tkinterdnd2 and its native libraries load in a clean Nuitka standalone installation. Exercise actual file and folder drops there.
- Status: Block 8 verified with simulated drop data and withdrawn Tk windows. The author confirmed installation and a folder drop on clean Windows 11. Windows 10, individual file drops and independent licensing review remain pending. Keep the ZIP local. [Test record](../end_to_end_checks.md#windows-11-test-zip)

## 2026-12-26 — Hardware AVIF lossless diagnostic
- SO-1. The author wants [CPU lossless](closed_tickets.md#cpu-lossless-avif-at-quality-100) now and [the opt-in GPU test](../../tests/manual/test_nvenc_lossless_manual.py) later. The original lossless attempt reported no capable device. The suspected driver cause remains unproven.
- Run on the intended RTX machine with the opt-in variable in the test header. Save command, FFmpeg and driver versions, exit and stderr or decoded RGB hashes. Keep CPU as the application route.

See [end-to-end checks](../end_to_end_checks.md) for the integration checklists and run record.


## 2026-12-26 — Verify names from preview through conversion
- Progress: [Planner checks passed](closed_tickets.md#2026-12-26--block-4-planner-checks). Controller preview, Dry run and worker outputs matched on disk under Skip, Rename and Ask. The reviewed-plan check rejected a late collision. Verify the displayed fields and actions in the GUI.
- When: Run when the GUI renders the controller plan (FR-19, FR-35, FR-40, FR-70 through FR-72, FR-81).
- GUI evidence: [First hidden-window review](gui.md) covered Ask to Rename, source and existing-file preservation, and JPEG output. Still check live preview, all displayed rows, remaining policies, junction changes and totals.
- Status: Partially verified. Run the [output names checklist](../end_to_end_checks.md#output-names) on both Python versions.

## 2026-12-26 — Confirm metadata on the release corpus
- Where: FR-15, FR-100, Specification 11.4 and 13.2.
- Observed: [Generated fixture](../end_to_end_checks.md#metadata-by-format) retained all three fields in JPEG, PNG and WebP. The installed AVIF muxer dropped all three after explicit mapping.
- Decision: [Author-approved scope](closed_tickets.md#v1-exif-scope). Keep this implementation ticket open.
- [x] Tried explicit copying for all four formats. Retained displayed geometry and cleared the orientation tag.
- [ ] Record reopened tag values against the difficult-file corpus before publishing any claims. Include missing tags and failures by format.
- [x] About and README describe the three camera fields, AVIF loss and other metadata limitations. The release corpus check remains open.
- Status: open

## 2026-12-28 - Metadata check

README.md and docs/end_to_end_checks.md record 136 successful encoder outputs and 170 CSV rows after retrying an early read. ExifTool confirmed AVIF tag loss. Original rotated phone samples remain open. Documentation only, pytest omitted.

## 2026-12-28 - Tagged phone JPEGs

Session close. README.md and [test matrix](../end_to_end_checks.md#tagged-phone-jpegs) record 24 successful conversions and 30 ExifTool rows. AVIF lost all three camera fields. Rotated phone coverage remains open. Documentation only, pytest omitted.

## Windows 10 blank installer
Author screenshot shows no output. Progress enabled locally. Pending real Windows 10 download and installation result.
