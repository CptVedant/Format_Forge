"""Keep Tk callbacks on the main thread and retain reviewed plan identities."""
import os
import tkinter as tk
from concurrent.futures import CancelledError, ThreadPoolExecutor
from pathlib import Path
from queue import Empty
from tkinter import ttk, messagebox

import customtkinter as ctk

from app.core.controller import AppController, DiskSpaceWarning
from app.gui.tabs.input_tab import InputTab
from app.gui.tabs.customize_tab import CustomizeTab
from app.gui.tabs.output_tab import OutputTab
from app.gui.tabs.status_tab import StatusTab
from app.gui.tabs.settings_tab import SettingsTab
from app.gui.tabs.about_tab import AboutTab
from app.gui.widgets.appearance_preview import apply_style, button, paint


def drain(messages, consume, limit=80):
    for _ in range(limit):
        try:
            message = messages.get_nowait()
        except Empty:
            return True
        consume(message)
    return False


class MainWindow(ctk.CTk):
    def __init__(self, controller=None):
        super().__init__()
        self.title("FormatForge")
        self.geometry("1120x790")
        self.minsize(960, 700)
        self.controller = controller or AppController()
        self.jobs = {}
        self.batch = self.pool = self.timer = self.completed_folder = None
        self.closing = self.busy = False
        self.notice = ttk.Label(self, text="Checking FFmpeg and encoder availability…", padding=10)
        self.notice.pack(fill="x")
        self.protocol("WM_DELETE_WINDOW", self.shutdown)
        self.watch("startup", self.controller.startup(), self.ready)
        self.after(100, self.tick)

    def ready(self, startup):
        self.startup = startup
        self.notice.pack_forget()
        if startup.missing:
            self.notice.configure(text=startup.message)
            self.notice.pack(side="bottom", fill="x")
        apply_style(self, self.controller.config.settings.appearance)
        self.feedback = ttk.Label(self, padding=8, wraplength=870)
        self.feedback.pack(side="bottom", fill="x")
        self.stop = button(self, text="Cancel", command=self.cancel)
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=10)
        self.input = InputTab(self)
        self.output = OutputTab(self)
        self.output.changed()
        self.status = StatusTab(self)
        for name, tab in [("Input", self.input), ("Customize", CustomizeTab(self)),
                          ("Output", self.output), ("Status", self.status),
                          ("Settings", SettingsTab(self)), ("About", AboutTab(self))]:
            self.tabs.add(tab, text=name, padding=(10, 18, 10, 4))
        apply_style(self, self.controller.config.settings.appearance)

    def save(self):
        try:
            self.controller.config.save()
        except OSError as error:
            messagebox.showerror("Settings", str(error))

    def watch(self, name, future, callback):
        if name in self.jobs:
            self.jobs[name][0].cancel()
        self.jobs[name] = future, callback

    def invalidate(self):
        if self.timer:
            self.after_cancel(self.timer)
        for name in ("preview", "review"):
            if name in self.jobs:
                self.jobs.pop(name)[0].cancel()
        self.rows = ()
        self.answers = {}
        self.output.table.clear()
        self.output.convert.configure(state="disabled")
        paint(self.output.convert, self.colors)
        self.output.preview.configure(text="Choose photos and an output folder")
        self.timer = self.after(300, self.preview)

    def request(self):
        if not self.batch or not self.batch.files:
            raise ValueError("Add photos on Input first.")
        folder = self.output.destination.get().strip()
        if not folder:
            raise ValueError("Choose an output folder.")
        return self.batch.files, self.output.settings(), Path(folder).absolute()

    def preview(self):
        self.timer = None
        if self.batch and self.batch.files and self.output.destination.get().strip():
            self.watch("preview", self.controller.preview(*self.request()), self.compare)

    def compare(self, rows):
        if rows:
            first = rows[0]
            warning = ", ".join(first.missing_fields)
            self.output.preview.configure(text=f"{first.source.name}  →  {first.output.name}" +
                                          (f"   •   unknown: {warning}" if warning else ""))

    def review(self):
        if self.timer:
            self.after_cancel(self.timer)
            self.timer = None
        if "preview" in self.jobs:
            self.jobs.pop("preview")[0].cancel()
        self.rows = ()
        self.output.convert.configure(state="disabled")
        paint(self.output.convert, self.colors)
        self.output.table.clear()
        try:
            self.job = self.request()
        except ValueError as error:
            self.feedback.configure(text=str(error))
            return
        self.feedback.configure(text="Checking output paths…")
        self.watch("review", self.controller.dry_run_async(*self.job, decisions=self.answers), self.show)

    def show(self, rows):
        self.rows = tuple(rows)
        self.compare(rows)
        self.output.table.show_rows(rows)
        pending = sum(row.result == "ask" for row in rows)
        if pending:
            self.feedback.configure(text=f"Select conflicts and choose Skip or Rename • {pending} remaining")
        elif rows:
            self.feedback.configure(text=f"Review {len(rows)} rows before converting.")
            self.output.convert.configure(state="normal")
            paint(self.output.convert, self.colors)

    def resolve(self, action):
        for index in self.output.table.selection():
            row = self.rows[int(index)]
            if row.result == "ask":
                self.answers[row.source] = action
        self.review()

    def launch(self, confirmed=False):
        if not self.rows or self.busy:
            return
        self.busy = True
        self.cancelled = False
        for tab in (self.input, self.output, self.tabs.tabs()[1], self.tabs.tabs()[4]):
            self.tabs.tab(tab, state="disabled")
        self.tabs.select(self.status)
        self.stop.pack(side="bottom", before=self.tabs)
        self.status.clear()
        self.status.progress.reset(len(self.rows))
        self.feedback.configure(text="Checking the reviewed plan…")
        try:
            self.watch("launch", self.controller.start_run(*self.job, decisions=self.answers,
                       use_gpu=self.output.use_gpu.get(), expected=self.rows, allow_low_space=confirmed), self.started)
        except (RuntimeError, ValueError) as error:
            self.unlock()
            self.feedback.configure(text=str(error))

    def started(self, pool):
        self.pool = pool
        self.feedback.configure(text="Converting…" if not self.cancelled else "Cancelling…")

    def cancel(self):
        self.cancelled = True
        self.controller.cancel()
        self.feedback.configure(text="Cancelling…")

    def unlock(self):
        self.busy = False
        self.stop.pack_forget()
        for tab in self.tabs.tabs():
            self.tabs.tab(tab, state="normal")
        self.tabs.select(self.output)

    def poll_pool(self):
        pool = self.pool
        progress_empty = drain(pool.progress, lambda event: self.status.record(event, self.rows))
        console_empty = drain(pool.console, self.status.console.append)
        if pool.running or not progress_empty or not console_empty:
            return
        try:
            summary = pool.finished.get_nowait()
        except Empty:
            return
        self.pool = None
        self.status.progress.finish(summary)
        self.unlock()
        self.completed_folder = self.job[2]
        self.output.open.configure(state="normal" if self.completed_folder.is_dir() else "disabled")
        self.feedback.configure(text=f"{summary.converted} converted • {summary.skipped} skipped • "
            f"{summary.failed} failed • {summary.unprocessed} unprocessed • {summary.size:,} bytes")
        if summary.failed or summary.unprocessed:
            self.tabs.select(self.status)
        self.invalidate()

    def open_folder(self):
        try:
            os.startfile(self.completed_folder)
        except OSError as error:
            self.feedback.configure(text=str(error))

    def tick(self):
        if self.closing:
            if self.cleanup.done():
                self.destroy()
            else:
                self.after(100, self.tick)
            return
        try:
            for name, (future, callback) in list(self.jobs.items()):
                if not future.done() or name not in self.jobs or self.jobs[name][0] is not future:
                    continue
                del self.jobs[name]
                try:
                    result = future.result()
                except DiskSpaceWarning as error:
                    self.unlock()
                    if not self.cancelled and messagebox.askyesno("Low disk space", str(error), default="no"):
                        self.launch(True)
                except CancelledError:
                    self.unlock()
                    self.feedback.configure(text="Cancelled before conversion.")
                except Exception as error:
                    if name == "startup":
                        self.notice.configure(text=str(error))
                    elif name == "preview":
                        self.output.preview.configure(text=str(error))
                    else:
                        if name == "launch":
                            self.unlock()
                            self.review()
                        self.feedback.configure(text=str(error))
                else:
                    callback(result)
            if self.pool:
                self.poll_pool()
            if self.batch:
                drain(self.controller.thumbnails.results, self.input.listing.display, 8)
        finally:
            self.after(100, self.tick)

    def shutdown(self):
        if self.closing or (self.busy and not messagebox.askyesno("Exit", "Cancel conversion and exit?")):
            return
        self.closing = True
        self.withdraw()
        executor = ThreadPoolExecutor(max_workers=1)
        self.cleanup = executor.submit(self.controller.close)
        executor.shutdown(wait=False)
