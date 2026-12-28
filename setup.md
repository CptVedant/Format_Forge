# Set up FormatForge 1.0 on Windows

FormatForge 1.0 accepts JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF inputs. HEIC and HEIF are not supported in v1.

## Check and extract the download

Use a Windows x64 account with permission to write to the destination. Download
`FormatForge-1.0.0-win64.zip` and its matching `.zip.sha256` file to the same
folder. In PowerShell, open that folder and run

```powershell
$archive = '.\FormatForge-1.0.0-win64.zip'
$expected = ((Get-Content -LiteralPath "$archive.sha256" -Raw) -split '\s+')[0]
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $expected) {
    throw 'Checksum mismatch. Check the download before continuing.'
}
Expand-Archive -LiteralPath $archive -DestinationPath .\FormatForge-1.0.0
```

Open `FormatForge-1.0.0\FormatForge`. Keep the entire extracted folder together.
The inner `FormatForge` folder contains the executable and its Python runtime.

## Install the conversion tools

1. Run **Install.bat** as your normal user. Setup checks for working copies of
   both FFmpeg and FFprobe on PATH. If it finds both, it skips the download.
2. If needed, setup downloads [FFmpeg 9.0.2 Essentials](https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.2-essentials_build.zip),
   checks its SHA-256 digest and extracts it under
   `%LOCALAPPDATA%\FormatForge\ffmpeg\9.0.2`. It adds the bin folder to your
   user PATH and records the change in `%LOCALAPPDATA%\FormatForge\install-record.json`.
3. Open a fresh terminal and run `ffmpeg -version` and `ffprobe -version`.
   Launch **FormatForge\FormatForge.exe**. If an existing session still uses
   the previous PATH, sign out and back in.

## Check your first conversion

Add one photo on **Input**. On **Output**, choose WebP and an empty destination.
Select **Dry run**, check the proposed name, then **Convert**. Open the result
and compare it with the original. **Status → Show FFmpeg output** shows the
encoder, process ID, exit result and verification for the job.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| A download fails its checksum | Stop setup. Check the release source and archive version. |
| PowerShell blocks setup | The launcher uses a process-local RemoteSigned policy. Follow your organisation's software policy or use an existing approved FFmpeg installation. |
| Windows shows an unknown publisher | This build is unsigned. Check the download source and hash before running it. |
| GPU control is disabled | Check Settings for the detected OpenCL or NVENC capabilities. AVIF at quality 100 uses CPU. |
| Dropping files is unavailable | Use Add files or Add folder. Keep the native libraries alongside the executable. |
| Output is larger than expected | PNG effort controls compression work. Allow room for expanded images and temporary files. |

## Update or remove

Close FormatForge. Back up settings and logs from the executable folder or
`%APPDATA%\FormatForge` when the application folder was read-only. Extract
updates into a fresh folder. Keep the previous copy until you verify the new one.

Run **Uninstall.bat** to remove the user PATH entry that setup added. Answer
**Y** only if you also want to delete the recorded FFmpeg folder and its
contents. **N** keeps the files and clears the setup record. Independently
installed tools stay in place. Remove the extracted application folder separately.
