from tkinter import ttk


class ProgressPanel(ttk.Progressbar):
    def reset(self, total):
        self.completed = set()
        self.configure(maximum=total, value=0)

    def record(self, event):
        if event.status.value in ("converted", "failed", "skipped"):
            self.completed.add(event.index)
            self.configure(value=len(self.completed))
