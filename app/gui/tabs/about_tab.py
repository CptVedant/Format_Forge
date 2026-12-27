import webbrowser
from tkinter import ttk

from app.gui.widgets.appearance_preview import button, card, paragraph


class AboutTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        ttk.Label(self, text="FormatForge 1.0", style="Title.TLabel").pack(anchor="w", pady=(4, 10))
        ttk.Label(self, text="Prepare a whole photo folder for sharing in one pass.",
                  style="Strong.TLabel").pack(anchor="w", pady=(0, 22))
        purpose = card(self)
        paragraph(purpose, "Why FormatForge", True)
        paragraph(purpose, "Preparing a photo collection for sharing can mean renaming hundreds of files by hand. "
                  "FormatForge lets you make smaller copies locally, keep your folder structure and "
                  "review every destination before writing a file.")
        tools = card(self)
        paragraph(tools, "Plan the batch", True)
        paragraph(tools, "Combine filename fields, number photos within each folder and use Dry run "
                  "to spot conflicts. Skip existing files or give new copies unique names.")
        paragraph(tools, "Choose how to encode", True)
        paragraph(tools, "OpenCL GPUs convert colours for JPEG and WebP and filter PNG rows. The CPU finishes compression. "
                  "NVENC encodes AVIF at quality 1–99. GPU failures retry on CPU. "
                  "Choose Original for a byte-for-byte copy. Conversion can discard metadata. "
                  "HEIF input uses an 8-bit intermediate.")
        ttk.Label(self, text="Powered by Pillow and FFmpeg", style="Strong.TLabel").pack(anchor="w", pady=(6, 4))
        ttk.Label(self, wraplength=740, text="Install.bat downloads FFmpeg 9.0.2 Essentials from www.gyan.dev when needed.").pack(anchor="w")
        button(self, text="Visit ffmpeg.org", command=lambda: webbrowser.open("https://ffmpeg.org/")).pack(
            anchor="w", pady=12)
