#! python 3
"""Toggle optional CLD from Rhino without downloading or installing it."""
import json
import shutil
from pathlib import Path
import os
import time
from System.Diagnostics import Process, ProcessStartInfo
from System.IO import File
from Rhino import RhinoApp

root = os.environ['LOCALAPPDATA']
folder = os.path.dirname(os.path.abspath(__file__))
local = Path(folder).parents[1] / 'local'
config = local / 'settings/ipd-settings.json'
settings = json.loads(config.read_text(encoding='utf-8-sig')) if config.exists() else {}
exe = settings.get('cldPath') or os.path.join(root, 'Programs', 'CLD', 'CLD.exe')
releases = 'https://github.com/MarvinFS/CLD/releases'
data = os.path.join(root, 'CLD')
def offer_download():
    message = 'CLD wurde nicht gefunden. Die Diktierfunktion ist optional.'
    try:
        import clr
        clr.AddReference('PresentationFramework')
        from System.Windows import MessageBox, MessageBoxButton, MessageBoxResult
        answer = MessageBox.Show(message + '\n\nDownloadseite im Browser öffnen?',
                                 'IPD - CLD', MessageBoxButton.YesNo)
        if answer == MessageBoxResult.Yes:
            os.startfile(releases)
    except Exception:
        pass  # The Rhino command line still displays the URL.
    return message + ' ' + releases


def owns_pid(proc):
    try:
        return File.ReadAllText(os.path.join(data, 'daemon.pid')).strip() == str(proc.Id)
    except Exception:
        return False


def hide_overlay(proc):
    # CLD 0.9.1 may show its overlay after reading show_on_startup.
    # Keep ctypes separate from Rhino's embedded Python runtime.
    helper = ProcessStartInfo()
    python = settings.get('pythonwPath') or shutil.which('pythonw.exe')
    if not python or not os.path.isabs(python) or not os.path.isfile(python):
        return False
    helper.FileName = python
    helper.UseShellExecute = False
    helper.CreateNoWindow = True
    helper.WorkingDirectory = folder
    for key in ('PYTHONHOME', 'PYTHONPATH'):
        helper.EnvironmentVariables.Remove(key)
    path = os.path.join(folder, 'CLDOverlay.py')
    helper.Arguments = '-I -S "{}" {}'.format(path, proc.Id)
    guard = Process.Start(helper)
    if guard.WaitForExit(150):
        raise RuntimeError('Exit {}'.format(guard.ExitCode))
    return True


def toggle():
    if not os.path.isabs(exe) or os.path.basename(exe).lower() != 'cld.exe':
        return 'IPD: cldPath muss der absolute Pfad zu CLD.exe sein.'
    if not os.path.isfile(exe):
        return offer_download()
    failure = 'CLD konnte nicht gestartet werden.'
    try:
        session = Process.GetCurrentProcess().SessionId
        active = [p for p in Process.GetProcessesByName('CLD')
                  if p.SessionId == session and not p.HasExited
                  and p.MainModule.FileName.lower() == exe.lower()]
        if active:
            failure = 'CLD konnte nicht beendet werden.'
            if len(active) != 1 or not owns_pid(active[0]):
                return u'CLD l\u00e4uft bereits. Beenden nicht m\u00f6glich.'
            proc = active[0]
            File.WriteAllText(os.path.join(data, 'daemon.shutdown'), str(proc.Id))
            return 'CLD erfolgreich beendet.' if proc.WaitForExit(6000) else failure

        info = ProcessStartInfo()
        info.FileName = exe
        info.WorkingDirectory = os.path.dirname(exe)
        info.UseShellExecute = False
        for key in ('PYTHONHOME', 'PYTHONPATH'):
            info.EnvironmentVariables.Remove(key)
        Process.Start(info)
        for _ in range(80):
            time.sleep(0.1)
            for proc in Process.GetProcessesByName('CLD'):
                try:
                    if (not owns_pid(proc) or proc.SessionId != session or
                            proc.MainModule.FileName.lower() != exe.lower() or proc.WaitForExit(350)):
                        continue
                except Exception:
                    continue
                try:
                    hidden = hide_overlay(proc)
                except Exception:
                    hidden = False
                if proc.HasExited:
                    return failure
                if not hidden:
                    return 'CLD gestartet. Fensterhilfe konnte nicht gestartet werden.'
                return 'CLD erfolgreich gestartet.'
        return failure
    except Exception:
        return failure


result = toggle()
RhinoApp.WriteLine(result)
try:
    (local / 'logs').mkdir(parents=True, exist_ok=True)
    (local / 'logs/CLDStart.status').write_text(result, encoding='utf-8')
except OSError:
    RhinoApp.WriteLine('IPD: Statusdatei konnte nicht geschrieben werden.')