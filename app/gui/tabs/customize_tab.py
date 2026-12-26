from tkinter import ttk


class CustomizeTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        ttk.Label(self, text="Customize • Coming in a future release").pack(expand=True)
