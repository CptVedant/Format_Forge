from tkinter import ttk

import customtkinter as ctk


class FileList(ttk.Treeview):
    def __init__(self, parent, headers):
        frame = ttk.Frame(parent, style="Table.TFrame", padding=1)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        frame.pack(fill="both", expand=True, pady=8)
        super().__init__(frame, columns=headers, show="headings")
        for name in headers:
            self.heading(name, text=name, anchor="w")
            self.column(name, width=160, anchor="w")
        self.grid(row=0, column=0, sticky="nsew")
        self.vertical = ctk.CTkScrollbar(frame, orientation="vertical", command=self.yview, width=14)
        self.horizontal = ctk.CTkScrollbar(frame, orientation="horizontal", command=self.xview, height=14)
        self.vertical.grid(row=0, column=1, sticky="ns")
        self.horizontal.grid(row=1, column=0, sticky="ew")
        for bar in (self.vertical, self.horizontal):
            bar.grid_remove()
        self.configure(yscrollcommand=lambda a, b: self.sync_bar(self.vertical, a, b),
                       xscrollcommand=lambda a, b: self.sync_bar(self.horizontal, a, b))

    @staticmethod
    def sync_bar(bar, first, last):
        start, end = float(first), float(last)
        bar.set(start, end)
        if start > 0 or end < 1:
            if not bar.winfo_manager():
                bar.grid()
        elif bar.winfo_manager():
            bar.grid_remove()

    def clear(self):
        self.delete(*self.get_children())
