# FormatForge 1.0

FormatForge 1.0 accepts JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF inputs. HEIC and HEIF are not supported in v1.

**Batch rename and convert photos locally on Windows x64.** Drop a folder
of photos, preview every destination and make smaller copies while keeping
your folder structure. FormatForge processes your images on your computer.

[Windows setup and removal](setup.md) · [Release notes](RELEASE_NOTES.md) · [Project repository](https://github.com/CptVedant/Format_Forge)

## First batch

1. Extract the complete ZIP, run **Install.bat** and launch **FormatForge\FormatForge.exe**.
   Setup downloads FFmpeg and FFprobe only when needed.
2. On **Input**, drop files or a folder. Use **Add files** or **Add folder**
   if drag and drop is unavailable.
3. On **Output**, choose a format, an output folder and a filename pattern.
   Insert fields to build names. The default `{Filename}` keeps the original stem.
4. Select **Dry run**. Check the proposed paths and resolve existing files
   with Skip, Rename or Ask. Review again if the destination changes.
5. Select **Convert**. On **Status**, open **Show FFmpeg output** to inspect
   the encoder, process ID, exit code, retries and verification.

## Choose an output

| Format | Default | Use it for |
| --- | --- | --- |
| WebP | Quality 75 | Smaller files for sharing. Quality 100 selects lossless encoding. |
| JPEG | Quality 85 | Broad compatibility. Pick a white or black background for transparency. |
| PNG | Effort 6 | Lossless images with transparency. Higher effort spends more time compressing. |
| AVIF | Quality 50 | Compact photos. Quality 100 uses CPU encoding and checks decoded 8-bit pixels. |
| Original | Byte-for-byte copy | Rename and organise files with all original metadata intact. |

Keep a backup and check sample outputs. PNG can exceed the input-based
space estimate. Start with one worker. Higher worker counts are experimental.

### Camera information

Conversions orient pixels for display. JPEG, PNG and WebP try to retain
Make, Model and DateTimeOriginal. In [tests](docs/end_to_end_checks.md#photo-corpus) with six realme 9 5G Speed Edition JPEGs, Canon and Nikon JPEGs and four re-saved Nikon files, JPEG, PNG and WebP kept all three fields. AVIF lost all three. The 27 clipboard JPEGs and 23 JPEGs supplied in a ZIP lacked these fields at import. All four formats dropped the normal Orientation tag on the six phone photos. Rotated phone photos remain untested. Other metadata, including GPS and editing history, may be lost.
Choose Original when
you need the source precision or all original tags.

### GPU assistance in 1.0

Select **GPU + CPU** on Output for JPEG, PNG or WebP when the Windows OpenCL
driver passes the startup test. JPEG uses GPU background blending and colour
conversion. WebP uses GPU colour conversion and chroma subsampling, or BGRA
packing at quality 100. PNG runs the lossless Paeth filter on the GPU.
FFmpeg finishes JPEG and WebP encoding and zlib compresses the PNG rows on
the CPU. Device transfer overhead can outweigh the work saved on small files.
Two workers can prepare images concurrently. Images over 32 megapixels and
unsupported source modes use CPU fallback. Settings shows device availability.
AVIF uses a separate NVENC probe for quality 1–99. Original copies bypass both.

## Develop and package

For source runs, install Python 3.11 or 3.14 with Tcl/Tk, install
`requirements.txt` in a virtual environment and launch `python main.py`.
The development runner checks the local ffmpeg/bin directory first.

For the standalone build use x64 Python 3.11, Visual Studio C++ build tools
and a Windows SDK. Run these commands from the repository root in cmd.exe.

```bat
py -3.11 -m venv .venv-build
set "BUILD_PYTHON=%CD%\.venv-build\Scripts\python.exe"
"%BUILD_PYTHON%" -m pip install -r requirements-build.txt
scripts\build.bat
```

The first build allows Nuitka to download its dependency scanner into
build/nuitka-cache. The build runs a withdrawn-window TkDND and PNG
smoke test before writing the ZIP and checksum under dist/. Run
`python -m pytest -q` with pytest installed under both Python versions.
See [Windows verification](docs/windows_setup.md) before distribution.

## Licence and components

FormatForge source code is © 2026 Vedant Parab, released under the
[MIT License](LICENSE). The Windows archive contains third-party components
with separate terms. See [NOTICE](NOTICE) and the archive's licenses folder.

Setup downloads [Gyan FFmpeg 9.0.2 Essentials](https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.2-essentials_build.zip)
separately if needed. That build reports GNU GPL version 3 or later via
`ffmpeg -L`. An existing FFmpeg installation may use different terms.

See the [component inventory](docs/components.md) for versions, licences and source links. Binary review remains open.
