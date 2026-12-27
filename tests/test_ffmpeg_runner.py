"""Image discovery boundaries for the external runner (FR-07, FR-53)."""

import subprocess
from concurrent.futures import CancelledError
from pathlib import Path
from queue import Queue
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
    runner = FfmpegRunner(console=Queue())
    with patch("app.core.external.ffmpeg_runner.subprocess.Popen") as launch:
        process = launch.return_value
        process.poll.return_value = None

        def cancel(timeout: float) -> tuple[bytes, bytes]:
            runner.terminate_all()
            return b"", b""

        process.communicate.side_effect = cancel
        with pytest.raises(CancelledError):
            runner.run(["-c:v", "png"], source=Path("cancel.jpg"))
        assert "started" in runner.console.get_nowait()
        assert "cancelled" in runner.console.get_nowait()
        process.kill.assert_called_once()
        with pytest.raises(CancelledError):
            runner.probe(Path("a.png"))
        launch.assert_called_once()


@pytest.mark.parametrize("exit_code", [0, 1])
def test_encoding_console_tracks_process(exit_code):
    runner = FfmpegRunner(console=Queue())
    with patch("subprocess.Popen") as launch:
        child = launch.return_value
        child.pid = 4321
        child.returncode = child.poll.return_value = exit_code
        child.communicate.return_value = (b"", b"")
        runner.run(["-c:v", "av1_nvenc"], source=Path("sample.jpg"))
    start = runner.console.get_nowait()
    end = runner.console.get_nowait()
    assert "sample.jpg" in start and "av1_nvenc" in start and "PID 4321" in start
    assert "started" in start and "PID 4321" in end
    assert f"exited with code {exit_code}" in end
    assert not runner._active


def test_console_timeout_waits_for_exit():
    runner = FfmpegRunner(console=Queue())
    with patch("subprocess.Popen") as launch:
        child = launch.return_value
        child.pid = 456
        child.returncode = -1
        child.communicate.side_effect = [subprocess.TimeoutExpired("ffmpeg", 1), (b"", b"")]
        with pytest.raises(subprocess.TimeoutExpired):
            runner.run(["-c:v", "png"], source=Path("slow.jpg"), timeout=1)
        child.kill.assert_called_once()
        assert child.communicate.call_count == 2
        assert "started" in runner.console.get_nowait()
        assert "timed out | exited with code -1" in runner.console.get_nowait()
        assert not runner._active
