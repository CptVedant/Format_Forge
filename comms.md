# FormatForge open decisions and questions

See [the closed ticket log](docs/logs/closed_tickets.md) for resolved items.

## 2026-12-04 — Quality tuning and encoder implementation
- Type: missing detail
- Where: SRS FR-13 and FR-74, OD-1. System Specification Section 10, SO-1.
- Problem: Testing confirmed that WebP quality 100 needs `-lossless 1` and CPU AVIF needs `-svtav1-params lossless=1` for exact decoded pixels in the tested formats. The configuration keeps internal quality at 1–100. The encoder block must apply the native mappings and explicit lossless modes. Photo tests still need to confirm Balanced 75 and the compression presets.
- Follow-up: [Open encoder tickets](docs/logs/open_tickets.md) records the NVENC lossless failure on this machine.
- Status: open
