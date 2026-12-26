# FormatForge open implementation tickets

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
