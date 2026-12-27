import tkinter as tk
from app.gui.widgets.appearance_preview import button
from tkinter import ttk, simpledialog, messagebox
from app.config.presets import DEFAULT_PRESET_NAME, Preset
from app.gui.widgets.quality_control import choice


class PresetBar:
    def __init__(self, parent, output):
        self.output = output
        self.config = output.app.controller.config
        self.name = tk.StringVar(value=DEFAULT_PRESET_NAME)
        self.box = choice(parent, "Preset", self.name, [DEFAULT_PRESET_NAME])
        self.refresh()
        self.box.bind("<<ComboboxSelected>>", self.apply)
        button(parent, text="Save preset", command=self.save).pack(side="left", padx=6)
        button(parent, text="Manage", command=self.manage).pack(side="left")

    def refresh(self):
        store = self.config.presets
        self.items = store.builtin() | store.saved()
        self.box.configure(values=list(self.items), width=min(32, max(map(len, self.items))+2))

    def apply(self, event):
        settings = self.output.app.controller.apply_preset(self.output.settings(), self.items[self.name.get()])
        for key, var in self.output.variables.items():
            value = getattr(settings, key)
            var.set("Original" if value is None else value)
        self.name.set(self.box.get())

    def save(self):
        name = simpledialog.askstring("Save preset", "Preset name")
        if name:
            settings = self.output.settings()
            try:
                self.config.presets.add(name, Preset(settings.output_format, settings.quality,
                    settings.compression_effort, settings.naming_pattern, settings.jpeg_background))
                try:
                    self.config.save()
                except OSError:
                    self.config.presets.delete(name)
                    raise
                self.refresh()
                self.name.set(name.strip())
            except (ValueError, OSError) as error:
                messagebox.showerror("Save preset", str(error))

    def manage(self):
        dialog = tk.Toplevel(self.box)
        dialog.title("Rename")
        store = self.config.presets
        selected = tk.StringVar(value=self.name.get())
        ttk.Label(dialog, text="Rename").pack()
        entry = ttk.Entry(dialog, width=40)
        entry.pack()
        error = ttk.Label(dialog)
        error.pack()
        rows = ttk.Frame(dialog)
        rows.pack(fill="x")

        def update(old, new=None):
            saved = store.saved()
            try:
                if new is not None:
                    store.add(new, saved[old])
                store.delete(old)
                self.config.save()
            except (ValueError, OSError) as exc:
                if old not in store.saved():
                    store.add(old, saved[old])
                    if new:
                        store.delete(new)
                error.configure(text=str(exc))
                return
            self.refresh()
            self.name.set("")
            dialog.destroy()

        for name in store.saved():
            row = ttk.Frame(rows)
            row.pack(fill="x")
            ttk.Radiobutton(row, text=name, variable=selected, value=name).pack(side="left")
            ttk.Button(row, text="Delete", command=lambda key=name: update(key)).pack(side="right")
        ttk.Button(dialog, text="Rename selected", command=lambda: update(
            selected.get(), entry.get()) if selected.get() in store.saved() else
            error.configure(text="Select a saved preset")).pack()
