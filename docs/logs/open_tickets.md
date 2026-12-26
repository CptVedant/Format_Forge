# FormatForge open implementation tickets

See [end-to-end checks](../end_to_end_checks.md) for the integration checklists and run record.

## 2026-12-26 — Temporary output ownership (SO-4)
- Type: question
- Where: System Specification 11.2, Block 5 encoder and cleanup.
- Problem: Which temporary names may FormatForge remove after a crash?
- Options: Use `photo.<unique-id>.ffpart.jpg` beside the target and clean up only abandoned files identified by the app's run log, after checking containment and ownership.
- Status: Awaiting the author's [cleanup decision](../../comms.md#2026-12-26--temporary-files-so-4) before Block 5. Verify abandoned, active and unrelated files separately.

## 2026-12-26 — Rotated output dimensions (SO-5)
- Type: question
- Where: System Specification 11.1, Block 5 output checks.
- Problem: How should conversion and verification handle EXIF rotation?
- Options: Apply orientation once to converted pixels, clear the rotation tag and compare displayed dimensions. Test 90°, 180° and 270° images. Rename-only copies retain their bytes.
- Status: Awaiting the author's [orientation decision](../../comms.md#2026-12-26--rotated-photos-so-5) before Block 5. Check displayed dimensions and double rotation in the converted file.

## 2026-12-26 — Verify names from preview through conversion
- Progress: [Planner checks passed](closed_tickets.md#2026-12-26--block-4-planner-checks). The three consumers still need an end-to-end comparison.
- When: Run once the GUI and conversion workers consume PlanRow (FR-19, FR-35, FR-40, FR-70 through FR-72, FR-81).
- Status: Pending. Run the [output names checklist](../end_to_end_checks.md#output-names) on both Python versions.

## 2026-12-05 — Check the creation-time warning in a real batch
- Where: FR-20 and SO-3, worker and Status tab integration.
- Check: Run the [creation-time warning checklist](../end_to_end_checks.md#creation-time-warning) on both Python versions.
- Status: pending worker and Status tab integration. The copier warning is covered by a unit test.

## 2026-12-04 — NVENC AVIF lossless is unavailable on the test machine
- Where: SO-1 and System Specification Section 10.
- Observed: AV1 NVENC encoded a 512 × 512 AVIF at CQ 36. With `-tune lossless -rc constqp -qp 0`, the same image failed with `No capable devices found`.
- Author update (2026-12-05): The local GPU driver is the suspected cause. Driver investigation is deferred while backend work continues.
- Follow-up: In the encoder block, route this case to verified CPU lossless and test the fallback. The CPU test preserved YUV 4:2:0 samples exactly. Validate source-format conversions and metadata separately.
- Status: open

## 2026-12-04 — Quality tuning and encoder implementation
- Where: SRS FR-13 and FR-74, OD-1. System Specification Section 10, SO-1.
- Observed: WebP quality 100 needs `-lossless 1` and CPU AVIF needs `-svtav1-params lossless=1` for exact decoded pixels in the tested formats.
- Follow-up: Apply the native mappings and explicit lossless modes in the encoder block. Keep internal quality at 1–100. Confirm Balanced 75 and the compression presets with photo tests.
- Status: open
