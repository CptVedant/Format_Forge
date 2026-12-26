"""Image discovery boundaries for the external runner (FR-07, FR-53)."""

import subprocess
from concurrent.futures import CancelledError
from pathlib import Path
from unittest.mock import patch

import pytest

from app.core.external.ffmpeg_runner import FfmpegRunner


@pytest.mark.parametrize("output", [
    b'{"streams":[{"codec_type":"audio"}]}',
    b'{"streams":[{"codec_type":"video","nb_read_packets":"2"}],"format":{"format_name":"avi"}}',
    b'invalid json',
])
def test_probe_invalid_input_skips_decode(output: bytes) -> None:
    """FR-07: avoid decoding audio, movies and broken probe results."""
    with patch("app.core.external.ffmpeg_runner.FfmpegRunner.run") as run:
        run.return_value = subprocess.CompletedProcess([], 0, stdout=output)
        assert not FfmpegRunner().can_decode(Path("sample"))
        run.assert_called_once()


def test_decode_timeout_skips_file() -> None:
    """FR-53: a stalled decoder must allow scanning to continue."""
    with patch("app.core.external.ffmpeg_runner.FfmpegRunner.run") as run:
        run.side_effect = [
            subprocess.CompletedProcess([], 0, stdout=b'{"streams":[{"codec_type":"video"}]}'),
            subprocess.TimeoutExpired("ffmpeg", 30),
        ]
        assert not FfmpegRunner().can_decode(Path("slow.png"))
        assert run.call_count == 2


def test_runner_cancel_stops_current_and_future_commands() -> None:
    """FR-39: terminate a tracked decoder and prevent further launches."""
    runner = FfmpegRunner()
    with patch("app.core.external.ffmpeg_runner.subprocess.Popen") as launch:
        process = launch.return_value
        process.poll.return_value = None

        def cancel(timeout: float) -> tuple[bytes, bytes]:
            runner.terminate_all()
            return b"", b""

        process.communicate.side_effect = cancel
        with pytest.raises(CancelledError):
            runner.run(["-version"])
        process.kill.assert_called_once()
        with pytest.raises(CancelledError):
            runner.probe(Path("a.png"))
        launch.assert_called_once()
