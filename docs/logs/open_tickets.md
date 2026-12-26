# FormatForge open implementation tickets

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
- Status: Pending. Run the [output names checklist](../end_to_end_checks.md#output-names) on both Python versions.

## 2026-12-05 — Check the creation-time warning in a real batch
- Where: FR-20 and SO-3, worker and Status tab integration.
- Check: Run the [creation-time warning checklist](../end_to_end_checks.md#creation-time-warning) on both Python versions.
- Status: Worker test passed. A forced first-file warning appeared in the log and converted event and both files counted as converted. Verify the Status tab when connected.

## 2026-12-26 — Confirm metadata on the release corpus
- Where: FR-15, FR-100, Specification 11.4 and 13.2.
- Observed: [Generated fixture](../end_to_end_checks.md#metadata-by-format) retained all three fields in JPEG, PNG and WebP. The installed AVIF muxer dropped all three after explicit mapping.
- Decision: [Author-approved scope](closed_tickets.md#v1-exif-scope). Keep this implementation ticket open.
- [x] Tried explicit copying for all four formats. Retained displayed geometry and cleared the orientation tag.
- [ ] Record reopened tag values against the difficult-file corpus before publishing any claims. Include missing tags and failures by format.
- [ ] State supported tags and limits per format in both the UI and README. Document other tags as unsupported. Close after recording the results and disclosures. A format-specific failure does not block shipment.
- Status: open

## 2026-12-04 — NVENC AVIF lossless is unavailable on the test machine
- Where: SO-1 and System Specification Section 10.
- Observed: AV1 NVENC encoded a 512 × 512 AVIF at CQ 36. With `-tune lossless -rc constqp -qp 0`, the same image failed with `No capable devices found`.
- Author update (2026-12-05): The local GPU driver is the suspected cause. Driver investigation is deferred while backend work continues.
- Follow-up: The [CPU route](closed_tickets.md#2026-12-26--encoder-mappings-and-cpu-retry) passed. Revisit hardware lossless only when the deferred driver investigation resumes.
- Status: open

## 2026-12-04 — Quality tuning and encoder implementation
- Where: SRS FR-13 and FR-74, OD-1. System Specification Section 10, SO-1.
- Observed: WebP quality 100 needs `-lossless 1` and CPU AVIF needs `-svtav1-params lossless=1` for exact decoded pixels in the tested formats.
- Follow-up: The [mappings and lossless tests](closed_tickets.md#2026-12-26--encoder-mappings-and-cpu-retry) passed. Confirm Balanced 75 and the compression presets with representative photos when available.
- Status: open
