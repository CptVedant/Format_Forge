import tkinter as tk
from tkinter import ttk
from dataclasses import asdict
from app.config.appearance import AppearanceSettings
from app.gui.widgets.quality_control import choice
from app.gui.widgets.appearance_preview import apply_style, button, card, paragraph


class SettingsTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        config = app.controller.config
        ttk.Label(self, text="Appearance", style="Title.TLabel").pack(anchor="w", pady=(0, 6))
        fields = {}
        for key, values in {
            "theme": ["System", "Light", "Dark"], "accent": ["Terracotta", "Blue", "Indigo", "Teal"],
            "motion": ["Follow system", "On", "Reduced"], "text_size": ["Standard", "Large"]
        }.items():
            row = ttk.Frame(self)
            row.pack(fill="x", pady=8)
            fields[key] = tk.StringVar(value=getattr(config.settings.appearance, key))
            box = choice(row, key.replace("_", " ").title(), fields[key], values)
            row.winfo_children()[0].configure(width=14)
            box.configure(width=20)

        def save():
            config.settings.appearance = AppearanceSettings(**{k: v.get() for k, v in fields.items()})
            apply_style(app, config.settings.appearance)
            app.save()

        def reset():
            for key, value in asdict(AppearanceSettings()).items():
                fields[key].set(value)
            save()

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(12, 24))
        button(actions, text="Apply and save", command=save, primary=True).pack(side="left", padx=(4, 12))
        button(actions, text="Reset appearance", command=reset).pack(side="left")
        ttk.Label(self, text="System", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        system = card(self)
        status = app.startup
        device = status.pixel_device or status.gpu_name or ("NVIDIA GPU" if status.gpu_available else "CPU")
        paragraph(system, device, True)
        route = ("NVENC available for AVIF quality 1–99. AVIF quality 100 uses CPU."
                 if status.supports_gpu("AVIF", 75) else "AVIF GPU encoding unavailable. AVIF uses CPU.")
        pixels = ("JPEG, PNG and WebP • OpenCL GPU + CPU" if status.pixel_device
                  else "JPEG, PNG and WebP • CPU (OpenCL unavailable)")
        paragraph(system, pixels + "\n" + route)
