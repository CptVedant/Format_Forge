import sys
from app.gui.main_window import MainWindow


def smoke_test():
    """Run offline from the extracted folder, without probing a user's photos."""
    import tempfile
    from pathlib import Path
    from PIL import Image
    from app.core.thumbnails import ThumbnailLoader
    from app.gui.tabs.input_tab import enable_drop
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()
    loader = ThumbnailLoader()
    try:
        zone = ctk.CTkButton(root, text="Drop")
        if not enable_drop(zone, lambda event: "copy"):
            raise RuntimeError("TkDND registration failed")
        with tempfile.TemporaryDirectory() as directory:
            photo = Path(directory) / "sample.png"
            Image.new("RGB", (48, 32), "orange").save(photo, format="PNG")
            loader.request(photo)
            result = loader.results.get(timeout=30)
            if result.placeholder or result.image.size != (48, 32):
                raise RuntimeError("PNG thumbnail failed")
    finally:
        loader.close()
        root.destroy()

def check_codecs(require_gpu=False):
    """Exercise packaged encoders on a disposable photo with FFmpeg on PATH."""
    import tempfile
    from pathlib import Path
    from PIL import Image
    from app.config.defaults import Settings
    from app.core.encoder import Encoder
    from app.core.gpu_pixels import detect_gpu

    encoder = Encoder()
    if require_gpu and (detect_gpu() is None or not encoder.detect()):
        raise RuntimeError("This check requires OpenCL and NVENC.")
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "sample.bmp"
        Image.new("RGB", (512, 512), "orange").save(source)
        for fmt in ("JPEG", "PNG", "WebP", "AVIF"):
            target = source.with_suffix("." + fmt.lower())
            # A CPU retry would hide a broken GPU path in this diagnostic.
            encoder._attempt(source, target, Settings(output_format=fmt), require_gpu)
            with Image.open(target) as image:
                image.load()
                if image.format != fmt.upper() or image.size != (512, 512):
                    raise RuntimeError(f"Invalid {fmt} output")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        smoke_test()
    elif sys.argv[1:] in (["--check-codecs"], ["--check-codecs", "--gpu"]):
        check_codecs(require_gpu="--gpu" in sys.argv)
    else:
        MainWindow().mainloop()
