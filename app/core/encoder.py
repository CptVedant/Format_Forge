"""Build, execute and verify one conversion (FR-09 through FR-15, FR-34)."""

import logging
import os
from io import BytesIO
from pathlib import Path
from subprocess import TimeoutExpired

from PIL import Image, ImageOps

from app.config.defaults import Settings
from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.exif_utils import camera_fields
from app.core.file_ops import needs_pillow_decode
from app.core.output_check import OutputError, OutputJournal, OutputVerifier, orientation, copy_camera_fields
from app.core.timestamp import TimestampCopier
from app.core.transparency import has_transparency, jpeg_filter
from app.core.validator import InputValidator
from app.core.gpu_pixels import FORMATS, GpuError, prepare_image

_logger = logging.getLogger(__name__)
_ROTATIONS = {
    2: "hflip", 3: "hflip,vflip", 4: "vflip", 5: "transpose=clock,hflip",
    6: "transpose=clock", 7: "transpose=clock,vflip", 8: "transpose=cclock",
}


def codec_options(settings: Settings, gpu: bool = False) -> list[str]:
    """FR-13, FR-74: map quality to native scales, keeping PNG effort separate."""
    fmt = settings.output_format
    if fmt == "PNG":
        InputValidator.validate_effort(settings.compression_effort)
        return ["-c:v", "png", "-compression_level", str(settings.compression_effort)]
    quality = settings.quality
    InputValidator.validate_quality(quality)
    if fmt == "JPEG":
        scale = 31 - round((quality - 1) * 29 / 99)
        return ["-c:v", "mjpeg", "-q:v", str(scale), "-pix_fmt", "yuvj444p"]
    if fmt == "WebP":
        # The pinned build accepted -quality but produced identical bytes
        # across the tested range. The stream quality control varied correctly.
        options = ["-c:v", "libwebp", "-q:v", str(quality)]
        if quality == 100:
            options += ["-lossless", "1"]
        return options
    if fmt == "AVIF":
        level = str(63 - round((quality - 1) * 62 / 99))
        if gpu and quality < 100:
            return ["-c:v", "av1_nvenc", "-pix_fmt", "yuv420p", "-rc", "vbr", "-cq", level, "-b:v", "0"]
        if quality == 100:
            # RGB -> YUV rounding is irreversible even with a lossless codec.
            return ["-c:v", "libaom-av1", "-pix_fmt", "gbrp", "-colorspace", "rgb",
                    "-color_range", "pc", "-crf", "0", "-cpu-used", "8", "-aom-params", "lossless=1"]
        options = ["-c:v", "libsvtav1", "-preset", "8", "-pix_fmt", "yuv444p"]
        return options + ["-crf", level]
    raise ValueError("Select a supported conversion format.")


