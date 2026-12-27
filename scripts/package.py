"""Stage only release files. The optional FFmpeg installation stays separate."""
import hashlib
import shutil
import subprocess
import sys
import tempfile
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
SOURCE = BUILD / "main.dist"


def stage(target):
    app = target / "FormatForge"
    shutil.copytree(SOURCE, app)
    if not (app / "FormatForge.exe").is_file():
        raise RuntimeError("Missing FormatForge.exe")
    for name in ("ffmpeg.exe", "ffprobe.exe", "settings.json"):
        if any(app.rglob(name)):
            raise RuntimeError(f"Unexpected runtime file: {name}")
    for name in ("Install.bat", "Uninstall.bat", "README.md", "setup.md", "RELEASE_NOTES.md", "NOTICE", "LICENSE"):
        shutil.copy2(ROOT / name, target)
    (target / "scripts").mkdir()
    shutil.copy2(ROOT / "scripts/setup.ps1", target / "scripts")
    (target / "docs").mkdir()
    shutil.copy2(ROOT / "docs/windows_setup.md", target / "docs")
    shutil.copy2(ROOT / "docs/components.md", target / "docs")
    runtime = Path(sys.base_prefix)
    licenses = target / "licenses"
    licenses.mkdir()
    shutil.copy2(runtime / "LICENSE.txt", licenses / "CPython.txt")
    for path in (runtime / "tcl").glob("*/license.terms"):
        shutil.copy2(path, licenses / (path.parent.name + ".txt"))

    # TkDND loads its DLL from the same directory as pkgIndex.tcl.
    for package in ("tkinterdnd2", "customtkinter", "Pillow", "darkdetect", "packaging"):
        dist = metadata.distribution(package)
        for entry in dist.files or ():
            name = entry.as_posix()
            if name.startswith("tkinterdnd2/tkdnd/win-x64/"):
                dest = app / entry
            elif "license" in entry.name.lower() or "copying" in entry.name.lower():
                dest = target / "licenses" / package / entry.name
            else:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dist.locate_file(entry), dest)
    for path in app.rglob("*"):
        if any(token in path.name.lower() for token in ("heif", "libde265", "x265")):
            raise RuntimeError(f"Unexpected v1 dependency: {path.name}")
    for pattern in ("tkinterdnd2/tkdnd/win-x64/*.dll",
                    "customtkinter/assets/themes/*.json"):
        if not any(app.glob(pattern)):
            raise RuntimeError(f"Missing runtime component: {pattern}")


def main():
    destination = ROOT / "dist"
    destination.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as work:
        target = Path(work) / "FormatForge"
        stage(target)
        subprocess.run([target / "FormatForge/FormatForge.exe", "--self-test"],
                       cwd=target, check=True, timeout=90)
        archive = Path(shutil.make_archive(str(destination / "FormatForge-1.0.0-win64"), "zip",
                                           work, "FormatForge"))
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
        print(archive, digest)


if __name__ == "__main__":
    main()
