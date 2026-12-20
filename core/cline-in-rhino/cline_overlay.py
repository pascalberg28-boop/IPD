"""Per-session Win32 overlay controller; only controls the isolated VS Code process."""

import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import subprocess
import uuid

from Rhino import RhinoApp

ROOT = Path(__file__).parent
import shutil
import System

IPD = ROOT.parents[1]
LOCAL = IPD / 'local'
SETTINGS = json.loads((IPD / 'config/defaults.json').read_text(encoding='utf-8-sig'))
custom = LOCAL / 'settings/ipd-settings.json'
if custom.exists():
    SETTINGS.update(json.loads(custom.read_text(encoding='utf-8-sig')))
proc = System.Diagnostics.Process.GetCurrentProcess()
SESSION = '{}-{}'.format(os.getpid(), proc.StartTime.ToUniversalTime().Ticks)
PROFILE = LOCAL / 'vscode-profile'
TITLE_FILE = PROFILE / 'window-id.txt'
TITLE = 'IPD Rhino - ' + (uuid.UUID(TITLE_FILE.read_text().strip()).hex if TITLE_FILE.exists() else uuid.uuid4().hex)
WORKSPACE = PROFILE / 'workspace'
IDENTITY = PROFILE / 'window.json'
CODE = next((Path(x) for x in (SETTINGS.get('codePath'),
    Path(os.environ['LOCALAPPDATA']) / 'Programs/Microsoft VS Code/Code.exe',
    Path(os.environ['ProgramFiles']) / 'Microsoft VS Code/Code.exe',
    shutil.which('Code.exe')) if x and Path(x).is_file()), None)
EXTENSIONS = Path.home() / ".vscode" / "extensions"
u = ctypes.WinDLL("user32", use_last_error=True)
k = ctypes.WinDLL("kernel32", use_last_error=True)
CB = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

class RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

u.EnumWindows.argtypes = (CB, wintypes.LPARAM)
u.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
u.GetWindowThreadProcessId.restype = wintypes.DWORD
u.GetWindowTextLengthW.argtypes = (wintypes.HWND,)
u.GetWindowTextLengthW.restype = ctypes.c_int
u.GetWindowTextW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
u.GetWindowTextW.restype = ctypes.c_int
u.IsWindow.argtypes = (wintypes.HWND,)
u.IsWindow.restype = wintypes.BOOL
u.IsWindowVisible.argtypes = (wintypes.HWND,)
u.IsWindowVisible.restype = wintypes.BOOL
u.IsIconic.argtypes = (wintypes.HWND,)
u.IsIconic.restype = wintypes.BOOL
u.GetClientRect.argtypes = (wintypes.HWND, ctypes.POINTER(RECT))
u.GetClientRect.restype = wintypes.BOOL
u.GetWindowRect.argtypes = (wintypes.HWND, ctypes.POINTER(RECT))
u.GetWindowRect.restype = wintypes.BOOL
u.ClientToScreen.argtypes = (wintypes.HWND, ctypes.POINTER(POINT))
u.ClientToScreen.restype = wintypes.BOOL
u.SetWindowPos.argtypes = (wintypes.HWND, wintypes.HWND, ctypes.c_int,
                            ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT)
u.SetWindowPos.restype = wintypes.BOOL
u.ShowWindow.argtypes = (wintypes.HWND, ctypes.c_int)
u.ShowWindow.restype = wintypes.BOOL
u.SetWindowRgn.argtypes = (wintypes.HWND, wintypes.HRGN, wintypes.BOOL)
u.SetWindowRgn.restype = ctypes.c_int
gdi = ctypes.WinDLL("gdi32", use_last_error=True)
gdi.CreateRectRgn.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int)
gdi.CreateRectRgn.restype = wintypes.HRGN
gdi.DeleteObject.argtypes = (wintypes.HGDIOBJ,)
gdi.DeleteObject.restype = wintypes.BOOL
u.GetWindowLongPtrW.argtypes = (wintypes.HWND, ctypes.c_int)
u.GetWindowLongPtrW.restype = ctypes.c_ssize_t
u.SetWindowLongPtrW.argtypes = (wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t)
u.SetWindowLongPtrW.restype = ctypes.c_ssize_t
k.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
k.OpenProcess.restype = wintypes.HANDLE
k.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD,
                                        wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.CloseHandle.argtypes = (wintypes.HANDLE,)

