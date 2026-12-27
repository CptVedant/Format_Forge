# Windows standalone acceptance

Use a disposable Windows 10 or 11 x64 account. Record the Windows version,
ZIP hash, test date and per-file results. Repeat on the other OS. Keep all
fixtures outside the extracted application and use test photos only.

## Automated checks

1. From the repository root run `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tests\manual\setup_checks.ps1 -FixtureZip build\ffmpeg-check.zip` with the exact Gyan archive linked in [setup.md](../setup.md) saved at that path. The test uses a temporary LocalAppData directory and substitutes an in-memory PATH writer. It validates the pinned digest, runs the real tools, repeats setup and checks removal with a later unrelated entry. Omit the fixture argument for the tamper case alone.
2. Build with scripts/build.bat. Any nonzero exit stops packaging. The embedded `--self-test` opens a withdrawn Tk window, registers a drop target and decodes a generated PNG thumbnail. A successful exit is required before creating the archive.
3. Extract the ZIP to a new folder containing spaces. In PowerShell use `(Start-Process -FilePath '.\FormatForge\FormatForge.exe' -ArgumentList '--self-test' -Wait -PassThru -WindowStyle Hidden).ExitCode`. Expect zero. Check that neither FFmpeg nor FFprobe is bundled.

4. With FFmpeg and FFprobe available, repeat step 3 with `-ArgumentList '--check-codecs'`. This converts a temporary bitmap to JPEG, PNG, WebP and AVIF on CPU and reopens each output. On hardware with both OpenCL and AV1 NVENC, repeat with `-ArgumentList '--check-codecs','--gpu'`. This diagnostic disables software retry so any failed hardware route returns a nonzero status.

## Clean account review

- [ ] Use a machine with no developer tools or Python. Check the first launch warning, document the publisher and confirm the missing-tool guidance.
- [ ] Record user and machine PATH. Run Install.bat. Inspect the installation record and validate both tools from a newly opened terminal. Run setup again and compare PATH. Confirm the machine scope is unchanged.
- [ ] Drop an individual file and a folder from Explorer. Compare relative groups and totals against the picker. Verify the picker filters out HEIC and HEIF. Drop a mixed folder and confirm only supported images appear.
- [ ] Select Original, copy to an empty folder and compare every output byte with its source. Convert a subset to JPEG, PNG, WebP and AVIF. Check the Status tab and review naming conflicts.
- [ ] Run Uninstall.bat and keep files once. Verify unrelated entries remain. Repeat from a fresh disposable account, confirm deletion and check that the recorded version alone disappears.
- [ ] Record native-codec licensing and source obligations, application licence and signing status before publishing.

For related decisions see docs/logs/open_tickets.md in the source checkout.
