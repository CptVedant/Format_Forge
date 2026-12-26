"""Exercise the app in a withdrawn test window with disposable photos."""
from queue import Queue
from time import monotonic
import tkinter as tk

from PIL import Image
import pytest

from app.core.controller import AppController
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
    monkeypatch.setattr(input_tab.filedialog, "askopenfilenames", lambda: (str(photo),))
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
