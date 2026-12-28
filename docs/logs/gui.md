# Gui change log

## 2026-12-27 - release/1.0.0 - Option 2

Updated app/gui/tabs/input_tab.py and about_tab.py, picker stub in tests/test_gui.py and withdrawn-window PNG check in main.py. Picker and drop routes use shared scanning. Two Tk initialization skips during concurrent testing cleared on a separate run. Python 3.11.18 and 3.14.2 each passed 181 tests. [Evidence](../end_to_end_checks.md#windows-release-candidate). Clean-account Explorer checks remain open.


## 2026-12-27 - release/1.0.0 - Windows release candidate
Updated app/gui/tabs/about_tab.py with author credit, MIT licence, metadata limits and hardware routes. Both Python suites passed 179 tests. The packaged startup test covers withdrawn Tk registration. Live About layout review remains open.

## 2026-12-27 - final_touches - source review
- The author confirmed the appearance of both shared tables and the working Status console after the earlier visual review requests. See [source review](../end_to_end_checks.md#source-review).

## 2026-12-27 - build/windows-package - Output and Status table polish
- Session close. Updated app/gui/widgets/file_list.py and appearance_preview.py for a one-pixel themed edge and rounded CustomTkinter scrollbars that hide independently. Kept Treeview headings and keyboard navigation.
- tests/test_gui.py exercises both tables and themes. Withdrawn Tk suppressed automatic viewport notifications, so the test invokes registered callbacks directly. Live visual and drag checks remain pending.
- Python 3.11.18 passed 176 tests. Python 3.14.2 passed 174 with two Tk initialization skips. Both skipped cases passed on targeted reruns.

## 2026-12-27 - build/windows-package - GPU assistance for JPEG, PNG and WebP
- app/gui/tabs/output_tab.py, settings_tab.py, about_tab.py and tests/test_gui.py expose GPU + CPU on a successful OpenCL self-test for JPEG, PNG and WebP. Show the OpenCL device and describe the division of work. AVIF retains its own probe and quality rule.
- Python 3.11.18 and 3.14.2 each passed 175 tests, including RTX 5060 Laptop GPU checks with CPU retry blocked. The first WebP probe expected 81 instead of rounded 82 for red luma. Corrected the fixture. One intermediate 3.14 Tk initialization skip cleared on rerun. Other GPU vendors and throughput remain unverified.

## 2026-12-27 - build/windows-package - FormatForge 1.0 interface review
- Updated app/gui/main_window.py, the Input, Output, Status, Settings and About tabs, appearance_preview, thumbnail_grid, file_list, dry_run_table, folder_row, preset_bar, quality_control, progress_panel and tests/test_gui.py. Used CTkThemesPack as a design reference. Improved field contrast, spacing, type and tab states. The drop area and results use available space. Added reduced-motion-aware overscroll, optional console, System details, format-aware device switch and About 1.0. Output packs the expandable preview table after the bottom actions so the table can shrink.
- Python 3.11.18 and 3.14.2 each passed all 168 pytest tests. A separate 3.14.2 withdrawn-window check passed across both themes and four accents at Large text, including console visibility, elastic scrolling, reduced motion and real CPU/GPU AVIF outputs. Corrected the temporary visibility assertion to inspect the ScrolledText frame.
- Follow up with visual review on Windows for native effects, scaling and layout before rebuilding the package.

## 2026-12-27 — build/windows-package — batch review
- app/gui/widgets/field_picker.py adds opt-in underscores between adjacent fields. Author verified defaults, drops and naming. See docs/end_to_end_checks.md for the restart gap.
- Python 3.11.18 and 3.14.2 each passed six cancellation and six recovery selections (five shared tests). Withdrawn Tk reported fallback font rendering. Temporary GUI harness in build/test_batch_check.py. No publication.

## 2026-12-27 — build/windows-package — set photo defaults
- app/gui/tabs/output_tab.py, app/gui/widgets/preset_bar.py, tests/test_gui.py. Author approved the 13-photo settings. Default WebP 75, JPEG 85, AVIF 50 and PNG effort 6. Preserve explicit saved choices including zero and the rename-only preset.
- Initial combined GUI run reported a Tk handle error. Isolated review and preset checks passed 4 each on 3.11 and 3.14. Rebuild pending.

## 2026-12-27 — build/windows-package — add executable startup checks
- Files: main.py and app/gui/tabs/about_tab.py. Include version, project link and separate tool source. The standalone self-test uses the actual TkDND registration function and thumbnail queue.
- Checks: Hidden source test and standalone test passed. Extracted ZIP returned zero in a folder with spaces with only Windows on PATH and Python environment variables cleared. Generated HEIF preview and drop registration passed. The first build predated the self-test and timed out in the test runner. Recompiled with the test switch and then the About credit.
- Both final suites passed 168 tests. See [clean Windows checklist](../windows_setup.md) and [licence decision](closed_tickets.md#od-4-application-licence).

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
