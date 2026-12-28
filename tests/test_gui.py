"""Exercise the app in a withdrawn test window with disposable photos."""
from queue import Queue
from time import monotonic
import tkinter as tk

from PIL import Image
import pytest

from app.core.controller import AppController, StartupStatus
from app.gui.main_window import MainWindow, drain


def test_bounded_poll():
    messages = Queue()
    for number in range(5):
        messages.put(number)
    seen = []
    assert not drain(messages, seen.append, 2)
    assert seen == [0, 1]
    assert drain(messages, seen.append)
    assert seen == list(range(5))


@pytest.fixture
def gui(tmp_path):
    controller = AppController(tmp_path)
    try:
        window = MainWindow(controller)
    except tk.TclError as error:
        controller.close()
        pytest.skip(f"Tk unavailable: {error}")
    window.withdraw()
    errors = []
    window.report_callback_exception = lambda kind, value, tb: errors.append(value)

    def until(condition):
        deadline = monotonic()+30
        while not condition():
            window.update()
            if errors:
                raise errors[0]
            assert monotonic() < deadline, window.notice.cget("text")

    try:
        until(lambda: hasattr(window, "status"))
        yield window, until
    finally:
        controller.close()
        window.destroy()


@pytest.mark.parametrize("fallback", [True, False])
def test_import_routes(tmp_path, monkeypatch, fallback, request):
    from types import SimpleNamespace
    from app.gui.tabs import input_tab
    import sys
    if fallback:
        monkeypatch.setitem(sys.modules, "tkinterdnd2", None)
    window, until = request.getfixturevalue("gui")
    tab = window.input
    root = tmp_path / "family photos"
    nested = root / "year" / "day one"
    nested.mkdir(parents=True)
    photo = root / "a photo.png"
    for path in (photo, nested / "second.png"):
        Image.new("RGB", (16, 12)).save(path)
    assert tab.zone.winfo_manager() == "pack"
    monkeypatch.setattr(input_tab.filedialog, "askopenfilenames", lambda **kwargs: (str(photo),))
    monkeypatch.setattr(input_tab.filedialog, "askdirectory", lambda: str(root))
    if fallback:
        assert "Choose" in tab.zone.cget("text")
        tab.zone.invoke()
    else:
        if sys.platform == "win32":
            assert tab.zone.dnd_bind("<<Drop>>")
        assert tab.drop(SimpleNamespace(data=window.tk.call("format", "%s", "{"+str(photo)+"}"))) == "copy"
    until(lambda: window.batch is not None)
    assert [item.path for item in window.batch.files] == [photo]
    tab.scan([])
    until(lambda: window.batch is not None)
    assert tab.zone.winfo_manager() == "pack"
    if not fallback:
        tab.drop(SimpleNamespace(data="{"+str(root)+"}"))
        until(lambda: window.batch is not None)
        dropped = window.batch.files
        tab.scan([])
        until(lambda: window.batch is not None)
    bar = tab.winfo_children()[0]
    next(button for button in bar.winfo_children() if button.cget("text") == "Add folder").invoke()
    until(lambda: window.batch is not None)
    assert len(window.batch.files) == 2
    assert set(tab.listing.groups) == {root.relative_to(root), nested.relative_to(root)}
    assert "Main folder" in tab.listing.itemcget(tab.listing.find_all()[0], "text")
    if not fallback:
        assert dropped == window.batch.files


