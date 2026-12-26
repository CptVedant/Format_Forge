# FormatForge new decisions and questions

See [the open ticket log](docs/logs/open_tickets.md) for ongoing items and [the closed ticket log](docs/logs/closed_tickets.md) for resolved items.

## 2026-12-26 — Temporary files (SO-4)
- Type: question
- Where: System Specification 11.2
- Problem: I recommend `photo.<unique-id>.ffpart.jpg` beside the final output. After a crash, FormatForge would remove only files its own run log identifies as abandoned. Does that cleanup rule work for you?
- Options: Approve this proposal or specify a different naming and cleanup rule.
- Status: [Open since the Block 4 handoff](docs/logs/open_tickets.md#2026-12-26--temporary-output-ownership-so-4). Backfilled from chat.

## 2026-12-26 — Rotated photos (SO-5)
- Type: question
- Where: System Specification 11.1
- Problem: I recommend applying EXIF orientation to the pixels, clearing the rotation tag, and checking dimensions against the displayed image. A portrait stored as 4032 × 3024 with a 90° rotation would come out as 3024 × 4032. Is that the behavior you want?
- Options: Approve this conversion behavior or specify how to handle the rotation tag and dimensions.
- Status: [Open since the Block 4 handoff](docs/logs/open_tickets.md#2026-12-26--rotated-output-dimensions-so-5). Backfilled from chat.
