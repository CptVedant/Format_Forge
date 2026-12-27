"""Palette and typography shared by Tk tables and CustomTkinter controls."""
import ctypes
import sys
from tkinter import font, ttk

import customtkinter as ctk

from app.config.appearance import PALETTES


def ink(hex_color):
    channels = [int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    luminance = sum(weight * (c / 12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)
                    for c, weight in zip(channels, (.2126, .7152, .0722)))
    return "#101010" if luminance > .19 else "#FFFFFF"


def button(parent, text, command, primary=False, **kwargs):
    control = ctk.CTkButton(parent, text=text, command=command, width=92, height=34,
                            corner_radius=8, border_width=1, border_spacing=7,
                            font=parent.winfo_toplevel().action_font, **kwargs)
    control.primary = primary
    paint(control, parent.winfo_toplevel().colors)
    return control


def card(parent):
    frame = ctk.CTkFrame(parent, corner_radius=14, border_width=1)
    frame.pack(fill="x", pady=(0, 14))
    return frame


def paragraph(parent, text, heading=False):
    label = ctk.CTkLabel(parent, text=text, anchor="w", justify="left", wraplength=770,
                         font=parent.winfo_toplevel().action_font if heading else parent.winfo_toplevel().copy_font)
    label.pack(fill="x", padx=20, pady=(12, 3) if heading else (0, 12))
    parent.bind("<Configure>", lambda event: label.configure(wraplength=max(120, event.width-48)), add="+")


def paint(widget, colors):
    bg, card, fg = colors["bg_main"], colors["bg_card"], colors["text_main"]
    accent, border = colors["accent"], colors["border"]
    if isinstance(widget, ctk.CTkButton):
        active = widget.primary and widget.cget("state") != "disabled"
        widget.configure(bg_color=bg, fg_color=accent if active else card,
                         border_color=accent if active else border, hover_color=border,
                         text_color=ink(accent) if active else fg, text_color_disabled=fg)
        if active:
            hover = colors["accent_hover"]
            widget.configure(hover_color=hover if ink(hover) == ink(accent) else accent)
    elif isinstance(widget, ctk.CTkScrollbar):
        widget.configure(bg_color=card, fg_color=card, button_color=colors["text_muted"],
                         button_hover_color=accent, corner_radius=7)
    elif isinstance(widget, ctk.CTkSwitch):
        widget.configure(bg_color=bg, fg_color=border, progress_color=accent,
                         button_color=fg, button_hover_color=colors["text_muted"],
                         text_color=fg, text_color_disabled=fg)
    elif isinstance(widget, ctk.CTkFrame):
        widget.configure(bg_color=bg, fg_color=card, border_color=border)
    elif isinstance(widget, ctk.CTkLabel):
        widget.configure(text_color=fg, bg_color=card, fg_color=card)
    elif isinstance(widget, ttk.Combobox):
        # Tk caches the popup separately from the field after the first click.
        popup = str(widget) + ".popdown.f.l"
        if widget.tk.call("winfo", "exists", popup):
            widget.tk.call(popup, "configure", "-background", card, "-foreground", fg,
                           "-selectbackground", accent, "-selectforeground", ink(accent))
    for child in widget.winfo_children():
        if isinstance(child, (ttk.Frame, ttk.Notebook, ttk.Combobox, ctk.CTkBaseClass)):
            paint(child, colors)


def window_chrome(root, dark):
    if sys.platform != "win32" or sys.getwindowsversion().build < 22000:
        return
    # DWM ignores unsupported attributes on older Windows 11 releases.
    handle = ctypes.c_void_p(int(root.wm_frame(), 0))
    for attribute, value in ((20, int(dark)), (33, 2), (34, -2), (38, 2)):
        data = ctypes.c_int(value)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(handle, attribute, ctypes.byref(data), 4)


def apply_style(root, appearance):
    ctk.set_appearance_mode(appearance.theme)
    dark = ctk.get_appearance_mode() == "Dark"
    colors = {key: pair[int(dark)] for key, pair in PALETTES[appearance.accent].items()}
    root.colors = colors
    bg, card, fg = colors["bg_main"], colors["bg_card"], colors["text_main"]
    border, accent = colors["border"], colors["accent"]
    root.configure(fg_color=bg)
    size = 12 if appearance.text_size == "Large" else 10
    family = "Segoe UI Variable Text" if "Segoe UI Variable Text" in font.families(root) else "Segoe UI"
    if not hasattr(root, "body_font"):
        root.body_font = font.Font(root=root, name="ForgeBody", family=family)
        root.copy_font = ctk.CTkFont(family=family)
        root.action_font = ctk.CTkFont(family=family, weight="bold")
    root.body_font.configure(size=size)
    root.action_font.configure(size=size+5)
    root.copy_font.configure(size=size+4)
    style = ttk.Style(root)
    if style.theme_use() != "clam":
        style.theme_use("clam")
    style.configure(".", background=bg, foreground=fg, fieldbackground=card,
                    font="ForgeBody", bordercolor=border, lightcolor=border,
                    darkcolor=border, focuscolor=accent, arrowcolor=fg)
    style.configure("Title.TLabel", font=(family, size+8, "bold"))
    style.configure("Strong.TLabel", font=(family, size+1, "bold"))
    style.configure("TNotebook", borderwidth=0, tabmargins=0)
    style.layout("TNotebook.Tab", [("Notebook.tab", {"sticky": "nswe", "children": [
        ("Notebook.padding", {"sticky": "nswe", "children": [
            ("Notebook.label", {"sticky": ""})]})]})])
    style.configure("TNotebook.Tab", font=(family, size, "bold"), padding=(18, 10),
                    borderwidth=0, background=bg)
    style.map("TNotebook.Tab", padding=[("selected", (18, 10)), ("!selected", (18, 10))],
              background=[("selected", card), ("active", card)],
              foreground=[("disabled", colors["text_muted"]), ("selected", fg)],
              lightcolor=[("selected", accent)], darkcolor=[("selected", accent)])
    for name in ("TButton", "TMenubutton", "TCombobox", "TEntry"):
        style.configure(name, padding=7, background=card, foreground=fg, fieldbackground=card,
                        insertcolor=fg, arrowcolor=fg, borderwidth=1, relief="flat")
        style.map(name, fieldbackground=[("readonly", card)], foreground=[("!disabled", fg)],
                  background=[("active", border), ("!active", card)],
                  selectbackground=[("readonly", card)], selectforeground=[("readonly", fg)])
    style.configure("Drop.TButton", bordercolor=border, font=(family, size+4, "bold"), anchor="center")
    style.configure("Table.TFrame", background=border, borderwidth=0, relief="flat")
    style.configure("Treeview", borderwidth=0, relief="flat", bordercolor=card,
                    lightcolor=card, darkcolor=card, rowheight=size*3+6, background=card, fieldbackground=card)
    style.configure("Treeview.Heading", borderwidth=0, relief="flat", font=(family, size, "bold"), padding=(3, 9), background=bg)
    style.map("Treeview.Heading", background=[("active", card)])
    style.map("Treeview", background=[("selected", border)], foreground=[("selected", fg)])
    for axis in ("Horizontal", "Vertical"):
        style.configure(axis+".TScrollbar", background=border, troughcolor=bg, arrowsize=13)
    for option, color in (("background", card), ("foreground", fg),
                          ("selectBackground", accent), ("selectForeground", ink(accent))):
        root.option_add("*TCombobox*Listbox."+option, color)
    paint(root, colors)
    root.after_idle(window_chrome, root, dark)
