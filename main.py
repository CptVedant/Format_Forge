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
            photo = Path(directory) / "sample.heic"
            Image.new("RGB", (48, 32), "orange").save(photo, format="HEIF")
            loader.request(photo)
            result = loader.results.get(timeout=30)
            if result.placeholder or result.image.size != (48, 32):
                raise RuntimeError("HEIF thumbnail failed")
    finally:
        loader.close()
        root.destroy()

if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        smoke_test()
    else:
        MainWindow().mainloop()
