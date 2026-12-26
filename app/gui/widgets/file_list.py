from tkinter import ttk


class FileList(ttk.Treeview):
    def __init__(self, parent, headers):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, pady=8)
        super().__init__(frame, columns=headers, show="headings")
        for name in headers:
            self.heading(name, text=name)
            self.column(name, width=160)
        for axis, side, fill in (("vertical", "right", "y"), ("horizontal", "bottom", "x")):
            bar = ttk.Scrollbar(frame, orient=axis, command=getattr(self, fill+"view"))
            bar.pack(side=side, fill=fill)
            self.configure(**{fill+"scrollcommand": bar.set})
        self.pack(fill="both", expand=True)

    def clear(self):
        self.delete(*self.get_children())
