# FormatForge closed ticket log

## Disk estimate on a constrained volume

2026-12-28. FR-37 warning and full-drive reporting solved by author confirmation. [WebP results](../end_to_end_checks.md#disk-full-verification).


## SO-6 v1 inputs

2026-12-27. Author decision in comms_update_11.md supersedes the earlier HEIF approval. Option 2 retains JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF only. FFmpeg thumbnail fallback stays deferred. [Future HEIF](open_tickets.md#future-heif) belongs to the author.


## OD-4 application licence

2026-12-27. Vedant Parab chose MIT for the application source in chat and comms_update_9.md (NFR-12, Spec 8.4). LICENSE, About, README and release notes carry the choice. Third-party terms remain separate. See [binary review](open_tickets.md#binary-distribution-review).

## 2026-12-27 - final_touches - source review
- FR-13 and OD-1. Author accepted the 13-photo defaults of WebP 75, JPEG 85, AVIF 50 and PNG effort 6. Explicit preset values take precedence.
- The author confirmed source drag and drop, naming, table styling and the FFmpeg console. The console now identifies the encoder, PID, exit status and verification. See [release checks](open_tickets.md) for standalone coverage.

## 2026-12-27 - build/windows-package - GPU assistance for JPEG, PNG and WebP
- Author approved expanding the 1.0 GPU scope to JPEG, WebP and PNG in chat. OpenCL handles pixel preparation with CPU compression and automatic CPU retry. See README.md and the core and GUI change logs.
- Python 3.11.18 and 3.14.2 each passed 175 tests, including RTX 5060 Laptop GPU checks with CPU retry blocked. The first WebP probe expected 81 instead of rounded 82 for red luma. Corrected the fixture. One intermediate 3.14 Tk initialization skip cleared on rerun. Other GPU vendors and throughput remain unverified.

## OD-18 Windows drop dependency
- Date: 2026-12-27. Author decision in comms_update_8.md, FR-52 and FR-53.
- Decision: Approve tkinterdnd2 for Windows. Retain both pickers even if the extension fails. The controller owns scanning and validation for both input methods.
- Follow-up: [Block 8 GUI tests and Block 9 packaging](open_tickets.md#2026-12-27--od-18-file-drops) remain open until verified.

## 2026-12-05 — Check the creation-time warning in a real batch
- Closed 2026-12-27. FR-20 and SO-3, worker and Status tab integration.
- Evidence: [Real batch warning](../end_to_end_checks.md#creation-time-warning). Forced the creation-time write to fail on a.png only. Both PNGs decoded, both counted as converted, zero failed. The first Status detail matched the warning log verbatim and b.png had no warning.
- Checks: Passed on Python 3.11.18 and 3.14.2 in withdrawn Tk windows. Author accepted the warning policy in the backend review.

## Backend acceptance and launch behaviour

- [Archived author response](../backend_review.md#2026-12-26--backend-review-before-block-8).
- Date: 2026-12-26. Author answers in files_fix.zip, [review archive](../backend_review.md).
- Q1: Launch with a same-format copy, Skip, and one worker. Built-in presets remain readily available.
- Q2: The nested-folder example and numbering are approved. Recheck reviewed outputs and require another Dry run after changes. Never overwrite silently. The controller compares reviewed rows and conflict identities (device, file ID, size and modification time).
- Q4: Low-space confirmation, timestamp warnings, cancellation totals and recovery rules are accepted. Creation-time warnings count as converted and must be visible in Status.
- Fields: Use real backend values only. Rating, colour labels, categories and frame fields render as unknown. Keep the fields visible and describe them as unavailable.
- Q5: The backend is accepted for GUI work. The [release items](open_tickets.md) remain independent of this approval.

## CPU lossless AVIF at quality 100

- Where: SO-1, FR-13, FR-74 and Spec Section 10. Author decision in files_fix.zip.
- Implementation: Use libaom-av1 in full-range planar RGB with lossless enabled. Decode and compare every RGB or RGBA byte and displayed dimensions before publication, even on an NVENC machine. The guarantee concerns the normalized 8-bit frame. It excludes high-bit-depth source precision, raw compressed bytes and arbitrary metadata.
- Evidence: The earlier SVT native YUV fixture passed but coloured RGB changed. The 257 by 129 colour test, transparency test and supplied JPEG passed the revised CPU path. [Separate hardware check](open_tickets.md) remains open.

## V1 input formats (SO-6)

- [Archived author response](../backend_review.md#2026-12-26--v1-input-formats-so-6-follow-up).
- Author answer in comms_update_7.md, 2026-12-26. Support Pillow-readable images including JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF, plus HEIC/HEIF through pillow-heif.
- V2: CR2/CR3, NEF and ARW via rawpy, JPEG XL and JPEG XR. Outside scope: SVG and CDR.
- Status: Format scope resolved. Keep the FFmpeg preview fallback deferred. See the [release follow-up](open_tickets.md#2026-12-26--validate-heic-and-heif-release-samples).

## V1 EXIF scope

- [Archived author response](../backend_review.md#2026-12-26--metadata-preservation-by-format-fr-15-fr-100).
- Date: 2026-12-26. Author response in comms_update_6.md, FR-15 and FR-100.
- Decision: Target Make, Model and DateTimeOriginal. Attempt explicit copying once per output format. Preserve the SO-5 pixel transform and clear the orientation tag. Document unsupported tags and measured limitations. Individual format failures do not block release.
- Status: Scope settled. Keep the [release verification ticket](open_tickets.md#2026-12-26--confirm-metadata-on-the-release-corpus) open until corpus results and both disclosures are recorded.

## 2026-12-26 — Thumbnail fallback approach (SO-6)
- Where: FR-56, Specification 3.6. What should happen when Pillow cannot open a thumbnail?
- Decision: The author approved one scaled frame in memory through the FFmpeg runner if required. Cap the frame size, set a timeout and show a neutral placeholder on failure or timeout. Cache per file. Keep the original eligible for conversion regardless of preview success.
- Evidence: Author response in comms_update_5.md, 2026-12-26.
- Status: Approach approved. The [v1 format scope](closed_tickets.md#v1-input-formats-so-6) remains open. Defer FFmpeg thumbnail coding until the author confirms the need.

## 2026-12-26 — Encoder mappings and CPU retry
- Where: FR-09 through FR-14, FR-74, SO-1 and OD-1. Spec Section 10.
- Verified: Quality 1–100 maps to JPEG 31–2, WebP 1–100 and AVIF 63–1. PNG uses effort 0–9. WebP 100 requests lossless. AVIF 100 bypasses NVENC and uses SVT lossless. Native decoded YUV samples matched on the grayscale fixture. This check excludes RGB conversion rounding.
- Evidence: tests/test_encoder.py exercises a hardware probe, forced device failure with a real CPU retry and high-quality decode comparisons. Both suites passed. Manual NVENC detection succeeded and small GPU failures retried successfully on CPU.
- Follow-up: [Photo tuning and the deferred NVENC driver investigation](open_tickets.md) remain open.

## 2026-12-26 — Temporary output ownership (SO-4)
- Where: System Specification 11.2. Which temporary files may FormatForge remove after a crash?
- Author's answer: Approved as proposed. Use `photo.<unique-id>.ffpart.jpg` beside the final output, and clean up only files the run log marks as abandoned. Write the run log entry before creating the temporary file.
- Status: Resolved by the author. Backend tests passed with a terminated child process. [Full restart checks](../end_to_end_checks.md#crash-recovery) await integration.

## 2026-12-26 — Rotated output dimensions (SO-5)
- Where: System Specification 11.1. How should conversion and verification handle EXIF orientation?
- Author's answer: Approved with the displayed-size route. Apply the EXIF orientation to the pixels, clear the rotation tag, and report the displayed dimensions. Do not keep the raw stored size with the tag, since WebP and AVIF viewers don't apply it consistently. Read the orientation tag before resizing so the displayed dimensions are correct.
- Status: Resolved by the author. Backend tests covered all eight orientations and resizing. [GUI checks](../end_to_end_checks.md#photo-orientation) await integration.

## 2026-12-26 — Publish the Block 4 follow-up
- Where: [PR #18](https://github.com/CptVedant/Format_Forge/pull/18), feat/scanning-output-planning.
- Decision: The author approved pushing bfd6ebe and 19a5875 to the existing branch.
- Verification: GitHub's branch and pull request head both resolved to 19a5875 after the push. Merge remains a separate author decision.

## 2026-12-26 — Block 4 planner checks
- Where: FR-19, FR-35, FR-40, FR-70 through FR-72 and FR-80. See tests/test_planner.py.
- Verified: The planner produced repeatable names, restarted folder numbering, widened past 999, flagged missing fields, handled collisions and rejected path escapes. The full suite passed 71 tests on each of Python 3.11.18 and 3.14.2 at the handoff.
- Follow-up: [Compare preview, Dry run and actual output](open_tickets.md#2026-12-26--verify-names-from-preview-through-conversion) when the GUI and workers are connected.

## 2026-12-05 — Creation-time failure policy (SO-3)
- Where: FR-20 and System Specification 11.3.
- Decision: Keep the verified output, count it as converted and warn in the log and Status tab if copying creation time fails.
- Status: answered by author. End-to-end verification is in [open tickets](open_tickets.md).

## 2026-12-05 — Naming token spellings and specialised fields
- Where: SRS Appendix B, FR-69, FR-70 and OD-9. System Specification Section 5.
- Decision: Use displayed field names as tokens and assign distinct names for the date variants. Keep rating, colour label, categories, frame index and frame count visible. Render missing values as `unknown`.
- Status: answered by author

## 2026-12-04 — Rename-only launch Default
- Type: decision
- Where: SRS FR-61 through FR-64, OD-6. System Specification Section 5.
- Decision: Launch on `Default`, which uses the same settings as `Renaming batch picture`. It keeps the source format, writes renamed copies to the output folder, and leaves source files untouched.
- Status: answered by author

## 2026-12-04 — Full appearance palettes
- Type: decision
- Where: SRS FR-93 and FR-102. System Specification Section 5.
- Decision: Apply the full Blue, Indigo and Teal palettes, including backgrounds, text and borders. The author will update the SRS.
- Status: answered by author

## 2026-12-04 — Installed FFmpeg option checks
- Type: decision
- Where: SRS FR-13, FR-74 and OD-1. System Specification Section 10, SO-1.
- Verification: FFmpeg build `2026-09-21-git-a9cbcc2bbb-full_build-www.gyan.dev` encoded and decoded generated test images.

| Format | Observed behavior |
| --- | --- |
| JPEG | MJPEG accepted and decoded at both ends of the specified `-q:v` range of 2–31. The app's 1–100 quality scale requires a mapping. |
| WebP | libwebp reports native quality 0–100 and encoded at 0, 70, 80 and 100. Quality 100 alone changed the RGB pixels. Adding `-lossless 1` preserved them exactly. |
| AVIF | libsvtav1 reports CRF 0–63. CRF 0 alone changed decoded pixels. `-svtav1-params lossless=1` preserved the tested YUV 4:2:0 samples exactly. av1_nvenc reports CQ 0–63, with 0 meaning automatic, and worked at CQ 36 on a 512 × 512 image. |
| PNG | Effort 0 and 9 both preserved RGB pixels exactly. On the test image, 10 produced the same file as 9. The app keeps the explicit 0–9 effort scale. |

- Status: Command checks complete. Photo tuning, encoder implementation and NVENC lossless are tracked in [the open ticket log](open_tickets.md).

## 2026-12-04 — Built-in preset settings and rename-only output
- Type: decision
- Where: SRS FR-61 through FR-64, OD-6. System Specification Sections 5 and 10.
- Decision: Rename-only writes renamed copies to the output folder, keeps the source format, and leaves source files untouched. The author supplied the following settings for the four built-ins.

| Preset | Format | Quality or effort | Background |
| --- | --- | --- | --- |
| Renaming batch picture | Same as source | No re-encode | Not applicable |
| Pic for web | WebP | 80 | Not applicable |
| High compression | AVIF | 45 | Not applicable |
| Moderate compression | WebP | 70 | Not applicable |

- Status: answered by author. Launch Default and FFmpeg verification remain in `comms.md`.

## 2026-12-04 — Format-specific quality maxima
- Type: decision
- Where: SRS FR-13 and FR-74, OD-1. System Specification Section 10, SO-1.
- Decision: The maximum for each control follows the maximum supported by that format. PNG has a separate compression effort control. Balanced remains provisionally 75 until photo testing.
- Status: answered by author. Exact ranges, mappings and lossless settings still need SO-1 verification.

## 2026-12-04 — Preset management dialog
- Type: decision
- Where: SRS FR-64, OD-7. System Specification Sections 4 and 5.
- Decision: The rename control opens a dialog. From top to bottom it has a **Rename** heading, a new-name field, space for a duplicate-name error, and a saved-preset list with a delete action on each item.
- Status: answered by author

## 2026-12-04 — Blue, Indigo and Teal palette values
- Type: decision
- Where: SRS FR-93 and FR-102. System Specification Section 5.
- Decision: The author supplied the following Light and Dark values. Application of non-action colours is tracked separately in `comms.md`.

| Token | Blue Light | Blue Dark | Indigo Light | Indigo Dark | Teal Light | Teal Dark |
| --- | --- | --- | --- | --- | --- | --- |
| `bg_main` | `#F4F7FB` | `#0E1624` | `#F5F5FC` | `#111022` | `#F2F9F8` | `#0C1C1B` |
| `bg_card` | `#E6EEF8` | `#172338` | `#EAE9F8` | `#1C1A36` | `#E1F1EF` | `#152B29` |
| `accent` | `#2563EB` | `#3B82F6` | `#4F46E5` | `#6366F1` | `#0D9488` | `#14B8A6` |
| `accent_hover` | `#1D4ED8` | `#2563EB` | `#4338CA` | `#4F46E5` | `#0F766E` | `#0D9488` |
| `text_main` | `#0F172A` | `#F8FAFC` | `#131126` | `#F8F8FC` | `#0F2422` | `#F4FBFB` |
| `text_muted` | `#475569` | `#94A3B8` | `#524E73` | `#9B96BD` | `#4A6B68` | `#8FB3AF` |
| `border` | `#CBD5E1` | `#283956` | `#D2D0EE` | `#2F2C54` | `#C4E0DD` | `#244441` |

- Status: answered by author for the supplied values

## 2026-12-04 — Supported formats and named built-in presets
- Type: decision
- Where: SRS FR-61 through FR-64, OD-6. System Specification Section 5.
- Decision: The author confirmed JPEG, PNG, AVIF and WebP as the initial output formats. The named built-ins are `Renaming batch picture` (rename only, without compression or conversion), `Pic for web` (compression), `High compression` (AVIF) and `Moderate compression` (WebP).
- Status: answered by author. Preset settings are recorded above. The launch preset is tracked in `comms.md`.

## 2026-12-04 — Provisional Balanced quality
- Type: decision
- Where: SRS FR-13, OD-1. System Specification Section 10.
- Decision: The author delegated the starting value. Balanced starts at 75 on the internal 1–100 scale. This is a baseline for photo tests, and individual encoders will have their own mappings.
- Status: answered by author. Final tuning is tracked in [the open ticket log](open_tickets.md).

## 2026-12-04 — Duplicate saved preset names
- Type: decision
- Where: SRS FR-64, OD-7.
- Decision: Saving a preset with an existing name returns an error and preserves the existing preset.
- Status: answered by author

## 2026-12-04 — Warm neutral and Terracotta palette
- Type: decision
- Where: SRS FR-93 and FR-102. System Specification Section 5.
- Decision: The author supplied these Light and Dark palette values.

| Token | Light | Dark |
| --- | --- | --- |
| `bg_main` | `#FAF6F0` | `#1E1B18` |
| `bg_card` | `#F0E7DB` | `#2A2521` |
| `accent` (Terracotta) | `#D96B43` | `#E07A5F` |
| `accent_hover` (Terracotta) | `#C05832` | `#C8644A` |
| `text_main` | `#2C2520` | `#F4EFEA` |
| `text_muted` | `#7A6F67` | `#A69B92` |
| `border` | `#DFD3C3` | `#3D3630` |

- Status: answered by author
