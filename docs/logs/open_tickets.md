# FormatForge open implementation tickets

## 2026-12-27 - Release preparation
- OD-4 remains with the author. Select a distribution licence and review native component notices before a public release.
- Rebuild from the reviewed revision. The earlier ZIP predates approved presets, GPU assistance, table styling and process logging. Verify setup and removal on clean accounts, then publish release notes, hashes, About description, README.md and setup.md.
- Check GPU assistance and CPU fallback in the standalone build. Retain the [source review results](../end_to_end_checks.md#source-review) separately.

## 2026-12-27 — Windows review build
- Where: Spec 7, 8 and 13.7. [Windows acceptance](../windows_setup.md).
- Ensure the final clean-account checks include both Windows versions, Explorer drops, the original HEIF corpus, first-launch behavior and real user PATH preservation. The local smoke test uses a withdrawn Tk interpreter and generated HEIF.
- [Application licence decision](../../comms.md#2026-12-27--od-4-application-licence) and third-party native distribution review remain open before public distribution.

## 2026-12-27 — OD-18 file drops
- During concurrent validation one native binding query returned empty. Repeat runs passed. Check startup and actual Explorer drops on the packaged build.
- Where: FR-52, FR-53 and FR-07. [Dependency approved](closed_tickets.md#od-18-windows-drop-dependency) in comms_update_8.md.
- [x] Block 8: Add tkinterdnd2 on Windows. Keep Add files and Add folder usable when native initialization fails. Show the empty drop zone and route picker and drop paths through the same controller import.
- [x] Verify individual files, recursive folder drops and unavailable-extension fallback. Compare counts and relative folder groups with picker import, including Main folder.
- [ ] Block 9: Verify tkinterdnd2 and its native libraries load in a clean Nuitka standalone installation. Exercise actual file and folder drops there.
- Status: Block 8 verified with simulated drop data and withdrawn Tk windows. Clean standalone verification remains open.

## 2026-12-26 — Disk estimate on a constrained volume
- FR-37. Author requests a real small drive trial before deciding a safety margin. [Simulation](../end_to_end_checks.md#photo-and-space-trial) showed a PNG larger than the available simulated space. No safety margin has been chosen.
- Repeat on a disposable small volume. Record actual free bytes, estimate, target size, warning, abort and cleanup for copies and expanded formats. Do not fill a working drive.

## 2026-12-26 — Hardware AVIF lossless diagnostic
- SO-1. The author wants [CPU lossless](closed_tickets.md#cpu-lossless-avif-at-quality-100) now and [the opt-in GPU test](../../tests/manual/test_nvenc_lossless_manual.py) later. The original lossless attempt reported no capable device. The suspected driver cause remains unproven.
- Run on the intended RTX machine with the opt-in variable in the test header. Save command, FFmpeg and driver versions, exit and stderr or decoded RGB hashes. Keep CPU as the application route.

See [end-to-end checks](../end_to_end_checks.md) for the integration checklists and run record.

## 2026-12-26 — Validate HEIC and HEIF release samples
- Where: FR-15, FR-56, FR-100 and [SO-6](closed_tickets.md#v1-input-formats-so-6).
- Evidence: [Synthetic HEIC results](../end_to_end_checks.md#metadata-by-format) include oriented pixels and camera tags. No difficult-file HEIC or HEIF samples were present in the checkout.
- Follow-up: Test original camera files, grid images, EXIF and container rotation and representative colour profiles. Record source and reopened fields in the matrix. Keep the FFmpeg thumbnail fallback deferred.
- Block 8: Expose the supported photo inputs only. Hide RAW, JPEG XL and JPEG XR. Exclude SVG and CDR.
- Block 9: Include pillow-heif and its native libraries in the Nuitka standalone distribution. Verify decoding and previews on a clean installation.
- Status: Open for corpus and integration evidence.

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
- [ ] State supported tags and limits per format in both the UI and README. Document other tags as unsupported. Close after recording the results and disclosures. A format-specific failure does not block shipment.
- Status: open
