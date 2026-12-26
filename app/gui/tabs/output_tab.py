import os
import tkinter as tk
from tkinter import ttk
from dataclasses import asdict
from app.config.defaults import Settings
from app.gui.widgets.background_selector import background_selector
from app.gui.widgets.dry_run_table import DryRunTable
from app.gui.widgets.folder_row import folder_row
from app.gui.widgets.naming_editor import naming_editor
from app.gui.widgets.preset_bar import PresetBar
from app.gui.widgets.quality_control import choice, quality_control


def line(parent):
    frame = ttk.Frame(parent)
    frame.pack(fill="x", pady=5)
    return frame


class OutputTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        self.app = app
        self.destination = tk.StringVar()
        self.variables = {}
        for key, value in asdict(Settings()).items():
            if key != "appearance":
                factory = tk.IntVar if isinstance(value, int) else tk.StringVar
                self.variables[key] = factory(value=value or "Original")
        self.presets = PresetBar(line(self), self)
        self.formats = line(self)
        naming_editor(line(self), self.variables["naming_pattern"], app.controller.naming_fields())
        folder_row(line(self), self.destination)
        policies = line(self)
        choice(policies, "Existing files", self.variables["existing_file_policy"], ["Skip", "Rename", "Ask"])
        choice(policies, "Workers • experimental above 1", self.variables["worker_count"],
               list(range(1, (os.cpu_count() or 1)+1)))
        self.preview = ttk.Label(self, text="Add photos on Input", wraplength=830)
        self.preview.pack(anchor="w", pady=6)
        review = line(self)
        ttk.Button(review, text="Dry run", command=app.review).pack(side="left")
        for policy in ("Skip", "Rename"):
            ttk.Button(review, text=policy+" selected conflicts",
                       command=lambda action=policy: app.resolve(action)).pack(side="left", padx=5)
        actions = ttk.Frame(self)
        actions.pack(side="bottom", fill="x")
        self.convert = ttk.Button(actions, text="Convert", command=app.launch, state="disabled")
        self.convert.pack(side="right")
        ttk.Button(actions, text="Details", command=lambda: app.tabs.select(app.status)).pack(side="right")
        self.open = ttk.Button(actions, text="Open output folder", command=app.open_folder, state="disabled")
        self.open.pack(side="left")
        self.table = DryRunTable(self)
        for var in [self.destination, *self.variables.values()]:
            var.trace_add("write", self.changed)

    def settings(self):
        values = {key: var.get() for key, var in self.variables.items()}
        if values["output_format"] == "Original":
            values["output_format"] = None
        return Settings(**values)

    def changed(self, *args):
        self.app.invalidate()
        fmt = self.variables["output_format"].get()
        transparent = bool(self.app.batch and self.app.batch.transparent)
        if getattr(self, "mode", None) != (fmt, transparent):
            self.mode = fmt, transparent
            for child in self.formats.winfo_children():
                child.destroy()
            choice(self.formats, "Format", self.variables["output_format"],
                   ["Original", "JPEG", "PNG", "WebP", "AVIF"])
            quality_control(self.formats, self.variables, fmt)
            if fmt == "JPEG" and transparent:
                background_selector(self.formats, self.variables["jpeg_background"])
