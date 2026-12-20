"""Restore Rhino 8 IronPython startup loading after the owning Rhino exits."""

import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
import sys
import winreg


KEY = r"SOFTWARE\McNeel\Rhinoceros\8.0\Plug-Ins\814d908a-e25c-493d-97e9-ee3861957f49"
LOG = Path(__file__).resolve().parents[2] / "local/logs/rhino_loadmode_watch.log"
SYNCHRONIZE = 0x00100000
QUERY_LIMITED_INFORMATION = 0x1000
INFINITE = 0xFFFFFFFF
WAIT_OBJECT_0 = 0


class FILETIME(ctypes.Structure):
    _fields_ = [("low", wintypes.DWORD), ("high", wintypes.DWORD)]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.GetCurrentProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(FILETIME),) * 4
kernel32.GetProcessTimes.restype = wintypes.BOOL
kernel32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.QueryFullProcessImageNameW.argtypes = (
    wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)
)
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL


def creation_time(handle):
    created, exited, kernel, user = (FILETIME() for _ in range(4))
    if not kernel32.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                    ctypes.byref(kernel), ctypes.byref(user)):
        raise ctypes.WinError(ctypes.get_last_error())
    return (created.high << 32) | created.low


def restore():
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY, 0,
                       winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
        name, _ = winreg.QueryValueEx(key, "Name")
        if name != "IronPython":
            raise RuntimeError("Unexpected Rhino plug-in at IronPython registry key: " + str(name))
        winreg.SetValueEx(key, "LoadMode", 0, winreg.REG_DWORD, 1)
        value, kind = winreg.QueryValueEx(key, "LoadMode")
        if (value, kind) != (1, winreg.REG_DWORD):
            raise RuntimeError("Could not verify IronPython LoadMode=1")


def wait_for_rhino(pid, expected_creation):
    handle = kernel32.OpenProcess(SYNCHRONIZE | QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if creation_time(handle) != expected_creation:
            raise RuntimeError("Rhino PID was reused; refusing to write LoadMode")
        path = ctypes.create_unicode_buffer(32768)
        length = wintypes.DWORD(len(path))
        if not kernel32.QueryFullProcessImageNameW(handle, 0, path, ctypes.byref(length)):
            raise ctypes.WinError(ctypes.get_last_error())
        if Path(path.value).name.lower() != "rhino.exe":
            raise RuntimeError("Watched process is not Rhino.exe")
        if kernel32.WaitForSingleObject(handle, INFINITE) != WAIT_OBJECT_0:
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel32.CloseHandle(handle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", type=int)
    parser.add_argument("creation_time", type=int)
    args = parser.parse_args()
    try:
        wait_for_rhino(args.pid, args.creation_time)
        restore()
        message = "IronPython LoadMode=1 restored after Rhino PID " + str(args.pid)
    except Exception as exc:
        message = "FAILED for Rhino PID {}: {}: {}".format(args.pid, type(exc).__name__, exc)
        with LOG.open("a", encoding="utf-8") as log:
            log.write(datetime.now().isoformat(timespec="seconds") + " " + message + "\n")
        return 1
    with LOG.open("a", encoding="utf-8") as log:
        log.write(datetime.now().isoformat(timespec="seconds") + " " + message + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())