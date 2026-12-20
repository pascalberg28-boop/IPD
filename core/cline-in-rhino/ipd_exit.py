"""Close only the verified IPD window after the owning Rhino exits."""
import ctypes
from ctypes import wintypes as w
from datetime import datetime
import json
from pathlib import Path
import sys
import time

from ipd_singleton import reserve, release

ROOT = Path(__file__).resolve().parents[2]
user = ctypes.WinDLL('user32', use_last_error=True)
kernel = ctypes.WinDLL('kernel32', use_last_error=True)
callback = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
user.EnumWindows.argtypes = (callback, w.LPARAM)
user.GetWindowThreadProcessId.argtypes = (w.HWND, ctypes.POINTER(w.DWORD))
user.GetWindowTextW.argtypes = (w.HWND, w.LPWSTR, ctypes.c_int)
user.PostMessageW.argtypes = (w.HWND, w.UINT, w.WPARAM, w.LPARAM)
user.ShowWindowAsync.argtypes = (w.HWND, ctypes.c_int)
kernel.OpenProcess.argtypes = (w.DWORD, w.BOOL, w.DWORD)
kernel.OpenProcess.restype = w.HANDLE
kernel.QueryFullProcessImageNameW.argtypes = (w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD))
kernel.CloseHandle.argtypes = (w.HANDLE,)


def window_pid(hwnd):
    pid = w.DWORD()
    user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def matches(hwnd, pid, title, executable):
    text = ctypes.create_unicode_buffer(32768)
    if not pid or window_pid(hwnd) != pid or not user.GetWindowTextW(hwnd, text, len(text)):
        return False
    if title not in text.value:
        return False
    process = kernel.OpenProcess(0x1000, False, pid)
    if not process:
        return False
    try:
        size = w.DWORD(len(text))
        return bool(kernel.QueryFullProcessImageNameW(process, 0, text, ctypes.byref(size))
                    and Path(text.value) == Path(executable))
    finally:
        kernel.CloseHandle(process)


def close_window(profile, session, title, executable, timeout=6, startup=3):
    def current():
        marker = profile / 'workspace/ipd-session.json'
        return json.loads(marker.read_text(encoding='utf-8'))['session'] == session

    found = []

    @callback
    def visit(hwnd, unused):
        pid = window_pid(hwnd)
        if matches(hwnd, pid, title, executable):
            found.append((hwnd, pid))
        return True

    deadline = time.monotonic() + startup
    while True:
        if not current():
            return 'session changed'
        user.EnumWindows(visit, 0)
        if found or time.monotonic() >= deadline:
            break
        time.sleep(0.1)
    if len(found) != 1:
        return 'no unique window: ' + str(len(found))
    hwnd, pid = found[0]
    if not current() or not matches(hwnd, pid, title, executable):
        return 'target changed'
    if not user.PostMessageW(hwnd, 0x0010, 0, 0):  # WM_CLOSE, never kill Code
        raise ctypes.WinError(ctypes.get_last_error())
    deadline = time.monotonic() + timeout
    while window_pid(hwnd) == pid:
        if time.monotonic() >= deadline:
            if matches(hwnd, pid, title, executable):
                user.ShowWindowAsync(hwnd, 4)  # Make a pending save prompt reachable.
            return 'still open; check for unsaved work'
        time.sleep(0.05)
    return 'closed'


def after_exit(profile, session, title, executable, lock=None):
    handle = reserve(lock) if lock else reserve()
    if handle is None:
        return 'new owner active'
    try:
        return close_window(profile, session, title, executable)
    finally:
        release(handle)


def main(pid, created, session, title, executable):
    sys.path.insert(0, str(ROOT / 'core/loadmode-watcher'))
    from rhino_loadmode_watch import wait_for_rhino
    wait_for_rhino(int(pid), int(created))
    return after_exit(ROOT / 'local/vscode-profile', session, title, executable)


if __name__ == '__main__':
    try:
        result = main(*sys.argv[1:])
    except Exception as exc:
        result = 'FAILED: ' + str(exc)
    log = ROOT / 'local/logs/ipd_exit.log'
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open('a', encoding='utf-8') as stream:
        stream.write(f'{datetime.now().isoformat(timespec="seconds")} Rhino {sys.argv[1]}: {result}\n')