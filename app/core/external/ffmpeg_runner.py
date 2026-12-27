"""FFmpeg image discovery for recursive imports (FR-07)."""

import json
import logging
import subprocess
from concurrent.futures import CancelledError
from pathlib import Path
from queue import Queue
from threading import Lock

from app.config.config_manager import get_app_dir


_logger = logging.getLogger(__name__)


class FfmpegRunner:
    """Own all FFmpeg and FFprobe calls for one batch (FR-39, FR-46)."""

    def __init__(self, executable: Path | str | None = None, *,
                 console: Queue[str] | None = None) -> None:
        self.console = console
        bundled = get_app_dir() / "ffmpeg" / "bin" / "ffmpeg.exe"
        self.executable = executable or (bundled if bundled.is_file() else "ffmpeg")
        self.probe_executable = Path(self.executable).with_name("ffprobe" + Path(self.executable).suffix)

        self._lock = Lock()
        self._active: set[subprocess.Popen] = set()
        self._cancelled = False

    def check_cancelled(self) -> None:
        """FR-39: stop file-only work at the same boundaries as process work."""
        if self._cancelled:
            raise CancelledError()

    def terminate_all(self) -> None:
        """FR-39: stop this batch and prevent a retry after cancellation."""
        with self._lock:
            self._cancelled = True
            for process in self._active:
                if process.poll() is None:
                    process.kill()

    def run(self, args: list[str | Path], *, probe: bool = False,
            source: Path | None = None, timeout: float = 300, input_data: bytes | None = None) -> subprocess.CompletedProcess:
        """FR-46, NFR-14: execute local commands without a shell."""
        command = [str(self.probe_executable if probe else self.executable), *map(str, args)]
        label = ""
        if self.console is not None and source is not None:
            codec = command[command.index("-c:v") + 1]
            stage = "OpenCL + CPU" if input_data is not None and "rawvideo" in command else (
                "GPU" if codec.endswith("_nvenc") else "CPU"
            )
            label = f"{source.name} | {Path(command[0]).name} | {codec} ({stage})"
        with self._lock:
            self.check_cancelled()
            process = subprocess.Popen(
                command, stdin=subprocess.PIPE if input_data is not None else subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            self._active.add(process)
        outcome = "interrupted"
        stderr = b""
        if label:
            label += f" | PID {process.pid}"
            self.console.put(f"{label} | started")
        try:
            try:
                if input_data is None:
                    stdout, stderr = process.communicate(timeout=timeout)
                else:
                    stdout, stderr = process.communicate(input=input_data, timeout=timeout)
            except subprocess.TimeoutExpired:
                outcome = "timed out"
                process.kill()
                stdout, stderr = process.communicate()
                _logger.error("Timeout %s exit=%s %s", command, process.returncode, stderr)
                raise
            _logger.info("%s exit=%s %s", subprocess.list2cmdline(command), process.returncode,
                         (stderr or b"").decode("utf8", "replace"))
            self.check_cancelled()
            outcome = "failed" if process.returncode else "completed"
            return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
        except CancelledError:
            outcome = "cancelled"
            raise
        finally:
            if process.returncode is None:
                process.kill()
                process.wait()
            if self.console is not None and stderr:
                self.console.put(stderr.decode("utf8", "replace"))
            with self._lock:
                self._active.discard(process)
            if label:
                self.console.put(f"{label} | {outcome} | exited with code {process.returncode}")

    def probe(self, path: Path) -> dict:
        """Read local stream information without relying on the filename."""
        result = self.run(
            [
                "-v", "error", "-protocol_whitelist", "file",
                "-read_intervals", "%+#2", "-count_packets",
                "-show_entries", "stream=codec_type,nb_read_packets,width,height:stream_side_data=rotation:format=format_name",
                "-of", "json", path.resolve(),
            ],
            probe=True, timeout=30,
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
            result = self.run(
                [
                    "-nostdin", "-v", "error", "-xerror",
                    "-protocol_whitelist", "file", "-i", path.resolve(),
                    "-map", "0:v:0", "-frames:v", "1", "-f", "framemd5", "-",
                ],
                timeout=30,
            )
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            return False
        return result.returncode == 0 and any(
            line.startswith(b"0,") for line in result.stdout.splitlines()
        )
