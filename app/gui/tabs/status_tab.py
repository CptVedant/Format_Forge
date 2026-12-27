from tkinter import ttk
from app.gui.widgets.appearance_preview import button
from app.gui.widgets.progress_panel import ProgressPanel
from app.gui.widgets.console_view import ConsoleView
from app.gui.widgets.file_list import FileList


class StatusTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        self.progress = ProgressPanel(bar)
        self.progress.pack(side="left")
        self.toggle = button(bar, text="Show FFmpeg output", command=self.toggle_console)
        self.toggle.pack(side="right")
        self.activity = FileList(self, ("File", "Status", "Details"))
        self.console = ConsoleView(self)

    def toggle_console(self):
        if self.console.frame.winfo_manager():
            self.console.pack_forget()
            self.toggle.configure(text="Show FFmpeg output")
        else:
            self.console.pack(side="bottom", before=self.activity.master, fill="x")
            self.toggle.configure(text="Hide FFmpeg output")

    def clear(self):
        self.activity.clear()
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")

    def record(self, event, rows):
        self.progress.record(event)
        key = str(event.index)
        detail = " • ".join(filter(None, (event.reason, *event.warnings)))
        row = rows[event.index-1]
        values = (row.source.name, event.status.value.capitalize(), detail or row.output.name)
        if self.activity.exists(key):
            self.activity.item(key, values=values)
        else:
            self.activity.insert("", "end", iid=key, values=values)
