"""FFmpeg image discovery for recursive imports (FR-07)."""

import json
import subprocess
from pathlib import Path

from app.config.config_manager import get_app_dir


class FfmpegRunner:
    """Keep the decoder invocation outside file traversal."""

    def __init__(self, executable: Path | str | None = None) -> None:
        bundled = get_app_dir() / "ffmpeg" / "bin" / "ffmpeg.exe"
        self.executable = executable or (bundled if bundled.is_file() else "ffmpeg")
        self.probe_executable = Path(self.executable).with_name("ffprobe" + Path(self.executable).suffix)

    def probe(self, path: Path) -> dict:
        """Read local stream information without relying on the filename."""
        result = subprocess.run(
            [
                self.probe_executable, "-v", "error", "-protocol_whitelist", "file",
                "-read_intervals", "%+#2", "-count_packets",
                "-show_entries", "stream=codec_type,nb_read_packets:format=format_name",
                "-of", "json", path.resolve(),
            ],
            capture_output=True, timeout=30, check=False,
        )
        return json.loads(result.stdout) if result.returncode == 0 else {}

    def can_decode(self, path: Path) -> bool:
        """Require one decoded frame, even when the input has no image suffix."""
        try:
            info = self.probe(path)
            streams = info.get("streams", [])
            if not streams or any(stream.get("codec_type") == "audio" for stream in streams):
                return False
            # A movie also has a decodable first frame. Keep animated image
            # demuxers and still images in containers such as AVIF.
            container = info.get("format", {}).get("format_name", "")
            if container not in {"gif", "apng", "webp", "webp_anim"}:
                if any(stream.get("nb_read_packets") == "2" for stream in streams):
                    return False
            # TIFF and other offset-based formats need seekable input.
            result = subprocess.run(
                [
                    self.executable, "-nostdin", "-v", "error", "-xerror",
                    "-protocol_whitelist", "file", "-i", path.resolve(),
                    "-map", "0:v:0", "-frames:v", "1", "-f", "framemd5", "-",
                ],
                capture_output=True, timeout=30, check=False,
            )
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            return False
        return result.returncode == 0 and any(
            line.startswith(b"0,") for line in result.stdout.splitlines()
        )