class Encoder:
    """Use one runner per batch so cancellation covers retries (FR-39)."""

    def __init__(self, runner: FfmpegRunner | None = None) -> None:
        self.runner = runner or FfmpegRunner()
        self.verifier = OutputVerifier(self.runner)
        self.gpu_available = False
        self.pixel_gpu = False

    def detect(self) -> bool:
        """FR-09: require a working hardware encode, not just a listed device."""
        try:
            result = self.runner.run([
                "-nostdin", "-v", "error", "-f", "lavfi", "-i", "color=s=512x512",
                "-frames:v", "1", "-c:v", "av1_nvenc", "-cq", "36", "-f", "null", "-",
            ], timeout=5)
            self.gpu_available = result.returncode == 0 and not result.stderr
        except (TimeoutExpired, FileNotFoundError):
            self.gpu_available = False
        return self.gpu_available

    @staticmethod
    def build_command(source: Path, temp: Path, settings: Settings, *,
                      gpu: bool = False, size: tuple[int, int] | None = None) -> list[str | Path]:
        """SO-5: rotate pixels once before applying any requested dimensions."""
        filters = []
        # Compare at the same RGB boundary as the viewer, including JPEG decoding.
        use_pipe = needs_pillow_decode(source) or (settings.output_format == "AVIF" and settings.quality == 100)
        transform = None if use_pipe else _ROTATIONS.get(orientation(source))
        if transform:
            filters.append(transform)
        if size is not None:
            width, height = size
            if width <= 0 or height <= 0:
                raise ValueError("Select positive image dimensions.")
            filters.append(f"scale={width}:{height}")
        if settings.output_format == "JPEG":
            InputValidator.validate_background(settings.jpeg_background)
            if has_transparency(source):
                filters.append(jpeg_filter(settings.jpeg_background))
        args = [
            "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "pipe" if use_pipe else "file",
            "-noautorotate", "-i", "pipe:0" if use_pipe else source.resolve(), "-map", "0:v:0",
            "-frames:v", "1", "-map_metadata", "0",
        ]
        if filters:
            args += ["-filter:v:0", ",".join(filters)]
        args += codec_options(settings, gpu)
        if settings.output_format == "AVIF" and has_transparency(source):
            # AVIF uses a second monochrome image. SVT emits three planes,
            # so encode just the mask with the installed monochrome encoder.
            mask = [*filters, "alphaextract", "setparams=colorspace=bt709"]
            args += [
                "-map", "0:v:0", "-filter:v:1", ",".join(mask), "-frames:v:1", "1",
                "-c:v:1", "libaom-av1", "-pix_fmt:v:1", "gray",
                "-crf:v:1", "0", "-cpu-used:v:1", "8",
            ]
        if settings.output_format in ("JPEG", "PNG"):
            args += ["-update", "1"]
        # Only the run's exclusively reserved temporary file may be overwritten.
        if settings.output_format == "AVIF":
            # The installed AVIF muxer has no separate EXIF insertion option.
            fields = camera_fields(source)
            for key, label in ((271, "Make"), (272, "Model"), (36867, "DateTimeOriginal")):
                if key in fields:
                    args.extend(["-metadata", f"{label}={fields[key]}"])
        return [*args, "-y", temp.absolute()]

    @staticmethod
    def translate_error(error: str) -> str:
        """FR-47: keep technical diagnostics in the rotating log."""
        message = error.lower()
        if "no space" in message or "disk full" in message:
            return "The output drive is full. Free space and try again."
        if "permission denied" in message or "access is denied" in message:
            return "Cannot write the output. Choose a writable folder."
        if "unknown encoder" in message or "not found" in message:
            return "An encoder is missing. Run Install.bat and try again."
        if "invalid data" in message or "decoding" in message:
            return "Cannot read the image. Check the source file."
        return "Conversion failed. Check the image and see the log for details."

    def _attempt(self, source: Path, temp: Path, settings: Settings, gpu: bool) -> None:
        if gpu and settings.output_format in FORMATS:
            options = codec_options(settings)
            try:
                self.runner.check_cancelled()
                raw, dimensions, layout = prepare_image(source, settings)
                self.runner.check_cancelled()
                if layout == "PNG":
                    if self.runner.console is not None:
                        self.runner.console.put(f"{source.name} | PNG | OpenCL + zlib | app PID {os.getpid()} | encoded in process")
                    temp.write_bytes(raw)
                    self._verify_output(source, temp, settings, 0)
                    return
                args = ["-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "pipe",
                        "-f", "rawvideo", "-pix_fmt", layout, "-video_size", dimensions,
                        "-i", "pipe:0", "-frames:v", "1", *options, "-y", temp.absolute()]
                result = self.runner.run(args, source=source, input_data=raw)
            except (GpuError, OSError, MemoryError, SyntaxError) as exc:
                raise OutputError("GPU image preparation failed.") from exc
        else:
            result = self._run_standard(source, temp, settings, gpu)
        if result.returncode:
            raise OutputError(self.translate_error(result.stderr.decode("utf8", "replace")))
        self._verify_output(source, temp, settings, result.returncode)

    def _run_standard(self, source, temp, settings, gpu):
        args = self.build_command(source, temp, settings, gpu=gpu)
        if "pipe:0" in args:
            # Decode the primary item, including grids, without a disk sidecar.
            with Image.open(source) as original, BytesIO() as pixels:
                frame = ImageOps.exif_transpose(original).convert("RGBA")
                frame.info.clear()
                frame.save(pixels, format="PNG", compress_level=1)
                result = self.runner.run(args, source=source, input_data=pixels.getvalue())
        else:
            result = self.runner.run(args, source=source)
        return result

    def _verify_output(self, source, temp, settings, code):
        if settings.output_format == "AVIF" and settings.quality == 100:
            # This verifies the published 8-bit pixels, not only an intermediate plane.
            with Image.open(source) as original, Image.open(temp) as decoded:
                mode = "RGBA" if has_transparency(source) else "RGB"
                expected = ImageOps.exif_transpose(original).convert(mode)
                if decoded.size != expected.size or decoded.convert(mode).tobytes() != expected.tobytes():
                    raise OutputError("The CPU AVIF lossless check failed. Choose PNG to keep exact pixels.")
        if settings.output_format != "AVIF":
            copy_camera_fields(source, temp, settings.output_format)
        self.verifier.verify(source, temp, code)

    def retry_on_cpu(self, source: Path, temp: Path, settings: Settings) -> None:
        """FR-12: retry a failed hardware conversion once with the software codec."""
        _logger.warning("Retrying %s on CPU after GPU failure", source, exc_info=True)
        self._attempt(source, temp, settings, False)

    def encode_to_temp(self, source: Path, temp: Path, settings: Settings) -> None:
        try:
            self._encode_to_temp(source, temp, settings)
        except Exception as exc:
            if self.runner.console is not None:
                self.runner.console.put(f"{source.name} | {type(exc).__name__} | {exc}")
            raise
        if self.runner.console is not None:
            self.runner.console.put(f"{source.name} | {settings.output_format or 'Original copy'} verified")

    def _encode_to_temp(self, source: Path, temp: Path, settings: Settings) -> None:
        """FR-34: encode into a reserved file and verify before publication."""
        if settings.output_format is None:
            # Keep a large rename-only copy interruptible (FR-39).
            with source.open("rb") as original, temp.open("wb") as output:
                while chunk := original.read(1024 * 1024):
                    self.runner.check_cancelled()
                    output.write(chunk)
            if not self.verifier.check_exit_and_size(0, temp) or not self.verifier.decode_ok(temp):
                raise OutputError("The copied image could not be verified.")
            if self.verifier.dimensions(source) != self.verifier.dimensions(temp):
                raise OutputError("The copied dimensions changed.")
            return
        hardware = (self.pixel_gpu and settings.output_format in FORMATS) or (
            self.gpu_available and settings.output_format == "AVIF" and settings.quality < 100
        )
        try:
            self._attempt(source, temp, settings, hardware)
        except (OutputError, TimeoutExpired):
            if not hardware:
                raise
            self.runner.check_cancelled()
            if self.runner.console is not None:
                self.runner.console.put(f"{source.name} GPU failed, retrying on CPU.\n")
            self.retry_on_cpu(source, temp, settings)

    def convert(self, source: Path, target: Path, settings: Settings,
                journal: OutputJournal) -> tuple[str, ...]:
        """Publish a resolved plan row without replacing an existing output."""
        self.runner.check_cancelled()
        with journal.reserve(target) as temp:
            self.encode_to_temp(source, temp, settings)
            journal.check(target)
            journal.check_owned(temp)
            self.runner.check_cancelled()
            if os.name == "nt":
                temp.rename(target)
            else:
                os.link(temp, target)
                temp.unlink()
        return TimestampCopier.copy_times(source, target)
