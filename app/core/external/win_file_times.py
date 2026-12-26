"""Windows creation-time writes for FR-20."""

import ctypes
import os
from ctypes import wintypes
from pathlib import Path

_FILE_WRITE_ATTRIBUTES = 0x100
_SHARE_READ_WRITE_DELETE = 7
_OPEN_EXISTING = 3
_INVALID_HANDLE = ctypes.c_void_p(-1).value
_UNIX_EPOCH_TICKS = 116444736000000000

if os.name == "nt":
    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _open_file = _kernel.CreateFileW
    _open_file.argtypes = (
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    )
    _open_file.restype = wintypes.HANDLE
    _set_time = _kernel.SetFileTime
    _time_pointer = ctypes.POINTER(wintypes.FILETIME)
    _set_time.argtypes = (wintypes.HANDLE, _time_pointer, _time_pointer, _time_pointer)
    _set_time.restype = wintypes.BOOL
    _close = _kernel.CloseHandle
    _close.argtypes = (wintypes.HANDLE,)
    _close.restype = wintypes.BOOL


def set_creation_time(path: Path, creation_ns: int) -> None:
    """Set only creation time from Unix nanoseconds on an existing output (FR-20)."""
    if os.name != "nt":
        raise OSError("Setting creation time requires Windows.")
    ticks = creation_ns // 100 + _UNIX_EPOCH_TICKS
    if not 0 <= ticks < 2**63:
        raise ValueError("Creation time is outside the Windows FILETIME range.")
    creation = wintypes.FILETIME(ticks & 0xFFFFFFFF, ticks >> 32)
    name = os.path.abspath(path)
    if not name.startswith("\\\\?\\"):
        name = "\\\\?\\UNC\\" + name[2:] if name.startswith("\\\\") else "\\\\?\\" + name
    handle = _open_file(
        name, _FILE_WRITE_ATTRIBUTES, _SHARE_READ_WRITE_DELETE, None, _OPEN_EXISTING, 0, None
    )
    if handle == _INVALID_HANDLE:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if not _set_time(handle, ctypes.byref(creation), None, None):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        _close(handle)
