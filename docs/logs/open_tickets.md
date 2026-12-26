# FormatForge open implementation tickets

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
1. Use an isolated test batch with root files, two nested folders, repeated stems, missing ratings and 1,000 images in one folder. Include an existing output and a case-only name conflict.
2. Start each policy from the same destination snapshot. Capture the live preview, every Dry run row and the worker's final relative paths. Confirm preview matches the first row and Dry run creates no folders or files.
3. Check folder-first order, numbering from 001 per folder through 999 and 1000, unknown flags, original extensions in rename-only mode and selected extensions in conversion.
4. Compare every written path with its planned row. Skip must preserve existing bytes, Rename must use the planned suffix, and Ask must wait for a decision. Record the choice and compare the resolved plan with disk.
5. Introduce a late collision and redirect a subfolder through a junction after planning. Verify no overwrite or escape. Check source hashes and reconcile the Status totals with actual files.
- Evidence: Save the three name lists, decisions and test results on Python 3.11 and 3.14. Pending GUI and worker integration.

## 2026-12-05 — Check the creation-time warning in a real batch
- Where: FR-20 and SO-3, worker and Status tab integration.
- Check: Force a creation-time write failure after verification. Confirm the output stays intact, the converted count increases, the failed count stays at zero, and the same file-specific warning appears in the log and Status tab. Confirm the batch continues to the next file.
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
