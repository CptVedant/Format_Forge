# Config change log

## 2026-12-27 — build/windows-package — set photo defaults
- app/config/presets.py, tests/test_presets.py. Author approved the 13-photo settings. Default WebP 75, JPEG 85, AVIF 50 and PNG effort 6. Preserve explicit saved choices including zero and the rename-only preset.
- Initial combined GUI run reported a Tk handle error. Isolated review and preset checks passed 4 each on 3.11 and 3.14. Rebuild pending.

## 2026-12-04 23:51 — feat/config-settings — feat(config): add application settings
- Files: app/config/, app/__init__.py, tests/test_appearance.py, tests/test_config_manager.py, tests/test_defaults.py, tests/test_presets.py, .gitignore, AGENTS.md, comms.md, docs/logs/
- What changed: Added settings, the rename-only Default alias, built-in and saved presets, four complete palettes, and validated JSON persistence. Settings and logs can use the per-user fallback when the application folder is read-only.
- Why: FR-13, FR-30, FR-43, FR-61 through FR-66, FR-74 through FR-75, FR-83 and FR-92 through FR-97, plus OD-1, OD-6, OD-7 and the palette decision.
- Tests: 19 passed on Python 3.11.18 and 19 passed on Python 3.14.2. SO-1 evidence is in the closed ticket log. NVENC lossless remains open.
- Known issues / follow-ups: Block 2 provides the production naming validator for the ConfigManager constructor. The planner and worker blocks implement rename-only copies. The encoder block applies the checked lossless options. PNG starts at effort 6. Preset names are trimmed and compared case-insensitively. System theme palette values retain both Light and Dark colors for the UI to resolve.

## 2026-12-04 23:21 — feat/config-settings — reconcile second decision update
- Files: comms.md, docs/logs/closed_tickets.md
- What changed: Archived the built-in preset settings, rename-only output, quality maximum rule, preset dialog and three supplied palettes.
- Why: Preserve author decisions for OD-1, OD-6, OD-7 and FR-93 while keeping pending confirmations visible.
- Tests: Verified all 42 new palette values in their original columns. Documentation only.
- Known issues / follow-ups: Launch Default, SO-1 and photo tuning, and the scope of the new palettes remain open.

## 2026-12-04 22:09 — feat/config-settings — add appearance defaults
- Files: app/__init__.py, app/config/__init__.py, app/config/appearance.py, tests/test_appearance.py, comms.md
- What changed: Added typed appearance preferences and reset behavior, with tests for both.
- Why: FR-92 through FR-96 specify the available values and defaults.
- Tests: pytest on Python 3.14.2, 2 passed. Python 3.11 was unavailable on the current environment.
- Known issues / follow-ups: Preset and quality decisions (OD-1, OD-6, OD-7) and palette values are open in comms.md. This work is in progress.
