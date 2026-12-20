"""One overlay per interactive Windows session, independent of Python threads."""
import ctypes
from ctypes import wintypes

_kernel = ctypes.WinDLL('kernel32', use_last_error=True)
_kernel.CreateMutexW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
_kernel.CreateMutexW.restype = wintypes.HANDLE
_kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
_kernel.CloseHandle.restype = wintypes.BOOL


def release(handle):
    if not _kernel.CloseHandle(handle):
        raise ctypes.WinError(ctypes.get_last_error())


def reserve(name=r'Local\IPD.Rhino.Cline.v1'):
    # Use object existence, not thread ownership. Windows closes the one
    # non-inheritable handle even on a crash. Contenders close theirs now.
    ctypes.set_last_error(0)
    handle = _kernel.CreateMutexW(None, False, name)
    error = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(error)
    if error == 183:  # ERROR_ALREADY_EXISTS
        release(handle)
        return None
    return handle
