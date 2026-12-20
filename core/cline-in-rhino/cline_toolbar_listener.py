#! python 3
r"""Rhino 8 Cline Window live toolbar geometry and overlay controller.

Install: add `_-RunPythonScript (C:\path\to\cline_toolbar_listener.py)`
to Rhino Options > General > Startup commands. Running again replaces the existing
in-process timer. No toolbar or plugin is modified.
"""

import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import subprocess
import sys

import clr
for assembly in ("PresentationCore", "PresentationFramework", "WindowsBase"):
    clr.AddReference(assembly)

import System
from System import IntPtr
from System.Reflection import BindingFlags
from System.Windows import Point
from System.Windows.Interop import HwndSource
from System.Windows.Media import VisualTreeHelper
from System.Windows.Threading import DispatcherTimer
from Rhino import RhinoApp

ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from cline_overlay import Overlay, SETTINGS, IPD, SESSION, TITLE, CODE, PROFILE
from ipd_singleton import reserve, release
import shutil
WATCH_DIR = IPD / 'core/loadmode-watcher'
if str(WATCH_DIR) not in sys.path:
    sys.path.insert(0, str(WATCH_DIR))
TARGET_LIBRARY = "Cline Window"
TARGET_TOOLBAR = "Cline Window"
TIMER_KEY = "ClineRhino.ToolbarListener.Timer.v1"
WATCH_KEY = "ClineRhino.LoadModeWatch.Pid.v1"
WATCH_PYTHON = Path(SETTINGS.get('pythonwPath') or shutil.which('pythonw.exe') or '.')
FLAGS = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_ENUM_PROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
_user32.EnumChildWindows.argtypes = (wintypes.HWND, _ENUM_PROC, wintypes.LPARAM)
_user32.EnumChildWindows.restype = wintypes.BOOL
_user32.IsWindowVisible.argtypes = (wintypes.HWND,)
_user32.IsWindowVisible.restype = wintypes.BOOL


def _start_loadmode_watch():
    """Keep the watcher separate so it survives Rhino's settings write on exit."""
    domain = System.AppDomain.CurrentDomain
    pid = os.getpid()
    if domain.GetData(WATCH_KEY) == pid:
        return
    if not WATCH_PYTHON.is_file():
        raise FileNotFoundError("Watcher Python not found: " + str(WATCH_PYTHON))
    from rhino_loadmode_watch import creation_time, kernel32
    created = creation_time(kernel32.GetCurrentProcess())
    env = os.environ.copy()
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    subprocess.Popen([str(WATCH_PYTHON), str(WATCH_DIR / "rhino_loadmode_watch.py"),
                      str(pid), str(created)], cwd=str(ROOT), env=env,
                     creationflags=subprocess.CREATE_NO_WINDOW)
    domain.SetData(WATCH_KEY, pid)
    RhinoApp.WriteLine("Cline Window: IronPython exit watcher started for Rhino PID " + str(pid))


def _close_on_exit(sender, args):
    from ipd_exit import close_window
    listener = System.AppDomain.CurrentDomain.GetData(TIMER_KEY)
    if listener is not None:
        listener.timer.Stop()
        close_window(PROFILE, SESSION, TITLE, CODE, timeout=1, startup=0)


def _watch_overlay_exit():
    try:
        if not WATCH_PYTHON.is_file():
            raise FileNotFoundError(str(WATCH_PYTHON))
        from rhino_loadmode_watch import creation_time, kernel32
        created = creation_time(kernel32.GetCurrentProcess())
        env = os.environ.copy()
        env.pop('PYTHONHOME', None)
        env.pop('PYTHONPATH', None)
        subprocess.Popen([str(WATCH_PYTHON), str(ROOT / 'ipd_exit.py'), str(os.getpid()),
                          str(created), SESSION, TITLE, str(CODE)], cwd=str(ROOT), env=env,
                         creationflags=subprocess.CREATE_NO_WINDOW)
    except Exception as error:
        RhinoApp.Closing += _close_on_exit
        RhinoApp.WriteLine('IPD: Rhino Closing fallback: ' + str(error))


def _get_property(obj, name):
    prop = obj.GetType().GetProperty(name, FLAGS)
    if prop is None:
        raise AttributeError("Rhino UI property not found: " + name)
    return prop.GetValue(obj)


def _toolbar_id():
    # RhinoCommon supplies identity, not selected tab or toolbar viewport bounds.
    for toolbar_file in RhinoApp.ToolbarFiles:
        if toolbar_file.Name != TARGET_LIBRARY:
            continue
        for index in range(toolbar_file.ToolbarCount):
            toolbar = toolbar_file.GetToolbar(index)
            if toolbar and toolbar.Name == TARGET_TOOLBAR:
                return toolbar.Id
    return None