SW_HIDE, SW_SHOWNOACTIVATE, SW_RESTORE = 0, 4, 9
SWP_NOACTIVATE, SWP_SHOWWINDOW, SWP_ASYNCWINDOWPOS = 0x10, 0x40, 0x4000
SWP_FRAMECHANGED = 0x20
HWND_TOPMOST = wintypes.HWND(-1)
GWL_STYLE = -16
WS_THICKFRAME, WS_MAXIMIZEBOX, WS_MINIMIZEBOX = 0x40000, 0x10000, 0x20000


def _process_is_ours(pid):
    handle = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return False
    try:
        text = ctypes.create_unicode_buffer(32768)
        length = wintypes.DWORD(len(text))
        return bool(k.QueryFullProcessImageNameW(handle, 0, text, ctypes.byref(length))
                    and os.path.normcase(text.value) == os.path.normcase(str(CODE)))
    finally:
        k.CloseHandle(handle)


def _window_pid(hwnd):
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def _title(hwnd):
    length = u.GetWindowTextLengthW(hwnd)
    text = ctypes.create_unicode_buffer(length + 1)
    u.GetWindowTextW(hwnd, text, length + 1)
    return text.value


class Overlay:
    def __init__(self):
        self.pid = None
        self.hwnd = None
        self.launched = False
        self.last_rect = None
        self.last_clip = None
        self.last_error = None
        if IDENTITY.exists():
            try:
                data = json.loads(IDENTITY.read_text(encoding="utf-8"))
                pid, hwnd = int(data["pid"]), int(data["hwnd"])
                if (u.IsWindow(hwnd) and _window_pid(hwnd) == pid
                        and _process_is_ours(pid) and TITLE in _title(hwnd)):
                    self.pid, self.hwnd = pid, hwnd
                    self.launched = False  # Refresh session metadata before reusing this window.
            except (ValueError, KeyError, OSError):
                pass

    def _find_window(self):
        if self.hwnd and u.IsWindow(self.hwnd) and _window_pid(self.hwnd) == self.pid and TITLE in _title(self.hwnd):
            return self.hwnd
        candidates = []

        def visit(hwnd, _):
            if (u.GetWindowTextLengthW(hwnd) and TITLE in _title(hwnd)
                    and _process_is_ours(_window_pid(hwnd))):
                candidates.append(int(hwnd))
            return True

        callback = CB(visit)
        u.EnumWindows(callback, 0)
        if len(candidates) == 1:
            self.hwnd = candidates[0]
            self.pid = _window_pid(self.hwnd)
            IDENTITY.write_text(json.dumps({"pid": self.pid, "hwnd": self.hwnd}), encoding="utf-8")
        else:
            self.hwnd = None
        return self.hwnd

    def launch(self):
        if not CODE:
            raise FileNotFoundError("VS Code executable not found: " + str(CODE))
        PROFILE.mkdir(parents=True, exist_ok=True)
        if not TITLE_FILE.exists():
            TITLE_FILE.write_text(TITLE.split()[-1], encoding='ascii')
        WORKSPACE.mkdir(exist_ok=True)
        session_file = WORKSPACE / 'ipd-session.json'
        session_file.write_text(json.dumps(dict(rhinoPid=os.getpid(), session=SESSION,
            root=str(IPD), backup=str(IPD / '00 BACKUPS')), indent=2), encoding='utf-8')
        skill_dir = WORKSPACE / '.cline' / 'skills'
        skill_dir.mkdir(parents=True, exist_ok=True)
        for source in (IPD / 'skills').glob('*/SKILL.md'):
            dest = skill_dir / source.parent.name
            dest.mkdir(exist_ok=True)
            text = source.read_text(encoding='utf-8').replace('<IPD_ROOT>', str(IPD))
            text = text.replace('Resolve this SKILL.md to its physical path (follow directory junctions); IPD_ROOT is the ancestor containing manifest.json and skills/.', 'Read IPD_ROOT from the root field in ipd-session.json in the current workspace.')
            (dest / 'SKILL.md').write_text(text, encoding='utf-8')
        settings = PROFILE / "User" / "settings.json"
        settings.parent.mkdir(exist_ok=True)
        if not settings.exists():
            template = LOCAL / 'settings/vscode.json'
            base = json.loads(template.read_text(encoding='utf-8-sig')) if template.exists() else {}
            base.update({
                'window.title': TITLE,
                "window.titleBarStyle": "native",
                "window.customTitleBarVisibility": "never",
                "window.menuBarVisibility": "hidden",
                "window.commandCenter": False,
                "workbench.layoutControl.enabled": False,
            })
            settings.write_text(json.dumps(base, indent=2), encoding="utf-8")
        if self._find_window():
            self.launched = True
            return
        args = [str(CODE), "--reuse-window", "--user-data-dir", str(PROFILE)]
        if EXTENSIONS.is_dir():
            args.extend(("--extensions-dir", str(EXTENSIONS)))
        args.append(str(WORKSPACE))
        self.pid = subprocess.Popen(args, cwd=str(WORKSPACE)).pid
        self.launched = True
        RhinoApp.WriteLine("Cline overlay: isolated VS Code launched, PID " + str(self.pid))

    def update(self, state):
        # Never launch a new VS Code if Rhino is minimized / tab is inactive.
        if not u.IsWindowVisible(RhinoApp.MainWindowHandle().ToInt64()) or u.IsIconic(RhinoApp.MainWindowHandle().ToInt64()):
            state = (False,)
        if state[0] and not self.launched:
            self.launch()
        hwnd = self._find_window()
        if not hwnd:
            return
        if not state[0]:
            if u.IsWindowVisible(hwnd):
                u.ShowWindow(hwnd, SW_HIDE)
            self.last_rect = None
            return
        # Restrict changes to the HWND whose PID and executable were verified.
        # Keep the isolated overlay borderless; the last test confirmed that
        # restoring WS_CAPTION brought the visible border back.
        style = u.GetWindowLongPtrW(hwnd, GWL_STYLE)
        locked_style = style & ~(0xC00000 | WS_THICKFRAME | WS_MAXIMIZEBOX | WS_MINIMIZEBOX)
        if style != locked_style:
            ctypes.set_last_error(0)
            result = u.SetWindowLongPtrW(hwnd, GWL_STYLE, locked_style)
            if not result and ctypes.get_last_error():
                raise ctypes.WinError(ctypes.get_last_error())
            if not u.SetWindowPos(hwnd, wintypes.HWND(0), 0, 0, 0, 0,
                                  SWP_NOACTIVATE | SWP_FRAMECHANGED | 0x1 | 0x2 | 0x4):
                raise ctypes.WinError(ctypes.get_last_error())
            self.last_clip = None
        if u.IsIconic(hwnd):
            u.ShowWindow(hwnd, SW_RESTORE)
        x, y, width, height = state[1:]
        if width < 100 or height < 100:
            return
        # Align the actual client area, not the outer window. Compare against
        # the ACTUAL rect each tick, so external movement is also corrected.
        client = RECT()
        origin = POINT(0, 0)
        frame = RECT()
        if not (u.GetClientRect(hwnd, ctypes.byref(client))
                and u.ClientToScreen(hwnd, ctypes.byref(origin))
                and u.GetWindowRect(hwnd, ctypes.byref(frame))):
            raise ctypes.WinError(ctypes.get_last_error())
        left = origin.x - frame.left
        top = origin.y - frame.top
        right = frame.right - (origin.x + client.right)
        bottom = frame.bottom - (origin.y + client.bottom)
        desired = (x - left, y - top, width + left + right, height + top + bottom)
        actual = (frame.left, frame.top, frame.right - frame.left, frame.bottom - frame.top)
        if actual != desired or not u.IsWindowVisible(hwnd):
            if not u.SetWindowPos(hwnd, HWND_TOPMOST, *desired,
                                  SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_ASYNCWINDOWPOS):
                raise ctypes.WinError(ctypes.get_last_error())
        self.last_rect = desired
        # Do not let the VS Code title bar obscure Rhino's tab strip. Windows
        # clips the *entire* overlay to its client rectangle (including input).
        client = RECT()
        origin = POINT(0, 0)
        frame = RECT()
        if not (u.GetClientRect(hwnd, ctypes.byref(client))
                and u.ClientToScreen(hwnd, ctypes.byref(origin))
                and u.GetWindowRect(hwnd, ctypes.byref(frame))):
            raise ctypes.WinError(ctypes.get_last_error())
        clip = (origin.x - frame.left, origin.y - frame.top, client.right, client.bottom)
        if clip != self.last_clip:
            left, top, w, h = clip
            region = gdi.CreateRectRgn(left, top, left + w, top + h)
            if not region:
                raise ctypes.WinError(ctypes.get_last_error())
            if not u.SetWindowRgn(hwnd, region, True):
                gdi.DeleteObject(region)
                raise ctypes.WinError(ctypes.get_last_error())
            # SetWindowRgn takes ownership of the region on success.
            self.last_clip = clip

    def stop(self):
        # Do not terminate VS Code: leave the isolated window available for inspection.
        hwnd = self._find_window()
        if hwnd and u.IsWindowVisible(hwnd):
            u.ShowWindow(hwnd, SW_HIDE)