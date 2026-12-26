import tkinter as tk
from tkinter import ttk
from dataclasses import asdict
from app.config.appearance import AppearanceSettings
from app.gui.widgets.quality_control import choice
from app.gui.widgets.appearance_preview import apply_style


class SettingsTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        config = app.controller.config
        fields = {}
        for key, values in {
            "theme": ["System", "Light", "Dark"], "accent": ["Terracotta", "Blue", "Indigo", "Teal"],
            "motion": ["Follow system", "On", "Reduced"], "text_size": ["Standard", "Large"]
        }.items():
            row = ttk.Frame(self)
            row.pack(fill="x", pady=8)
            fields[key] = tk.StringVar(value=getattr(config.settings.appearance, key))
            choice(row, key.replace("_", " ").title(), fields[key], values)

        def save():
            config.settings.appearance = AppearanceSettings(**{k: v.get() for k, v in fields.items()})
            apply_style(app, config.settings.appearance)
            app.save()

        def reset():
            for key, value in asdict(AppearanceSettings()).items():
                fields[key].set(value)
            save()

        ttk.Button(self, text="Apply and save", command=save).pack(anchor="w")
        ttk.Button(self, text="Reset appearance", command=reset).pack(anchor="w")
