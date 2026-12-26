from tkinter import ttk
from app.gui.widgets.field_picker import field_picker


def naming_editor(parent, pattern, groups):
    ttk.Label(parent, text="Filename").pack(side="left")
    entry = ttk.Entry(parent, textvariable=pattern)
    entry.pack(side="left", expand=True, fill="x", padx=8)
    ttk.Menubutton(parent, text="Insert field", menu=field_picker(entry, groups)).pack(side="left")
