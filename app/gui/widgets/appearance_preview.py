from tkinter import ttk
from app.config.appearance import PALETTES
import customtkinter as ctk


def apply_style(root, appearance):
    ctk.set_appearance_mode(appearance.theme)
    index = int(ctk.get_appearance_mode() == "Dark")
    colors = {key: pair[index] for key, pair in PALETTES[appearance.accent].items()}
    bg, card, fg = colors["bg_main"], colors["bg_card"], colors["text_main"]
    root.configure(fg_color=bg)
    style = ttk.Style(root)
    style.theme_use("clam")
    size = 13 if appearance.text_size == "Large" else 10
    style.configure(".", background=bg, foreground=fg, fieldbackground=card,
                    font=("Segoe UI", size), bordercolor=colors["border"])
    style.configure("TButton", background=card, padding=7)
    style.configure("TNotebook.Tab", padding=(16, 9))
    style.map("TNotebook.Tab", background=[("selected", colors["accent"])])
    style.configure("Treeview", rowheight=size*3, background=card)
    style.configure("Photos.Treeview", rowheight=80)
    style.map("Treeview", background=[("selected", colors["accent"])], foreground=[("selected", fg)])
    style.configure("Horizontal.TProgressbar", background=colors["accent"])
