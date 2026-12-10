# Core change log

## 2026-12-05 00:05 — feat/core-naming-validation — feat(core): add naming and validation
- Files: app/core/, app/config/config_manager.py, tests/test_naming.py, tests/test_validator.py, tests/test_config_manager.py
- What changed: Added Appendix B naming tokens, filename checks, missing-field reporting, input validation and saved-preset integration.
- Why: FR-13, FR-33, FR-38, FR-41, FR-42, FR-44, FR-59, FR-66, FR-70, FR-71, FR-74 and FR-75.
- Tests: 39 passed on Python 3.11.18 and 39 passed on Python 3.14.2.
- Known issues / follow-ups: The planner and metadata blocks supply the actual file-context values and per-folder sequences.
