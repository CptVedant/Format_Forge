import os
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from app.gui.widgets.appearance_preview import button
from dataclasses import asdict
from app.config.defaults import Settings
from app.gui.widgets.background_selector import background_selector
from app.gui.widgets.dry_run_table import DryRunTable
from app.gui.widgets.folder_row import folder_row
from app.gui.widgets.naming_editor import naming_editor
from app.gui.widgets.preset_bar import PresetBar
from app.config.presets import FORMAT_DEFAULTS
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
        ttk.Label(self, text="Output", style="Title.TLabel").pack(anchor="w", pady=(0, 6))
        self.presets = PresetBar(line(self), self)
        self.presets.apply(None)
        self.formats = line(self)
        naming_editor(line(self), self.variables["naming_pattern"], app.controller.naming_fields())
        folder_row(line(self), self.destination)
        policies = line(self)
        choice(policies, "Existing files", self.variables["existing_file_policy"], ["Skip", "Rename", "Ask"])
        self.prefer_gpu = True
        self.use_gpu = tk.BooleanVar(self)
        self.device = ctk.CTkSwitch(policies, text="CPU", variable=self.use_gpu,
                                    width=126, command=self.select_device)
        self.device.pack(side="left", padx=20)
        choice(policies, "Workers (2+ experimental)", self.variables["worker_count"],
               list(range(1, (os.cpu_count() or 1)+1)))
        self.preview = ttk.Label(self, text="Add photos on Input", wraplength=830, style="Strong.TLabel")
        self.preview.pack(anchor="w", pady=(12, 5))
        review = line(self)
        button(review, text="Dry run", command=app.review).pack(side="left")
        for policy in ("Skip", "Rename"):
            button(review, text=policy+" selected",
                       command=lambda action=policy: app.resolve(action)).pack(side="left", padx=5)
        actions = ttk.Frame(self)
        actions.pack(side="bottom", fill="x")
        self.convert = button(actions, text="Convert", primary=True, command=app.launch, state="disabled")
        self.convert.pack(side="right", padx=(10, 0))
        button(actions, text="Details", command=lambda: app.tabs.select(app.status)).pack(side="right")
        self.open = button(actions, text="Open output folder", command=app.open_folder, state="disabled")
        self.open.pack(side="left")
        self.table = DryRunTable(self)
        for var in [self.destination, *self.variables.values()]:
            var.trace_add("write", self.changed)
        self.variables["output_format"].trace_add("write", self.format_defaults)

    def select_device(self):
        self.prefer_gpu = self.use_gpu.get()
        self.device.configure(text=self.device_label())

    def device_label(self):
        if not self.use_gpu.get():
            return "CPU"
        return "GPU" if self.variables["output_format"].get() == "AVIF" else "GPU + CPU"

    def format_defaults(self, *args):
        fmt = self.variables["output_format"].get()
        if getattr(self, "mode", (None,))[0] == fmt:
            return
        preset = FORMAT_DEFAULTS.get(fmt)
        if preset and preset.quality is not None:
            self.variables["quality"].set(preset.quality)
        if preset and preset.compression_effort is not None:
            self.variables["compression_effort"].set(preset.compression_effort)

    def settings(self):
        values = {key: var.get() for key, var in self.variables.items()}
        if values["output_format"] == "Original":
            values["output_format"] = None
        return Settings(**values)

    def changed(self, *args):
        self.app.invalidate()
        fmt = self.variables["output_format"].get()
        supported = self.app.startup.supports_gpu(fmt, self.variables["quality"].get())
        self.use_gpu.set(supported and self.prefer_gpu)
        self.device.configure(state="normal" if supported else "disabled",
                              text=self.device_label())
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
