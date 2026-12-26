# Gui change log

## 2026-12-27 — feat/gui — feat(gui): add desktop batch review and conversion
- main.py and app/gui/ correspond to GitHub issues #32 through #51 in creation order. Controller integration uses #29. Keep incomplete acceptance items open for review.
- Checks: staged whitespace check passed. Both Python suites passed 168 tests each. Follow up on the clean Windows package in Block 9.

## 2026-12-27 — feat/gui — Windows file and folder drops
- Input tab and thumbnail grid now group recursive imports by relative folder. Both drop targets share the picker import path. tests/test_gui.py covers spaced paths, native registration, absent extension, picker parity and clearing. Initial tests placed nested items first. Corrected the root sort key. See the [packaging ticket](open_tickets.md).
- Python 3.11 passed 168 tests. Python 3.14 passed 168 tests. No failures or skips.

## 2026-12-27 00:35 — feat/gui — docs(gui): record file drop approval
- Files: comms.md, docs/gui_handoff.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/gui.md, docs/logs/repo.md
- What changed: Recorded [OD-18 approval](closed_tickets.md#od-18-windows-drop-dependency) from comms_update_8.md. Supersedes the earlier pending package decision.
- Why: FR-52 and FR-53 require drag and drop with picker fallback and controller-owned folder scanning.
- Checks: Verified the decision and tracked the remaining [GUI and packaging checks](open_tickets.md#2026-12-27--od-18-file-drops). Documentation only. No test suite rerun.
- Follow-ups: Verify file, folder and unavailable-extension cases in Block 8 and native loading on a clean standalone build in Block 9.

## 2026-12-27 00:27 — feat/gui — docs(gui): close verified warning delivery
- Files: docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/end_to_end_checks.md, docs/logs/gui.md, docs/logs/repo.md
- What changed: Closed [SO-3 integration](closed_tickets.md#2026-12-05--check-the-creation-time-warning-in-a-real-batch) and recorded partial GUI name evidence. The picker still uses unrestricted file selection and the metadata disclosure is generic.
- Why: FR-20 requires warning parity without a failed count. Keep the full name and release checks open until the remaining cases pass.
- Tests: One isolated two-file withdrawn-window integration passed on each of Python 3.11.18 and 3.14.2. Tested actual GUI widgets and outputs using a temporary test harness. No desktop interaction or application changes.
- Follow-ups: [Open checks](open_tickets.md).

## 2026-12-27 00:18 — feat/gui — docs(repo): reconcile decision inbox
- Files: comms.md, docs/logs/open_tickets.md, docs/logs/gui.md
- What changed: Moved [OD-18](open_tickets.md#2026-12-27--od-18-file-drops) from the inbox to ongoing questions and updated the reference.
- Why: FR-52 and FR-53. Native drops still await the author decision. Preserve picker support.
- Checks: Compared the original question with the migrated record. No GUI code changed.
- Follow-ups: Retain the outstanding manual checks in the first desktop review below.

## 2026-12-27 00:15 — feat/gui — first desktop review
- Files: main.py, requirements.txt, app/gui/main_window.py, app/gui/tabs/, app/gui/widgets/, tests/test_gui.py, comms.md.
- Added a CustomTkinter shell with themed ttk controls. Input scans and displays thumbnails. Output previews names, manages presets, resolves conflicts and submits reviewed rows. Status drains worker queues and offers cancellation. Settings saves appearance. Customize is reserved.
- The first hidden-window run failed because Output invalidated its plan before registration. Moved initial refresh after registration.
- Both Python environments passed 166 tests each. The withdrawn Tk test exercised nested import, thumbnail, Dry run without writes, Ask → Rename, byte comparison, existing target protection and decoded JPEG size. Polling has a bounded queue test.
- Follow-ups: [OD-18](open_tickets.md#2026-12-27--od-18-file-drops), manual keyboard and visual review, large-list rendering, active GUI cancellation and restart, warning display and constrained storage. See [release checks](../end_to_end_checks.md).
