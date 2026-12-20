"""Hide only CLD's overlay during startup, including late window creation."""
import ctypes as c
from ctypes import wintypes as w
import sys
import time

user = c.windll.user32
pid = int(sys.argv[1])
visible = False


@c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
def inspect_window(handle, unused):
    global visible
    hwnd = w.HWND(handle)
    owner = w.DWORD()
    user.GetWindowThreadProcessId(hwnd, c.byref(owner))
    if owner.value == pid and user.IsWindowVisible(hwnd):
        title = c.create_unicode_buffer(128)
        user.GetWindowTextW(hwnd, title, len(title))
        if title.value == 'CLD':
            visible = True
            user.ShowWindowAsync(hwnd, 0)
    return True


deadline = time.monotonic() + 12
while True:
    visible = False
    if not user.EnumWindows(inspect_window, 0):
        sys.exit(2)
    if time.monotonic() >= deadline:
        sys.exit(int(visible))
    time.sleep(0.08)