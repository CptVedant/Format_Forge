"""SO-1 hardware-only diagnostic. Run explicitly with FORMATFORGE_NVENC_TEST=1.

PowerShell: $env:FORMATFORGE_NVENC_TEST="1"
.venv/Scripts/python.exe -m pytest -q -s tests/manual/test_nvenc_lossless_manual.py
"""

import hashlib
import os
from pathlib import Path

from PIL import Image

from app.config.defaults import Settings
from app.core.encoder import Encoder

__test__ = os.environ.get("FORMATFORGE_NVENC_TEST") == "1"

# The app routes 100 to CPU. Test the experimental device recipe directly,
# retaining the application's input and output options without a CPU retry.
ENCODE_ARGS = ["-c:v", "av1_nvenc", "-tune", "lossless", "-rc", "constqp", "-qp", "0"]


def test_nvenc_avif_lossless_roundtrip(tmp_path: Path) -> None:
    """SO-1, FR-13: any difference in decoded RGB fails the hardware probe."""
    source = tmp_path / "source.png"
    output = tmp_path / "hardware.avif"
    image = Image.new("RGB", (257, 129))
    image.putdata([(x % 256, y % 256, x * y % 256) for y in range(129) for x in range(257)])
    image.save(source)
    encoder = Encoder()
    args = encoder.build_command(source, output, Settings(output_format="AVIF", quality=99), gpu=True)
    start = args.index("-c:v")
    assert args[start + 1] == "av1_nvenc"
    args[start:args.index("-y")] = ENCODE_ARGS
    print("Hardware command:", args)
    result = encoder.runner.run(args)
    assert result.returncode == 0, result.stderr.decode("utf8", "replace")[-2000:]
    assert output.is_file() and output.stat().st_size
    with Image.open(output) as decoded:
        assert decoded.size == image.size
        expected = hashlib.sha256(image.tobytes()).hexdigest()
        actual = hashlib.sha256(decoded.convert("RGB").tobytes()).hexdigest()
        print("Source and decoded RGB SHA-256:", expected, actual)
        assert actual == expected, "Hardware lossless changed decoded pixels"
