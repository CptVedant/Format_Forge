"""Scrollable, folder-grouped thumbnail tiles with bounded Tk image creation."""
import tkinter as tk
from tkinter import ttk
from collections import defaultdict
from PIL import ImageTk


class ThumbnailGrid(tk.Canvas):
    width_per_tile = 160
    height_per_tile = 128

    def __init__(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, pady=8)
        super().__init__(frame, highlightthickness=0, takefocus=True)
        bar = ttk.Scrollbar(frame, orient="vertical", command=self.yview)
        bar.pack(side="right", fill="y")
        self.configure(yscrollcommand=bar.set)
        self.pack(fill="both", expand=True)
        self.bind("<Configure>", self.layout)
        self.offset = 0
        self.spring = None
        self.bind("<MouseWheel>", self.scroll)
        self.bind("<Button-1>", self.select_tile)
        self.bind("<Control-a>", self.select_all)
        self.bind("<<ThemeChanged>>", self.layout)
        self.clear()

    def scroll(self, event):
        first, last = self.yview()
        direction = -1 if event.delta > 0 else 1
        edge = first <= 0 if direction < 0 else last >= 1
        if not self.tiles:
            return "break"
        if not edge:
            self.yview_scroll(direction, "units")
        elif self.winfo_toplevel().controller.config.settings.appearance.motion != "Reduced":
            target = max(-30, min(30, self.offset - 12 * direction))
            self.move("all", 0, target-self.offset)
            self.offset = target
            if self.spring:
                self.after_cancel(self.spring)
            self.spring = self.after(70, self.rebound)
        return "break"

    def rebound(self):
        target = int(self.offset * .7)
        self.move("all", 0, target-self.offset)
        self.offset = target
        self.spring = self.after(16, self.rebound) if target else None

    def clear(self):
        if self.spring:
            self.after_cancel(self.spring)
            self.spring = None
        self.offset = 0
        self.delete("all")
        self.images = {}
        self.groups = defaultdict(list)
        self.selected = set()
        self.tiles = {}
        self.hits = {}
        self.yview_moveto(0)

    def populate(self, batch, request):
        for item in batch.files:
            self.groups[item.relative.parent].append(item.path)
            request(item.path)
        self.layout()

    def layout(self, event=None):
        if not hasattr(self, "groups"):
            return
        style = ttk.Style(self)
        self.configure(background=style.lookup(".", "background"))
        if self.spring:
            self.after_cancel(self.spring)
            self.spring = None
        self.offset = 0
        self.delete("all")
        self.tiles.clear()
        self.hits.clear()
        columns = max(1, self.winfo_width() // self.width_per_tile)
        y = 0
        for folder in sorted(self.groups, key=lambda path: (bool(path.parts), path)):
            paths = self.groups[folder]
            title = str(folder) if folder.parts else "Main folder"
            self.create_text(8, y+16, anchor="w", text=f"{title}   ·   {len(paths)}",
                             fill=style.lookup(".", "foreground"), font="TkHeadingFont")
            y += 34
            for index, path in enumerate(paths):
                x = index % columns * self.width_per_tile
                top = y + index // columns * self.height_per_tile
                key = str(path)
                box = self.create_rectangle(x+3, top+2, x+157, top+124, outline="",
                                            fill=self.color(key))
                photo = self.create_image(x+80, top+42, image=self.images.get(key, ""))
                label = self.create_text(x+80, top+101, text=path.name, width=148,
                                         justify="center", fill=style.lookup(".", "foreground"))
                self.tiles[key] = box, photo
                for element in (box, photo, label):
                    self.hits[element] = key
            y += ((len(paths)+columns-1)//columns)*self.height_per_tile
        self.configure(scrollregion=(0, 0, self.winfo_width(), max(y, self.winfo_height())))
        if y <= self.winfo_height():
            self.yview_moveto(0)

    def color(self, key):
        style = ttk.Style(self)
        if key in self.selected:
            return style.lookup("Treeview", "background", ("selected",))
        return style.lookup("Treeview", "background")

    def selection(self):
        return tuple(self.selected)

    def select_all(self, event):
        self.selected = set(self.tiles)
        self.layout()
        return "break"

    def select_tile(self, event):
        self.focus_set()
        for element in self.find_withtag("current"):
            key = self.hits.get(element)
            if key:
                self.selected.symmetric_difference_update([key])
                self.itemconfigure(self.tiles[key][0], fill=self.color(key))

    def display(self, result):
        key = str(result.path)
        if key in self.tiles:
            image = result.image.copy()
            image.thumbnail((72, 72))
            self.images[key] = ImageTk.PhotoImage(image, master=self)
            self.itemconfigure(self.tiles[key][1], image=self.images[key])