def test_review_and_copy(tmp_path, gui):
    root = tmp_path / "photos"
    child = root / "nested"
    child.mkdir(parents=True)
    source = child / "portrait.png"
    Image.new("RGB", (32, 40), "orange").save(source)
    before = source.read_bytes()
    window, until = gui
    assert not window.input.listing.master.winfo_manager()
    assert not window.status.console.frame.winfo_manager()
    window.status.toggle.invoke()
    assert window.status.console.frame.winfo_manager()
    window.status.toggle.invoke()
    assert not window.status.console.frame.winfo_manager()
    assert window.output.settings().output_format == "WebP"
    actual = window.startup
    assert window.output.use_gpu.get() == bool(actual.pixel_device)
    window.startup = StartupStatus((), False, pixel_device="OpenCL GPU")
    for fmt in ("JPEG", "PNG", "WebP"):
        window.output.variables["output_format"].set(fmt)
        assert window.output.use_gpu.get()
        assert window.output.device.cget("text") == "GPU + CPU"
    window.output.device.toggle()
    assert not window.output.use_gpu.get()
    window.output.device.toggle()
    window.startup = StartupStatus((), True)
    window.output.variables["output_format"].set("AVIF")
    assert window.output.use_gpu.get()
    window.output.variables["quality"].set(100)
    assert not window.output.use_gpu.get()
    window.startup = StartupStatus((), False)
    window.output.variables["quality"].set(50)
    assert window.output.device.cget("state") == "disabled"
    window.startup = actual
    for fmt, quality in [("JPEG", 85), ("AVIF", 50), ("WebP", 75)]:
        window.output.variables["output_format"].set(fmt)
        assert window.output.settings().quality == quality
    window.output.variables["output_format"].set("PNG")
    assert window.output.settings().compression_effort == 6
    window.output.variables["output_format"].set("Original")
    window.input.scan([root])
    until(lambda: window.batch is not None)
    until(lambda: window.input.listing.images)
    folder = tmp_path / "out"
    window.output.destination.set(str(folder))
    window.review()
    until(lambda: window.rows)
    assert not folder.exists()
    target = window.rows[0].output
    assert target == folder / "nested" / source.name
    target.parent.mkdir(parents=True)
    target.write_bytes(b"existing")
    window.output.variables["existing_file_policy"].set("Ask")
    window.review()
    until(lambda: window.rows)
    assert window.rows[0].result == "ask"
    window.output.table.selection_set("0")
    window.resolve("Rename")
    until(lambda: window.rows)
    reviewed = window.rows[0].output
    assert reviewed != target
    window.launch()
    until(lambda: not window.busy)
    assert reviewed.read_bytes() == before == source.read_bytes()
    assert target.read_bytes() == b"existing"
    window.output.variables["output_format"].set("JPEG")
    window.review()
    until(lambda: window.rows)
    jpeg = window.rows[0].output
    assert jpeg.suffix == ".jpg"
    window.launch()
    until(lambda: not window.busy)
    with Image.open(jpeg) as photo:
        assert photo.format == "JPEG"
        assert photo.size == (32, 40)
    assert source.read_bytes() == before

def test_table_scrollbars(gui):
    from app.config.appearance import AppearanceSettings
    from app.gui.widgets.appearance_preview import apply_style

    window, _ = gui
    for table in (window.output.table, window.status.activity):
        window.tabs.select(table.master.master)
        window.update_idletasks()
        for theme in ("Dark", "Light"):
            apply_style(window, AppearanceSettings(theme=theme))
            window.update_idletasks()
            assert table.vertical.cget("fg_color") == window.colors["bg_card"]
            assert table.horizontal.cget("button_color") == window.colors["text_muted"]
        assert not table.vertical.winfo_manager()
        # Withdrawn Tk windows do not dispatch viewport updates automatically.
        for axis, bar in (("y", table.vertical), ("x", table.horizontal)):
            callback = table.cget(axis + "scrollcommand")
            table.tk.call(callback, "0.0", "0.4")
            assert bar.winfo_manager() == "grid"
            table.tk.call(callback, "0.6", "1.0")
            assert bar.winfo_manager() == "grid"
            table.tk.call(callback, "0.0", "1.0")
            assert not bar.winfo_manager()
            table.tk.call(callback, "0.0", "0.5")
            assert bar.grid_info()["column"] == (1 if axis == "y" else 0)
            table.tk.call(callback, "0.0", "1.0")
