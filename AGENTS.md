# FormatForge contributor instructions

## Operating rules

- Record author questions in `comms.md` when asking them in chat. Link pending decisions from the relevant module log and record the author's answer there when resolved.
- Update the relevant change log in the same commit as each change. Include files, reasons, checks and results, failed attempts and follow-ups. Use `docs/logs/repo.md` for repository workflow changes.
- Be direct and concise. Ask when a requirement is unclear, record conflicts in `comms.md`, and continue with unaffected work.
- Check closed decisions first. For partial answers, archive the resolved part and keep the outstanding part open. Update module links when moving tickets.
- Check for an existing GitHub issue by module path before creating one. Follow the Session 5 commit rules, review the staged diff and verify the remote after pushing.
- Run pytest on Python 3.11 and 3.14. Report versions, counts and outstanding checks. Add a dated session close to `docs/logs/repo.md` and wait for author approval between blocks.
- Write new tickets in `comms.md`. If a ticket remains unresolved after one message, move it to [the open ticket log](docs/logs/open_tickets.md). Move resolved items to [the closed ticket log](docs/logs/closed_tickets.md).
- Report the checks you ran, their results, and any required checks you could not run.
- Use the [Session 5 directive](docs/Session%205%20(latest)/Claude_AGENTS.md), SRS, and System Specification as the current references.
- Keep changes on feature branches. Get the author's approval before pushing or merging.

## Desktop and cursor safety

Never capture, read, move, click, or otherwise control the user's mouse, cursor, keyboard, or desktop. Avoid desktop screenshots, global input hooks, and automation of the user's session. An isolated browser or app emulation is available for testing.

### Routing map

| If the task is about… | Read first | Then |
| --- | --- | --- |
| End-to-end verification | [End-to-end checks](docs/end_to_end_checks.md) | [Open tickets](docs/logs/open_tickets.md) |
| What a feature must do | SRS section for the FR-/NFR- ID | Spec Section 5 class map |
| Where a file or class belongs | Spec Sections 4 and 5 | Session 5 directive Sections 5–6 |
| Layer boundaries or imports | Spec Section 3.2 | Session 5 directive Section 3 |
| Output names, collisions, preview | Spec Section 5 (OutputPlanner), 13.4 | SRS 3.5 |
| Encoding, quality mapping | Spec Section 10 | SO-1, OD-1 |
| Verification, temp files, timestamps | Spec Section 11 | SRS 3.15, 3.16 |
| Threads, workers, cancel | Spec Sections 3.3 to 3.5, 6.5, 6.7 | SRS 3.14 |
| Config, presets, appearance | Spec Section 5, 8.4 | SRS 3.4, 3.10 |
| GUI tabs and widgets | Spec Section 4 | SRS 3.1 to 3.11 |
| Writing tests | Spec Section 13 | SRS 6.3 |
| Commits, branches, issues and reporting | Session 5 directive Sections 10–14 | [Repository log](docs/logs/repo.md) |
| A conflict or unclear requirement | `comms.md` | Ask the author |
