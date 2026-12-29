# Repository change log

## 2026-12-28 - release/1.0.0 - disk full verification

Session close. Updated comms.md, docs/end_to_end_checks.md and open and closed ticket logs after author testing. Verified 9 successes plus 4 full-drive failures across 13 files. Documentation only. Pytest omitted. Cleanup and abort remain unverified.


## Windows ZIP verification - 2026-12-28

Session close on release/1.0.0. Recorded update 12 in comms.md, open_tickets.md and [release evidence](../end_to_end_checks.md#windows-zip-verification---2026-12-28). ZIP and code unchanged. CRC, digest and binary comparisons passed. Focused tests passed 19 on 3.11.18 and all 19 on 3.14.2 across runs after isolating a repeated Tk skip. Author clean install and independent licence review pending.


## 2026-12-27 - release/1.0.0 - Option 2

Session close. [Author decision](closed_tickets.md#so-6-v1-inputs) applied in requirements.txt, scripts/build.bat and scripts/package.py. Updated README.md, setup.md, RELEASE_NOTES.md, NOTICE, docs/components.md, docs/windows_setup.md, docs/end_to_end_checks.md, ticket logs and comms.md. Nuitka 4.4.4 compiled successfully with duplicate asset warnings. Fixed stale fixture assertion and reran transient Tk skips. Python 3.11.18 and 3.14.2 each passed 181 tests. [Evidence](../end_to_end_checks.md#windows-release-candidate). Extracted local ZIP passed CRC, offline startup, CPU and GPU checks. SHA-256 cfe928b17114e5e412db7affc0e5fc6dd08d53ac855f260b7b4a1eaa7477d7c7. No publication. [Remaining checks](open_tickets.md#binary-distribution-review) include clean accounts, real metadata, disk margin, naming and legal review.


## 2026-12-27 - release/1.0.0 - decoder investigation

Session close. Isolated trial under build/option3 only. Added results to docs/end_to_end_checks.md, docs/logs/open_tickets.md and comms.md. Python 3.14.2 passed 179, 3.11.18 passed 178 with a Tk skip that passed separately. Standalone smoke checks passed. [Open colour and version discrepancies](open_tickets.md#future-heif) prevent recommending this wheel.

## 2026-12-27 - release/1.0.0 - Windows release candidate
Session close. Based on merged PR #56. Updated main.py and scripts/build.bat and scripts/package.py for diagnostics, Windows version metadata, versioned archive and notices. Updated LICENSE, NOTICE, docs/licenses, README.md, setup.md, RELEASE_NOTES.md, docs/windows_setup.md, comms.md, ticket logs and [test record](../end_to_end_checks.md#windows-release-candidate).

Verified the pinned Gyan download with ffmpeg -L (GPLv3 or later). Checked installed Pillow MIT-CMU, CustomTkinter MIT, tkinterdnd2 MIT and pillow-heif wheel notices. GNU GPLv2 text came from GNU. GPLv3 and LGPLv3 downloads timed out at GNU and succeeded via SPDX license-list-data. See [remaining review](open_tickets.md#binary-distribution-review).

Initial verification used a case-sensitive SystemRoot lookup. Corrected the harness. The first codec check compared WebP with Pillow WEBP. Normalised the check, rebuilt and verified the extracted executable. Final suites passed 179 each on 3.11.18 and 3.14.2. Local review only.

## 2026-12-27 - final_touches - session close
- Source review based on afbfad4. Updated comms.md, docs/end_to_end_checks.md and the module and ticket logs after author confirmation. Reviewed 47 staged paths including prior Windows setup sources. No binaries or personal photos included.
- Python 3.11.18 and 3.14.2 each reached 179 passes. One concurrent run returned an empty native drop binding. The 3.11 full rerun and all five 3.14 GUI checks passed. Repeat Explorer drops on clean Windows accounts.
- Next phase covers the fresh build, installation checks, release documentation and outstanding licence decision.

## 2026-12-27 - build/windows-package - FFmpeg console session close
- app/core/external/ffmpeg_runner.py and app/core/encoder.py report filename, codec, device, child PID, exit outcome and verification. In-process PNG identifies the app PID. CPU retries have separate process entries.
- tests/test_ffmpeg_runner.py covers both exit outcomes, cancellation and timeout. Initial cancellation mock exposed a duplicate kill attempt, corrected by checking returncode. Interim Tk skips cleared on rerun. Python 3.11.18 and 3.14.2 each passed 179 tests. Real av1_nvenc PID 5828 exited 0 and the AVIF verified. Visual review pending.

## 2026-12-27 - build/windows-package - Output and Status table polish
- Session close. Updated app/gui/widgets/file_list.py and appearance_preview.py for a one-pixel themed edge and rounded CustomTkinter scrollbars that hide independently. Kept Treeview headings and keyboard navigation.
- tests/test_gui.py exercises both tables and themes. Withdrawn Tk suppressed automatic viewport notifications, so the test invokes registered callbacks directly. Live visual and drag checks remain pending.
- Python 3.11.18 passed 176 tests. Python 3.14.2 passed 174 with two Tk initialization skips. Both skipped cases passed on targeted reruns.

## 2026-12-27 - build/windows-package - GPU assistance for JPEG, PNG and WebP
- Session close. Author expanded 1.0 scope to GPU assistance for JPEG, WebP and PNG. Updated README.md, About, Settings, Output, core and worker code and regression coverage. See core and GUI logs. Review packaging and benchmark representative batches separately.
- Python 3.11.18 and 3.14.2 each passed 175 tests, including RTX 5060 Laptop GPU checks with CPU retry blocked. The first WebP probe expected 81 instead of rounded 82 for red luma. Corrected the fixture. One intermediate 3.14 Tk initialization skip cleared on rerun. Other GPU vendors and throughput remain unverified.

## 2026-12-27 - build/windows-package - FormatForge 1.0 interface review
- Session close. Updated README.md and NOTICE alongside the GUI and controller changes for the 1.0 interface. No packaging, staging or publication in this review. The previous ZIP predates the interface changes.
- Python 3.11.18 and 3.14.2 each passed all 168 pytest tests. A separate 3.14.2 withdrawn-window check passed across both themes and four accents at Large text, including console visibility, elastic scrolling, reduced motion and real CPU/GPU AVIF outputs. Corrected the temporary visibility assertion to inspect the ScrolledText frame.
- Follow up with visual review on Windows for native effects, scaling and layout before rebuilding the package.

## 2026-12-27 — build/windows-package — batch review
- app/gui/widgets/field_picker.py adds opt-in underscores between adjacent fields. Author verified defaults, drops and naming. See docs/end_to_end_checks.md for the restart gap.
- Python 3.11.18 and 3.14.2 each passed six cancellation and six recovery selections (five shared tests). Withdrawn Tk reported fallback font rendering. Temporary GUI harness in build/test_batch_check.py. No publication.

## 2026-12-27 — build/windows-package — Block 9 review session
- Final result: FormatForge-win64.zip, 27,511,092 bytes. All 1,054 entries passed CRC, the sidecar matched and the staged executable matched the isolated extraction. Verified Gyan Essentials 9.0.2 against the pinned SHA-256. Windows PowerShell setup_checks.ps1 passed the invalid download, working pair, duplicate install, modified record rejection and removal tests using a disposable LocalAppData and simulated user PATH with a later entry.
- Base: PR #52 merged into main at afbfad4. Created build/windows-package from the fetched merge.
- Files: scripts/build.bat, scripts/package.py, requirements-build.txt, .gitignore, Install.bat, Uninstall.bat, scripts/setup.ps1, tests/manual/setup_checks.ps1, README.md, NOTICE, LICENSE, docs/windows_setup.md, comms.md, docs/logs/open_tickets.md and [GUI changes](gui.md).
- Reason: Stage the Windows x64 standalone application without FFmpeg, verify required libraries before archiving, and record reversible per-user setup. [Author licence choice](closed_tickets.md#od-4-application-licence) pending.
- Attempts: The default sandbox cache failed. Used a project cache and allowed Nuitka's dependency scanner download. Corrected a fixture parameter name collision and tested process-scoped RemoteSigned after PowerShell blocked local scripts. The first Python 3.14 run skipped a test. The repeat with skip reporting passed all 168. Python 3.11.18 also passed all 168.
- Checks: Staged executable and re-extracted executable passed. ZIP CRC and SHA-256 passed. No user settings, FFmpeg or FFprobe in the ZIP. Setup rejected tampered input before extraction. See [standalone review](../windows_setup.md) for outstanding clean OS checks.

## 2026-12-27 — feat/gui — feat(gui): add desktop batch review and conversion
- Checked remote main and confirmed feat/gui was free. Reviewed 32 staged files including the GUI tests, controller, dependency pins, decision archive and logs. The sandbox DNS lookup failed, then direct Git access verified the remote. GUI issues #32 through #51 were created before committing. Author approved push and PR. Merge remains separate.
- Checks: staged whitespace check passed. Both Python suites passed 168 tests each. Follow up on the clean Windows package in Block 9.

## 2026-12-27 — feat/gui — Windows file and folder drops
- Session close. Added tkinterdnd2 0.7.0 to requirements.txt for Windows and installed it in both virtual environments. See [GUI log](gui.md). Actual clean Nuitka package drop testing remains in Block 9.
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
- Files: comms.md, docs/backend_review.md, docs/gui_handoff.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/repo.md, docs/logs/gui.md
- What changed: Archived four answered entries together, linked their decisions from the closed log and moved pending OD-18 to the open log. Kept the six previous follow-ups.
- Why: Keep the author inbox for new questions without losing the worked example, evidence or review history.
- Checks: Compared the original entries and ticket headings and checked local references. Documentation only.
- Follow-ups: [File drops](open_tickets.md#2026-12-27--od-18-file-drops) still need an author answer.

## 2026-12-27 00:15 — feat/gui — Block 8 session close
- Verified PR #31 at the fetched main tip and created feat/gui. Carried the later local handoff forward. Added the GUI dependency to requirements.txt and installed it in both test environments.
- The sandbox denied hard links and junctions (164 passed, two denied). Full runs with disposable filesystem fixtures passed 166 on Python 3.11 and 166 on 3.14. The pip-free 3.11 environment used pip from the project environment with --python.
- GitHub CLI unavailable. GitHub issue search found controller #29 and no existing GUI modules. GUI edits await issue linkage and local commits. See [GUI review](gui.md) and [core changes](core.md). Publication, merge and packaging await author approval.

## 2026-12-26 23:57 — feat/heif-input — docs(repo): hand off GUI integration
- Files: docs/gui_handoff.md, docs/logs/repo.md
- What changed: Prepared the [Block 8 handoff](../gui_handoff.md) after the author chose a separate GUI session. Linked the current references, author decisions, preflight contract, queue fields, build order and acceptance evidence.
- Why: The remote main snapshot at ed968be includes PR #30. PR #31 contains the HEIF and encoder work at ec27ffd. Verify the base before GUI work.
- Checks: Verified branch, PR and main refs, source signatures, dependency availability and relative document links. CustomTkinter was missing in the development environment. Documentation only. Last backend runs passed 164 tests on each required interpreter.
- Follow-ups: Keep this local handoff available when switching branches. GUI integration is approved. No new dependency, publication or merge was performed.

## 2026-12-26 23:49 — feat/heif-input — fix(core): preserve decoded AVIF pixels
- Files: docs/logs/repo.md and the [core review changes](core.md).
- What changed: Adapted the supplied test to the existing runner and isolated it under tests/manual. Logged the review answers without committing the original archive or photograph.
- Why: Keep device-specific diagnostics outside automated runs. The test builds from the GPU command and replaces only its codec controls. The shipping maximum-quality command stays CPU-only.
- Tests: Python 3.11.18 and 3.14.2 each passed 164 tests. Verified opt-in discovery separately. Did not execute the deferred hardware probe. Checked the staged patch for whitespace and private files.
- Follow-ups: Changes local on the unmerged HEIF feature branch pending publication approval. GUI approval is recorded separately.

## 2026-12-26 23:32 — feat/heif-input — feat(core): decode HEIC and HEIF inputs
- Files: requirements.txt, docs/logs/repo.md. See [core](core.md) for code and fixtures.
- What changed: Verified PR #30 merged into main. Started feat/heif-input there and added pillow-heif 1.9.0 to both test environments using binary wheels.
- Why: Author approval in comms_update_7.md, SO-6.
- Tests: The Python 3.11 environment lacked pip. Used the development pip with the target interpreter option. Both imports succeeded and both full suites passed 161 tests.
- Follow-ups: Block 9 must collect the plugin and native libraries for Nuitka and test on a clean machine.

## 2026-12-26 20:51 — feat/core-controller — docs(repo): prepare backend review
- Files: comms.md, docs/logs/repo.md
- What changed: Added the [author review](../backend_review.md#2026-12-26--backend-review-before-block-8) for Blocks 1 through 7. It links the requirements, merged PRs, local controller at 68f3b3a, worked example, tests, six open items and GUI acceptance checks.
- Why: Session 5 sections 7, 12 and 13 require an author review before the frontend. A GitHub-only review of main would omit Block 7.
- Checks: Compared the branch and remote refs, module logs, policy decisions, generated sample results and test sources. The initial link scan stopped at parentheses in a path and the first table check assumed a uniform column count across different tables. Encoded the path and validated widths per table. See the review for the last dual-interpreter results. Documentation only, no application suite rerun.
- Follow-ups: Keep the review open in comms.md for the author's first response. Backend publication and the next block require approval. The documentation commit remains local.

## 2026-12-26 — Session close
- Branch: feat/core-controller, created from ddd2a64, the verified merge of PR #28. The Block 7 commit is titled feat(core): coordinate conversion batches.
- Completed: Controller startup, import, validation, preview, Dry run, preflight, dispatch, cancel and shutdown. See [core](core.md) and [workers](workers.md) for the file lists and evidence.
- Checks: 149 passed, zero failed and zero skipped on each of Python 3.11.18 and 3.14.2. Installed GPU detection took 1.06 seconds. Block 6 had no review comments or GitHub checks listed.
- State: Block 7 is local pending author approval for publication. All session changes belong to this commit.
- Resume: Stop at the backend review gate. The [GUI checks](../end_to_end_checks.md) await Block 8 approval. [Open tickets](open_tickets.md) include SO-6 format scope, photo tuning, metadata, NVENC lossless and integration checks. No unanswered questions in comms.md.

## 2026-12-26 20:38 — feat/core-controller — feat(core): coordinate conversion batches
- Files: docs/logs/repo.md and the paths in the [core](core.md) and [worker](workers.md) logs.
- What changed: Fetched main, reviewed PR #28 and checked for an existing controller issue before opening #29. Kept the merged feature branch for reference.
- Why: Follow the Session 5 build order and backend review gate.
- Tests: Confirmed the merge parent, reviewed the branch changes and ran both interpreter suites. The staged whitespace check caught a blank line with spaces in tests/test_controller.py. Cleared the spaces and checked again.
- Follow-ups: Review the controller before starting the GUI.

## 2026-12-26 — Session close
- Branch: feat/workers-thumbnails, based on the merge of PR #23. Block 5 decisions and encoder implementation are in main. This session's worker and thumbnail changes are in the local commit titled feat(workers): run batches and load thumbnails.
- Completed: Converted planned batches, exercised cancellation with a live process, fixed concurrent directory setup and verified the memory-only thumbnail cache. Both interpreter suites passed 125 tests each.
- Local state: Changes are included in this local commit. Publication awaits approval.
- Resume: Review [SO-6 scope](closed_tickets.md#v1-input-formats-so-6) and [integration checks](../end_to_end_checks.md). Block 7 controller work awaits approval. No unanswered entries in comms.md.

## 2026-12-26 20:08 — feat/workers-thumbnails — feat(workers): run batches and load thumbnails
- Files: docs/logs/repo.md. See [workers](workers.md) and [core](core.md) for implementation paths.
- What changed: Fetched origin/main and confirmed PR #23 merged at 1e69260 with no review threads or reported GitHub checks. Started feat/workers-thumbnails from that merge. Looked up module titles before opening issues #24 through #27. Related existing issues are #17, #19 and #20.
- Why: Keep Block 6 review separate from the published Block 5 feature.
- Tests: The first PowerShell wildcard search failed, then searching the logs directory succeeded. Python 3.11.18 and 3.14.2 each passed 125 tests without skips.
- Follow-ups: Author approval before publishing. Keep the previous feature branch on GitHub.

## 2026-12-26 19:44 — feat/core-encoding — feat(core): encode and verify image outputs
- Files: docs/logs/repo.md and the [Block 5 file list](core.md).
- What changed: Started the feature branch from the local SO-4 and SO-5 decision commit on merged PR #18. Checked existing module issues and opened #19 through #22. The runner uses #17.
- Why: Track the backend separately from worker integration.
- Tests: Both interpreter suites passed all 109 tests. A PowerShell inspection command rejected an invalid Select-Object option. Reading the file with Get-Content succeeded.
- Known issues / follow-ups: Local commits await publication approval.

## 2026-12-26 19:15 — docs/block-5-decisions — docs(core): record output safety decisions
- Files: comms.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/core.md, docs/logs/repo.md, docs/end_to_end_checks.md
- What changed: Started from the verified merge of PR #18 at 7ee0b7c. Archived the author's two Block 5 decisions and linked their acceptance checks.
- Why: Keep approved behavior separate from pending test results.
- Tests: Fetched main and reviewed the merge parents, decision text and Markdown links.
- Known issues / follow-ups: Local documentation branch. Block 5 implementation awaits approval.

## 2026-12-26 18:58 — feat/scanning-output-planning — docs(repo): centralise end-to-end checks
- Files: docs/end_to_end_checks.md, AGENTS.md, docs/logs/open_tickets.md, docs/logs/repo.md
- What changed: Moved the FR-72 and SO-3 checklists into [end-to-end checks](../end_to_end_checks.md) and linked them from the routing map and open tickets.
- Why: Keep procedures and run evidence together while tickets track status.
- Tests: Documentation review and local Markdown link checks.
- Known issues / follow-ups: Both checks await GUI and worker integration.

## 2026-12-26 18:54 — feat/scanning-output-planning — docs(repo): reconcile block 4 tickets
- Files: comms.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md, docs/logs/core.md, docs/logs/repo.md
- What changed: Recorded [push approval and verification](closed_tickets.md#2026-12-26--publish-the-block-4-follow-up). Restored the original questions as linked references in comms.md at the author's request.
- Why: The prior handoff omitted the questions from comms.md and the publication result from the repository log.
- Tests: Checked Git history and remote branch and PR refs. Both remote refs matched 19a5875.
- Known issues / follow-ups: This documentation correction is local. [SO-4 and SO-5](open_tickets.md) remain open.

## 2026-12-26 — Session close
- Branch: feat/scanning-output-planning. Fetched origin/main at 1ddf016 (PR #14). Block 4 is outside that history. The remote feature tip was 92a8486 at review.
- Completed: 34fd5bb recorded the December 5 close, 49d1501 implemented scanning and planning, 5c0e380 added the integration checklist, 92a8486 recorded pending decisions, and bfd6ebe added regression checks and corrected the core record.
- Tests: 71 passed, zero failed and zero skipped on each of Python 3.11.18 and 3.14.2. The GUI and workers are pending.
- Local state: bfd6ebe and this session-close commit are local only. All session edits are included in these commits.
- Resume: Review [open tickets](open_tickets.md) and [closed decisions](closed_tickets.md) before Block 5 approval. SO-4 and SO-5 await answers. Keep quality tuning, NVENC lossless, creation-time warnings and filename integration checks on their existing schedules.

## 2026-12-26 18:41 — feat/scanning-output-planning — docs(repo): repair handoff tracking
- Files: AGENTS.md, docs/logs/repo.md
- What changed: Corrected directive references and added partial-answer handling, issue lookup, staged review and session-close rules.
- Why: The root map pointed to absent local sections. Commit 34fd5bb lacked an issue reference, and 5c0e380 omitted the accompanying core log. The published history is preserved. The later log entry cannot retroactively satisfy the same-commit rule.
- Tests: Reviewed branch history and ticket links. The initial PowerShell brace glob failed to parse. Listing both ticket paths explicitly succeeded.
- Known issues / follow-ups: Review local changes before publication. Use [the open log](open_tickets.md) for pending decisions.

## 2026-12-26 18:30 — feat/scanning-output-planning — clarify change and question tracking
- Files: AGENTS.md, docs/logs/open_tickets.md, docs/logs/core.md, docs/logs/repo.md
- What changed: Made Session 5 sections 12 and 13 explicit in contributor instructions. SO-4 and SO-5 went directly into the open log after the prior message. The commit contained no change to comms.md.
- Why: The previous handoff asked both questions only in chat and omitted the module log entry for the integration checklist.
- Checks: Compared the Block 4 commits with the logs and reviewed the Session 5 directive. The December 5 session close was committed separately in 34fd5bb.
- Follow-up: Record the author's decisions in the closed ticket and core logs.

## 2026-12-05 — Session close
- Completed and pushed Git setup (`16e7c21`), configuration (`2f9a620`), and naming and validation (`ba83703`) on their respective feature branches.
- Verified 39 passing tests on Python 3.11.18 and 3.14.2 for the naming and validation branch.
- Deferred the suspected NVENC driver issue to [the open ticket log](open_tickets.md). The next backend block covers EXIF and timestamps.

## 2026-12-05 00:05 — feat/core-naming-validation — update ticket workflow
- Files: AGENTS.md, comms.md, docs/logs/open_tickets.md, docs/logs/closed_tickets.md
- What changed: Recorded the one-message ticket workflow and deferred NVENC driver investigation.
- Why: Preserve ongoing tickets for later review and keep new questions visible.
- Tests: Checked log links and ran git diff --check.
- Known issues / follow-ups: NVENC driver cause remains unverified.

## 2026-12-04 22:52 — feat/config-settings — record decision log workflow
- Files: AGENTS.md, comms.md, docs/logs/closed_tickets.md
- What changed: Archived resolved configuration decisions and added the open and closed log workflow to contributor instructions.
- Why: Keep the remaining OD-1, OD-6, OD-7 and FR-93 questions visible while retaining the decisions for debugging.
- Tests: Verified all 14 palette values against the author update and checked the cross-references. Documentation only.
- Known issues / follow-ups: Remaining decisions are in comms.md.

## 2026-12-04 21:52 — chore/git-setup — chore(repo): configure git
- Files: .gitignore, .gitmessage.txt, .github/release.yml, AGENTS.md, comms.md, docs/logs/, docs/Session 5 (latest)/
- What changed: Set up repository tracking, the commit template, release notes, and contributor instructions.
- Why: Establish the workflow in the Session 5 directive, Sections 9–12, before backend work.
- Tests: Git verified the ignore rules and staged diff. Origin was fetched successfully.
- Known issues / follow-ups: Repository setup is tracked in GitHub issue #1.

## 2026-12-28 - Metadata check

README.md and docs/end_to_end_checks.md record 136 successful encoder outputs and 170 CSV rows after retrying an early read. ExifTool confirmed AVIF tag loss. Original rotated phone samples remain open. Documentation only, pytest omitted.

Session close 2026-12-28. Updated README.md and docs/end_to_end_checks.md after 92 successful conversions and 115 ExifTool reads. Tagged phone input still needed. Documentation only, pytest omitted.

## 2026-12-28 - Tagged phone JPEGs

Session close. README.md and [test matrix](../end_to_end_checks.md#tagged-phone-jpegs) record 24 successful conversions and 30 ExifTool rows. AVIF lost all three camera fields. Rotated phone coverage remains open. Documentation only, pytest omitted.
## 2026-12-29 01:52 - release/1.0.0 - record manual release checks

Session close. README, comms, end-to-end checks and ticket logs capture metadata limits, disk checks and naming results. See [manual evidence](../end_to_end_checks.md#2026-12-29-windows-manual-follow-up). Documentation only. Git diff check passed. Shell DNS failed for GitHub and gh was unavailable. Refresh packaged README and checksum before distribution. Clean Windows and licensing reviews remain pending.

## 2026-12-29 02:40 - docs/windows-11-verification - record Windows 11 results

Session close. Updated comms.md, docs/end_to_end_checks.md and docs/logs/open_tickets.md to identify the tested archive and remaining checks. Rechecked SHA-256 against the sidecar. An initial comparison reused ZIP entry objects and failed CRC during comparison. Reopening both archives independently verified the README-only change. Documentation only, no pytest rerun. The author confirmed installation and a folder drop on clean Windows 11. Windows 10, individual file drops and independent licensing review remain pending. Keep the ZIP local.

## 2026-12-29 Windows 10 installation report
Inspected Install.bat and scripts/setup.ps1. Recorded [pending error details](../../comms.md) in comms.md. Windows 10 reproduction pending. No runtime changes or pytest runs.

### 2026-12-29 Installer feedback session close
Install.bat announces startup. scripts/setup.ps1 shows stages and native progress with a 300-second request timeout. [Screenshot follow-up](open_tickets.md). Branch creation required elevated Git access. Default policy blocked setup_checks.ps1, RemoteSigned passed tamper check. Diff check passed. Python 3.14.2 pytest showed one failure then crashed in Tk after 110 tests. Launcher found no 3.11. Live download and Windows 10 checks pending.
Checked three local dist ZIPs. All include scripts/setup.ps1 with progress suppressed. Created dist/FormatForge-setup-update.zip and checked both files byte for byte.
