# FormatForge new decisions and questions

## 2026-12-27 - Handoff to Claude
FormatForge 1.0 application development is complete for source review on `final_touches`. The author confirmed the updated interface and FFmpeg output. The next phase is Windows packaging and release preparation.

- The six tabs now support full-height importing and status review, readable themed tables, optional underscores between naming fields and a collapsible per-file console with process IDs and exit results.
- The approved defaults are WebP 75, JPEG 85, AVIF 50 and PNG effort 6. OpenCL assists JPEG, WebP and PNG. NVENC handles AVIF quality 1-99. CPU fallback and AVIF 100 remain available.
- [Verification record](docs/end_to_end_checks.md#source-review) and [resolved decisions](docs/logs/closed_tickets.md) cover this review. [Outstanding checks](docs/logs/open_tickets.md) include original HEIF samples, metadata, constrained storage, full naming coverage and standalone acceptance.
- Rebuild from the reviewed revision before distribution. Finish the release builds, About description, README.md and setup.md. The previous ZIP is obsolete. OD-4 still needs the author's licence choice.

## 2026-12-27 — OD-4 application licence
- Type: author decision requested, SRS NFR-12 and Spec 8.4.
- Which application licence should apply to FormatForge for distribution?
- Status: Local review only. LICENSE records the pending choice. See
  [Windows build checks](docs/logs/repo.md) and [release checks](docs/logs/open_tickets.md).

No new questions awaiting triage. [OD-18 approved](docs/logs/closed_tickets.md#od-18-windows-drop-dependency). [Implementation checks](docs/logs/open_tickets.md#2026-12-27--od-18-file-drops). [Backend review archive](docs/backend_review.md).

See [the open ticket log](docs/logs/open_tickets.md) for ongoing items and [the closed ticket log](docs/logs/closed_tickets.md) for resolved items.
