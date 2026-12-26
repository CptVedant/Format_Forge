from tkinter import ttk


class AboutTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        ttk.Label(self, text="FormatForge", font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=16)
        ttk.Label(self, text="Copy or convert photographs locally with Pillow and FFmpeg.\n"
                  "Original copies preserve file bytes. Conversion can discard metadata.\n"
                  "HEIF conversion uses an 8-bit intermediate.").pack(anchor="w")
