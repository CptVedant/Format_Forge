from tkinter import ttk


class ProgressPanel(ttk.Label):
    def __init__(self, parent):
        super().__init__(parent, text="No batch yet", style="Strong.TLabel")

    def reset(self, total):
        self.total = total
        self.completed = set()
        self.configure(text=f"0 of {total} processed")

    def record(self, event):
        if event.status.value in ("converted", "failed", "skipped"):
            self.completed.add(event.index)
            self.configure(text=f"{len(self.completed)} of {self.total} processed")

    def finish(self, summary):
        self.configure(text=f"{summary.converted} converted    {summary.skipped} skipped    "
                            f"{summary.failed} failed    {summary.unprocessed} unprocessed")
