import sys
from tkinter import ttk, filedialog, TclError
from pathlib import Path
from app.core.file_ops import INPUT_PATTERNS
from app.gui.widgets.appearance_preview import button
from app.gui.widgets.thumbnail_grid import ThumbnailGrid


def enable_drop(widget, callback):
    """Load TkDND into the existing CTk interpreter only on Windows."""
    if sys.platform != "win32":
        return False
    try:
        from tkinterdnd2 import TkinterDnD, DND_FILES
        TkinterDnD._require(widget.winfo_toplevel())
        widget.drop_target_register(DND_FILES)
        widget.dnd_bind("<<Drop>>", callback)
    except (ImportError, RuntimeError, TclError, OSError, AttributeError):
        return False
    return True


class InputTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        self.app = app
        self.paths = []
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        for label, action in [
            ("Add files", self.pick_files),
            ("Add folder", lambda: self.add([filedialog.askdirectory()])),
            ("Remove selected", self.remove), ("Clear", lambda: self.scan([])),
            ("Go to Output", lambda: app.tabs.select(app.output))]:
            button(bar, text=label, command=action, primary=label == "Go to Output").pack(
                side="right" if label == "Go to Output" else "left", padx=4)
        self.count = ttk.Label(self, text="JPEG, PNG, GIF, BMP, TIFF, WebP and AVIF. HEIC/HEIF is unsupported in v1.")
        self.count.pack(anchor="w", pady=8)
        self.zone = ttk.Button(self, text="Drop files or folders here", style="Drop.TButton",
                               command=self.pick_files)
        self.zone.pack(fill="both", expand=True)
        self.listing = ThumbnailGrid(self)
        self.listing.master.pack_forget()
        if not enable_drop(self.zone, self.drop):
            self.zone.configure(text="Choose files here or use Add folder")
        else:
            enable_drop(self.listing, self.drop)

    def pick_files(self):
        self.add(filedialog.askopenfilenames(filetypes=[("Supported photos", INPUT_PATTERNS)]))

    def drop(self, event):
        if self.app.busy or self.app.closing:
            return "refuse_drop"
        try:
            paths = self.tk.splitlist(event.data)
        except TclError:
            return "refuse_drop"
        self.add(paths)
        return "copy"

    def add(self, paths):
        added = [Path(path) for path in paths if path]
        if added:
            self.scan(self.paths + added)

    def remove(self):
        selected = set(self.listing.selection())
        if selected:
            self.scan([item.path for item in self.app.batch.files if str(item.path) not in selected])

    def scan(self, paths):
        self.paths = paths
        self.app.invalidate()
        self.app.batch = None
        self.listing.clear()
        self.zone.pack_forget()
        self.count.configure(text="Scanning…")
        self.app.watch("scan", self.app.controller.import_paths(paths), self.loaded)

    def loaded(self, batch):
        self.app.batch = batch
        count = len(batch.files)
        unit = "photo" if count == 1 else "photos"
        self.count.configure(text=f"{count} {unit}    ·    {sum(batch.sizes)/1_000_000:.2f} MB")
        if not batch.files:
            self.count.configure(text="No supported photos. Choose JPEG, PNG, GIF, BMP, TIFF, WebP or AVIF.")
            self.listing.master.pack_forget()
            self.zone.pack(fill="both", expand=True)
        else:
            self.listing.master.pack(fill="both", expand=True, pady=8)
        self.listing.populate(batch, self.app.controller.thumbnails.request)
        if not self.app.output.destination.get() or self.app.output.destination.get() == getattr(self, "suggested", ""):
            self.suggested = str(batch.suggested_destination or "")
            self.app.output.destination.set(self.suggested)
        self.app.output.changed()
