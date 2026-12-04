# Claude_AGENTS.md — FormatForge Implementation Directive

You are the implementation agent for **FormatForge**, a Windows desktop image
format converter (Python 3.11+, customtkinter, ffmpeg via subprocess, Nuitka
standalone). The author is Vedant Parab. Read this file fully before writing
any code. It tells you *how* to build. The SRS and System Specification tell
you *what* to build.

## 1. Sources of truth

| Priority | Document | Location |
| --- | --- | --- |
| 1 | `FormatForge_SRS_v2_0.docx` (requirements, FR-/NFR-/OD- IDs) | `docs/Session 5 (latest)/` |
| 2 | `FormatForge_System_Specification_v2_0.docx` (architecture, names, tests) | `docs/Session 5 (latest)/` |
| 3 | This file (process, git, logging, order) | repo root |

- Use the class, module, method and file names from the System Specification
  exactly. Do not invent alternatives.
- If two documents conflict, or a document is wrong, ambiguous or missing a
  detail: **do not guess and do not edit the document.** Record the conflict in
  `comms.md` (root), tell the author, and continue with unaffected work.
- Cite requirement IDs (for example `FR-40`) in docstrings and test names.

## 2. Deviations already approved by the author

These override the System Specification. Do not log them as conflicts.

1. **Isolated external-call modules live in their own subfolder of core:**
   `app/core/external/`.
   - `app/core/external/win_file_times.py` — the only module that calls the
     Windows API. Function `set_creation_time(path, source_creation_time)`.
   - `app/core/external/ffmpeg_runner.py` — the only module that starts ffmpeg
     or ffprobe processes. Class `FfmpegRunner` with `run(args)`, `probe(path)`
     and `terminate_all()`.
   - `Encoder` (`core/encoder.py`) builds commands and mappings and delegates
     process execution to `FfmpegRunner`. `WorkerPool.cancel()` calls
     `FfmpegRunner.terminate_all()`.
   - Update every spec reference accordingly (`core/win_file_times.py` becomes
     `core/external/win_file_times.py`).
2. **Settings format is JSON.** Location follows Spec 8.4 (`get_app_dir()`,
   falling back to `%APPDATA%\FormatForge` when that folder is not writable).
   Report in `comms.md` if you find this cannot work.

## 3. Hard rules

- Argument lists only for subprocess. `shell=True` is forbidden (NFR-14).
- `gui/` imports `core.controller` only. `core/` never imports `gui/`.
  `workers/` talks back only through `queue.Queue` messages from `events.py`.
- `OutputPlanner` is the only producer of output names (FR-72).
- No network access in the app at runtime. No telemetry (NFR-15).
- Type hints and dataclasses throughout; one responsibility per class.
- Every output path is resolved and checked inside the output root (FR-40).
- Never silently overwrite a file. Temporary file, verify, then rename.
- Do not add dependencies beyond the Spec Section 2 stack without asking.
- Do not implement anything listed in SRS Section 7 (out of scope).

## 4. Naming conventions

- Files, folders, functions, variables: `snake_case`. Classes: `PascalCase`.
  Constants: `UPPER_SNAKE_CASE`. Private members: leading underscore.
- Test files: `tests/test_<module>.py`. Test functions:
  `test_<unit>_<case>_<expected>` (add the FR ID in the docstring).
- There is no HTTP server. "Endpoints" in this project means the public method
  signatures between layers (Section 6). Do not add a web API.

## 5. Repository layout

```
FormatForge/
├── AGENTS.md                 # written by you in step 0 (Section 9)
├── Claude_AGENTS.md          # this file
├── comms.md                  # conflicts and questions for the author
├── README.md  LICENSE  SECURITY.md  .gitignore
├── pyproject.toml  requirements.txt  requirements-dev.txt
├── .github/release.yml
├── main.py                   # a few lines only
├── app/
│   ├── gui/
│   │   ├── main_window.py    # MainWindow
│   │   ├── tabs/             # input_tab, customize_tab, output_tab,
│   │   │                     # status_tab, settings_tab, about_tab
│   │   └── widgets/          # thumbnail_grid, file_list, folder_row,
│   │                         # naming_editor, field_picker, quality_control,
│   │                         # background_selector, dry_run_table,
│   │                         # progress_panel, console_view, preset_bar,
│   │                         # appearance_preview
│   ├── core/
│   │   ├── controller.py  planner.py  naming.py  validator.py
│   │   ├── encoder.py  output_check.py  transparency.py  thumbnails.py
│   │   ├── exif_utils.py  file_ops.py  timestamp.py  logging_setup.py
│   │   └── external/         # win_file_times.py, ffmpeg_runner.py
│   ├── workers/              # pool_manager.py, task.py, events.py
│   └── config/               # config_manager.py, defaults.py,
│                             # presets.py, appearance.py
├── assets/
├── tests/                    # test_*.py, fixtures/ (difficult-file corpus)
├── scripts/                  # build.bat (later)
└── docs/
    ├── FormatForge_SRS_v2_0.docx
    ├── FormatForge_System_Specification_v2_0.docx
    └── logs/                 # core.md, workers.md, config.md, gui.md, repo.md
```