def _wpf_roots():
    main = RhinoApp.MainWindowHandle().ToInt64()
    handles = []

    def collect(handle, _):
        # Includes floating docks; no screen coordinate or window index is assumed.
        handles.append(int(handle))
        return True

    callback = _ENUM_PROC(collect)
    _user32.EnumChildWindows(main, callback, 0)
    handles.insert(0, main)
    # The enumerated children cover docked toolbars. Also inspect owned
    # top-level windows so a floating Rhino toolbar remains discoverable.
    process_id = wintypes.DWORD()
    _user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
    _user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    _user32.GetWindowThreadProcessId(main, ctypes.byref(process_id))

    def collect_top(handle, _):
        owner_pid = wintypes.DWORD()
        _user32.GetWindowThreadProcessId(handle, ctypes.byref(owner_pid))
        if owner_pid.value == process_id.value:
            handles.append(int(handle))
        return True

    _user32.EnumWindows.argtypes = (_ENUM_PROC, wintypes.LPARAM)
    _user32.EnumWindows.restype = wintypes.BOOL
    top_callback = _ENUM_PROC(collect_top)
    _user32.EnumWindows(top_callback, 0)
    for handle in dict.fromkeys(handles):
        if not _user32.IsWindowVisible(handle):
            continue
        source = HwndSource.FromHwnd(IntPtr(handle))
        if source is not None and source.RootVisual is not None:
            yield source.RootVisual


def _widget(visual):
    tag = getattr(visual, "Tag", None)
    return getattr(tag, "Widget", None) if tag is not None else None


def _walk(visual):
    yield visual
    for index in range(VisualTreeHelper.GetChildrenCount(visual)):
        yield from _walk(VisualTreeHelper.GetChild(visual, index))


def _physical_rectangle(visual):
    # WPF PointToScreen converts device-independent coordinates using the
    # actual monitor transform; rounding edges avoids DPI scaling drift.
    top_left = visual.PointToScreen(Point(0, 0))
    bottom_right = visual.PointToScreen(Point(visual.ActualWidth, visual.ActualHeight))
    x, y = round(top_left.X), round(top_left.Y)
    return (x, y, round(bottom_right.X) - x, round(bottom_right.Y) - y)


def _sample():
    toolbar_id = _toolbar_id()
    if toolbar_id is None:
        return (False,)
    for root in _wpf_roots():
        for visual in _walk(root):
            widget = _widget(visual)
            if widget is None or widget.GetType().Name != "TabPanelCollectionControl":
                continue
            collection = _get_property(widget, "Controller")
            # Search actual collection membership: other containers may have
            # an identically named tab and tab placement can change at runtime.
            if not any(item.Id == toolbar_id for item in _get_property(collection, "Items")):
                continue
            state = _get_property(widget, "ControllerState")
            if state.SelectedItemId != toolbar_id or not visual.IsVisible:
                return (False,)
            for child in _walk(visual):
                control = _widget(child)
                if control is None or control.GetType().Name != "ToolBarControl":
                    continue
                if _get_property(control, "Controller").Id != toolbar_id:
                    continue
                if not child.IsVisible or child.ActualWidth <= 0 or child.ActualHeight <= 0:
                    return (False,)
                x, y, width, height = _physical_rectangle(child)
                if width > 0 and height > 0:
                    return (True, x, y, width, height)
            return (False,)
    return (False,)


class Listener:
    def __init__(self):
        self.last_error = None
        self.overlay = Overlay()
        self.timer = DispatcherTimer()
        self.timer.Interval = System.TimeSpan.FromMilliseconds(100)
        self.timer.Tick += self.tick

    def tick(self, sender, args):
        try:
            # Start VS Code independently of which Rhino panel is active.
            if not self.overlay.launched:
                self.overlay.launch()
            state = _sample()
            # Run every tick: minimization is independent of toolbar geometry.
            self.overlay.update(state)
            self.last_error = None
        except Exception as exc:
            # Do not silently interpret an API failure as an inactive tab.
            message = f"{type(exc).__name__}: {exc}"
            if message != self.last_error:
                RhinoApp.WriteLine("Cline Window listener error: " + message)
                self.last_error = message

    def stop(self):
        self.timer.Stop()
        self.timer.Tick -= self.tick
        self.overlay.stop()


_domain = System.AppDomain.CurrentDomain
if SETTINGS.get('loadModeWatcher'):
    try:
        _start_loadmode_watch()
    except Exception as error:
        RhinoApp.WriteLine('IPD: optional watcher unavailable: ' + str(error))

# The watcher belongs to each Rhino process; only the overlay is exclusive.
def _start_overlay():
    previous = _domain.GetData(TIMER_KEY)
    if previous is None:
        handle = reserve()
        if handle is None:
            RhinoApp.WriteLine('IPD: Cline ist bereits in einer anderen Rhino-Instanz aktiv. Nach deren Ende: ClineStart.')
            return
    else:
        handle = previous.reservation
    try:
        listener = Listener()
        listener.reservation = handle
        listener.overlay.launch()
        if previous is not None:
            previous.stop()
        _domain.SetData(TIMER_KEY, listener)
        listener.tick(None, None)
        listener.timer.Start()
        if previous is None:
            _watch_overlay_exit()
    except Exception:
        if previous is None:
            _domain.SetData(TIMER_KEY, None)
            release(handle)
        raise
    RhinoApp.WriteLine('IPD: Cline Window aktiv (100 ms).')


_start_overlay()
