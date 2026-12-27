# FormatForge 1.0

FormatForge copies, renames and converts photos locally on Windows x64.
Preview the names and resolve conflicts before writing a batch. Output
formats include JPEG, PNG, WebP and AVIF. Default starts at WebP quality 75. Original copies the source bytes. Multiple workers are experimental. CPU encoding works without an
NVIDIA GPU.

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

## Run the Windows review build

1. Compare the ZIP with its accompanying SHA-256 file using
   `Get-FileHash .\FormatForge-win64.zip -Algorithm SHA256`. Extract the
   whole ZIP to a writable folder. Keep the executable with its support files.
2. Run **Install.bat** as your normal Windows account. If FFmpeg and
   FFprobe already work on PATH, setup skips the download. Otherwise it
   downloads [Gyan FFmpeg 9.0.2 Essentials](https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.2-essentials_build.zip),
   verifies the pinned SHA-256 before extraction and adds the bin directory
   to your user PATH. A checksum failure stops setup. Keep the scripts folder
   beside the two batch files. Setup uses Windows PowerShell with a
   process-local RemoteSigned policy. Managed Windows policy can block it.
3. Open **FormatForge\FormatForge.exe** from a new Explorer session. The
   standalone folder includes Python. Windows SmartScreen may warn about
   an unsigned build. Check its origin and checksum before deciding to run it.
4. Choose **Add files** or **Add folder**, or drop photos onto Input.
   Go to Output, choose a separate destination, review the Dry run and
   select Convert. An existing-file conflict can be skipped or renamed.
   Use Status to check failures and warnings.

Keep a backup. Check sample results before relying on a batch. Conversions
can discard metadata and use an 8-bit intermediate for HEIF. Free-space
estimates can be low for PNG. This review build is supplied as is.

## Remove setup changes

Close the app and run **Uninstall.bat**. It reads
`%LOCALAPPDATA%\FormatForge\install-record.json`, removes the PATH entry
added by setup and asks before deleting the versioned FFmpeg directory.
Answer **N** to keep those files. An independently installed FFmpeg stays
under your control. Remove the extracted application folder separately
after saving any settings or logs you want to keep.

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
build/nuitka-cache. The build runs a withdrawn-window TkDND and HEIF
smoke test before writing the ZIP and checksum under dist/. Run
`python -m pytest -q` with pytest installed under both Python versions.
See [Windows verification](docs/windows_setup.md) before distribution.

[FFmpeg](https://ffmpeg.org/) and FFprobe are separate dependencies.
See [NOTICE](NOTICE) and [licensing status](LICENSE).