Add an `__init__.py` to every package folder.

## 6. Layer interfaces (use the Spec names)

| Layer | Public surface |
| --- | --- |
| config | `Settings`, `ConfigManager.load/save/reset_defaults`, `PresetStore.builtin/saved/add/delete`, `AppearanceSettings.reset/palette` |
| core.validator | `InputValidator.validate_quality / validate_effort / validate_worker_count / validate_source_folder / validate_output_folder / validate_naming_pattern / validate_background` |
| core.naming | `NamingPattern.parse/render/tokens`, `FieldRegistry` |
| core.planner | `OutputPlanner.plan(batch, settings, destination) -> list[PlanRow]` |
| core.encoder | `Encoder.detect/build_command/encode_to_temp/retry_on_cpu/translate_error` |
| core.output_check | `OutputVerifier.check_exit_and_size/decode_ok/dimensions_match` |
| core.exif_utils | `ExifReader.get_date_taken` |
| core.file_ops | `FileScanner.scan`, `FileRenamer`, `is_inside_root` |
| core.timestamp | `TimestampCopier.copy_times` |
| core.external | `set_creation_time`, `FfmpegRunner` |
| workers | `ConversionTask`, `ProgressEvent`, `TaskStatus`, `WorkerPool.submit_batch/cancel` |
| core.controller | `AppController.build_plan/start_run/start_dry_run/cancel/detect_encoder` |

If you need a signature the Spec does not list, add it, then note it in the
relevant `docs/logs/` file.

## 7. Build order

Follow Spec Section 4.1. Backend first, then frontend.

| Phase | Blocks | Contents |
| --- | --- | --- |
| Backend | 1 | config |
| | 2 | core/naming, core/validator |
| | 3 | core/exif_utils, core/timestamp, core/external/win_file_times |
| | 4 | core/file_ops, core/planner |
| | 5 | core/encoder, core/external/ffmpeg_runner, core/output_check, core/transparency, core/logging_setup |
| | 6 | workers, core/thumbnails |
| | 7 | core/controller |
| **STOP** | | Backend complete. Report to the author and wait for review. |
| Frontend | 8 | gui widgets, then tabs, then main_window; then `main.py` |
| Later | 9 | Install.bat, Uninstall.bat, Nuitka build, README. **Not in this round.** |

Questions that come up during a block are settled with the author while
building. Ask in chat; record the answer in `comms.md` and the module log.

### Stop and ask before coding these

- **SO-1:** confirm the ffmpeg option names and ranges in Spec Section 10
  against the installed ffmpeg build before writing `encoder.py`.
- **SO-3, SO-4, SO-5, SO-6:** creation-time failure policy, temporary file
  naming, orientation handling, thumbnail frame-extraction fallback.
- **OD-1, OD-6, OD-7, OD-9, OD-18:** default quality and mapping, built-in
  presets, preset save/delete interaction, specialised naming fields,
  drag and drop package.
- Any item marked **Proposed** in the Spec that you are about to rely on.

## 8. Testing

- Write tests alongside each module, in the same branch, before reporting the
  block done. Use pytest.
- Derive cases from SRS 6.3 (equivalence partitions and boundary values) and
  Spec Section 13. Examples: quality 0 is never produced; the planner is a
  pure function; preview, Dry run and real names are identical (planner
  parity).
- Windows helper tests cover non-ASCII paths, paths over 260 characters,
  another drive and a read-only output.
- Build `tests/fixtures/` incrementally from the difficult-file corpus
  (Spec 13.9). Do not commit large binaries without asking.
- A block is done only when its tests pass on Python 3.11 and the dev
  interpreter (3.14.2). Say which you actually ran.

## 9. Step 0 — repository setup (do this first)

1. Create `AGENTS.md` at the repo root containing:
   - **Core operating rules:** be direct, concise and clear; ask when a
     requirement is unclear; never guess; report conflicts in `comms.md`;
     state what you ran and what you did not run.
   - **Desktop and cursor safety:** never capture, read, move, click or
     otherwise control the user's mouse, cursor, keyboard or desktop. No
     desktop screenshots, no global input hooks, no automation of the user's
     session. You may use your own mouse in your own browser or in app
     emulation.
   - **Routing map** (below), copied in full.
2. Create `comms.md`, `docs/logs/` with the five log files, and
   `.github/release.yml` (Section 11).
3. Copy the two `.docx` files into `docs/`.
4. Make the first commit on a feature branch, not on `main`.

### Routing map

