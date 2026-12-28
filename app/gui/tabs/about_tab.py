import webbrowser
from tkinter import ttk

from app.gui.widgets.appearance_preview import button, card, paragraph


class AboutTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        ttk.Label(self, text="FormatForge 1.0", style="Title.TLabel").pack(anchor="w", pady=(4, 10))
        ttk.Label(self, text="Rename and convert photo collections on your PC.",
                  style="Strong.TLabel").pack(anchor="w", pady=(0, 22))
        purpose = card(self)
        paragraph(purpose, "From camera roll to shared folder", True)
        paragraph(purpose, "Make smaller copies for sharing while keeping your originals and folder structure. "
                  "Combine naming fields, number photos within each folder and use Dry run to review "
                  "names and conflicts before writing files.")
        tools = card(self)
        paragraph(tools, "What stays in a copy", True)
        paragraph(tools, "Original copies every byte. JPEG, PNG and WebP try to keep the camera make, "
                  "model and capture date. AVIF can lose all three. Other metadata may be lost. "
                  "HEIC and HEIF are unsupported in v1.")
        paragraph(tools, "Hardware acceleration", True)
        paragraph(tools, "OpenCL helps prepare JPEG, WebP and PNG images for CPU compression. "
                  "NVENC encodes AVIF at quality 1–99. Failed GPU jobs retry on CPU. "
                  "Check Settings for available hardware and Status for each file’s encoder.")
        ttk.Label(self, text="© 2026 Vedant Parab  ·  MIT License  ·  Powered by Pillow and FFmpeg",
                  style="Strong.TLabel").pack(anchor="w", pady=(6, 4))
        ttk.Label(self, wraplength=740, text="Install.bat downloads FFmpeg 9.0.2 Essentials from www.gyan.dev when needed.").pack(anchor="w")
        button(self, text="Visit ffmpeg.org", command=lambda: webbrowser.open("https://ffmpeg.org/")).pack(
            anchor="w", pady=12)
