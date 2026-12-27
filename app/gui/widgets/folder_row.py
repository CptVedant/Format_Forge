from app.gui.widgets.appearance_preview import button
from tkinter import ttk, filedialog


def folder_row(parent, destination):
    def browse():
        folder = filedialog.askdirectory()
        if folder:
            destination.set(folder)

    ttk.Label(parent, text="Save to").pack(side="left")
    ttk.Entry(parent, textvariable=destination).pack(side="left", fill="x", expand=True, padx=8)
    button(parent, text="Browse", command=browse).pack(side="left")