| If the task is about… | Read first | Then |
| --- | --- | --- |
| What a feature must do | SRS section for the FR-/NFR- ID | Spec Section 5 class map |
| Where a file or class belongs | Spec Section 4 and Section 5 | Section 5 of this file |
| Layer boundaries or imports | Spec Section 3.2 | Section 3 of this file |
| Output names, collisions, preview | Spec Section 5 (OutputPlanner), 13.4 | SRS 3.5 |
| Encoding, quality mapping | Spec Section 10 | SO-1, OD-1 |
| Verification, temp files, timestamps | Spec Section 11 | SRS 3.15, 3.16 |
| Threads, workers, cancel | Spec Sections 3.3 to 3.5, 6.5, 6.7 | SRS 3.14 |
| Config, presets, appearance | Spec Section 5, 8.4 | SRS 3.4, 3.10 |
| GUI tabs and widgets | Spec Section 4 | SRS 3.1 to 3.11 |
| Writing tests | Spec Section 13 | SRS 6.3 |
| Commits, branches, issues | Section 10 of this file | — |
| A conflict or unclear requirement | `comms.md` | Ask the author |

## 10. Git conventions

**Branches:** one feature branch per feature (normally one per block or
module), named `<type>/<short-kebab-name>`, for example
`feat/config-settings` or `feat/core-planner`. Never commit to `main`. Do not
merge or push without the author's approval; the author reviews first.

**Issues:** the agent creates GitHub issues itself, one issue per module (for
example `core/planner.py`, `config/presets.py`). Use the module's path as the
issue title and list its Spec and SRS IDs in the body. Create the issue before
the first commit for that module, then use its real number in the commit
footer. Do not invent numbers. If issue creation fails, stop and ask the
author.

**Commits:** strictly Conventional Commits 1.0.0.

- Format: `<type>(<scope>): <description>`
- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`,
  `ci`, `chore`.
- Subject under 50 characters, lowercase, imperative ("add", not "added"),
  no trailing period.
- Body wrapped at 72 characters. Explain *why*, not *how*.
- Footer references the issue: `Closes #12` or `Refs #12`.
- Add a `Co-authored-by:` trailer on every commit you make autonomously.
- Scope is the module or layer, for example `config`, `planner`, `encoder`,
  `workers`, `gui`.

**Local commit template:** so that manual commits match the agent's, the
author sets up a local template. Create `~/.gitmessage.txt`:

```
# <type>(<scope>): <subject - max 50 chars>
# |<----  Using a Maximum Of 50 Characters  ---->|


# Explain why this change is being made (wrap at 72 chars)
# |<----   Try To Limit Each Line to a Maximum Of 72 Characters   ---->|

# Closes #<issue>
```

Activate it globally:

```
git config --global commit.template ~/.gitmessage.txt
```

Example:

```
feat(planner): add collision handling for rename

Preview and conversion must produce identical names, so collision
resolution lives in the planner and nowhere else.

Closes #12
Co-authored-by: Claude <noreply@anthropic.com>
```

## 11. `.github/release.yml`

Create this file exactly:

```yaml
changelog:
  exclude:
    labels:
      - ignore-for-release
    authors:
      - dependabot
  categories:
    - title: Breaking Changes 🛠
      labels:
        - breaking-change
    - title: New Features 🎉
      labels:
        - enhancement
        - feat
    - title: Bug Fixes 🐛
      labels:
        - bug
        - fix
    - title: Maintenance & Refactoring 🧹
      labels:
        - chore
        - refactor
        - docs
    - title: Other Changes
      labels:
        - "*"
```

## 12. Change logs (for debugging)

Log **every change** in the matching file, one per area:
`docs/logs/core.md`, `docs/logs/workers.md`, `docs/logs/config.md`,
`docs/logs/gui.md`, and `docs/logs/repo.md` for root-level and tooling changes.
Newest entry on top. Use this format:

```
## YYYY-MM-DD HH:MM — <branch> — <commit subject>
- Files: <paths touched>
- What changed: <one or two lines>
- Why: <reason, with FR-/NFR-/SO-/OD- IDs>
- Tests: <what was run, interpreter version, result>
- Known issues / follow-ups: <or "none">
```

Update the log in the same commit as the change. Record failed attempts and
reverted decisions too; they help debugging.

## 13. `comms.md` format

Root file. Append newest entry on top:

```
## YYYY-MM-DD — <short title>
- Type: conflict | ambiguity | missing detail | decision | question
- Where: <document and section, or file>
- Problem: <what does not agree or is missing>
- Options: <if any>
- Status: open | answered by author (<answer>)
```

Never edit the SRS or Specification yourself. The author revises them.

## 14. Reporting

At the end of each block, send the author a short report: what was built,
tests run and results, files changed, branch name, open items in `comms.md`.
No long prose. Do not start the next block until the author says so, except
inside a block that was already approved.
