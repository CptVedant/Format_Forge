# FormatForge open implementation tickets

## 2026-12-04 — NVENC AVIF lossless is unavailable on the test machine
- Where: SO-1 and System Specification Section 10.
- Observed: AV1 NVENC encoded a 512 × 512 AVIF at CQ 36. With `-tune lossless -rc constqp -qp 0`, the same image failed with `No capable devices found`.
- Follow-up: In the encoder block, route this case to verified CPU lossless and test the fallback. The CPU test preserved YUV 4:2:0 samples exactly. Validate source-format conversions and metadata separately.
- Status: open
