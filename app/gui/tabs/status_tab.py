from tkinter import ttk
from app.gui.widgets.progress_panel import ProgressPanel
from app.gui.widgets.console_view import ConsoleView
from app.gui.widgets.file_list import FileList


class StatusTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs)
        self.progress = ProgressPanel(self)
        self.progress.pack(fill="x")
        self.activity = FileList(self, ("File", "Status", "Details"))
        self.console = ConsoleView(self)
        self.console.pack(fill="both", expand=True)

    def record(self, event, rows):
        self.progress.record(event)
        key = str(event.index)
        detail = " • ".join(filter(None, (event.reason, *event.warnings)))
        values = (rows[event.index-1].source, event.status.value, detail)
        if self.activity.exists(key):
            self.activity.item(key, values=values)
        else:
            self.activity.insert("", "end", iid=key, values=values)
