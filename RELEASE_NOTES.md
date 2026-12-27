# FormatForge 1.0.0 for Windows x64

FormatForge 1.0 accepts JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF inputs. HEIC and HEIF are not supported in v1.

FormatForge turns folders of photos into named, verified copies. Preview
the whole batch before writing files and keep the folder layout intact.

## Highlights

- Drag files and folders into a thumbnail gallery. Use naming fields,
  optional underscores and per-folder numbering to organise copies.
- Save presets and convert to WebP, JPEG, PNG or AVIF. Choose Original
  for identical file contents.
- Check GPU support in Settings. OpenCL assists JPEG, PNG and WebP.
  Compatible NVIDIA devices can encode AVIF at quality 1–99.
- Follow each conversion in Status with encoder names, process IDs, exit
  codes and verification. Failed GPU attempts can retry on CPU.

## Installation

Check **FormatForge-1.0.0-win64.zip** against the matching SHA-256 file.
Extract the entire folder and follow [setup.md](setup.md). The Windows
build includes Python. Setup checks for FFmpeg and FFprobe and can download
FFmpeg 9.0.2 Essentials separately.

## Known limitations

- Use Original for full metadata retention. AVIF can lose camera tags.
- Space estimates can be low, particularly for PNG. Multiple workers are experimental.
- If a drop target is unavailable, use the file or folder picker.
- After an interruption, recovery checks run when the next conversion
  starts in the affected destination. Keep source photos until you have
  checked the output.

## Licensing

FormatForge source code is © 2026 Vedant Parab under the [MIT License](LICENSE).
See the [component inventory](docs/components.md) for bundled software. Setup obtains
FFmpeg 9.0.2 Essentials (GPLv3 or later) separately. See [NOTICE](NOTICE).
This local review build awaits native component and legal review before publication.
