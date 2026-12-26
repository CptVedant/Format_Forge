import sys
from tkinter import ttk, filedialog, TclError
from pathlib import Path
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
            ("Add files", lambda: self.add(filedialog.askopenfilenames())),
            ("Add folder", lambda: self.add([filedialog.askdirectory()])),
            ("Remove selected", self.remove), ("Clear", lambda: self.scan([])),
            ("Go to Output", lambda: app.tabs.select(app.output))]:
            ttk.Button(bar, text=label, command=action).pack(side="left", padx=4)
        self.count = ttk.Label(self, text="Choose photos or a folder to begin.")
        self.count.pack(anchor="w", pady=8)
        self.zone = ttk.Button(self, text="Drop files or folders here", padding=40,
                               command=lambda: self.add(filedialog.askopenfilenames()))
        self.zone.pack(fill="both", expand=True)
        self.listing = ThumbnailGrid(self)
        if not enable_drop(self.zone, self.drop):
            self.zone.configure(text="Choose files here or use Add folder")
        else:
            enable_drop(self.listing, self.drop)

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
        self.count.configure(text=f"{len(batch.files)} photos   ·   {sum(batch.sizes):,} bytes")
        if not batch.files:
            self.zone.pack(fill="both", expand=True, before=self.listing.master)
        self.listing.populate(batch, self.app.controller.thumbnails.request)
        if not self.app.output.destination.get() or self.app.output.destination.get() == getattr(self, "suggested", ""):
            self.suggested = str(batch.suggested_destination or "")
            self.app.output.destination.set(self.suggested)
        self.app.output.changed()
