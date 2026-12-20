"""Exercise WM_CLOSE against temporary native windows, never Rhino or Code."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid
from contextlib import contextmanager

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core/cline-in-rhino'))
from ipd_exit import after_exit, close_window, reserve, release

CHILD = '''
import tkinter as tk, sys
root = tk.Tk()
root.title(sys.argv[1])
root.geometry('80x20+10+10')
root.update()
if sys.argv[2] == 'hidden': root.withdraw()
if sys.argv[2] == 'reject': root.protocol('WM_DELETE_WINDOW', lambda: None)
root.after(15000, root.destroy)
root.after(80, lambda: print('ready', flush=True))
root.mainloop()
'''


@contextmanager
def test_window(title, mode):
    with subprocess.Popen([sys.executable, '-c', CHILD, title, mode],
                          stdout=subprocess.PIPE, text=True) as proc:
        try:
            assert proc.stdout.readline().strip() == 'ready'
            yield proc
        finally:
            if proc.poll() is None:
                proc.terminate()  # Only the disposable tkinter fixture.
            proc.wait(timeout=4)


with tempfile.TemporaryDirectory() as tmp:
    profile = Path(tmp)
    marker = profile / 'workspace/ipd-session.json'
    marker.parent.mkdir()
    marker.write_text(json.dumps({'session': 'owner'}))
    title = 'IPD-Test-' + uuid.uuid4().hex
    lock = 'Local\\' + title
    args = (profile, 'owner', title, sys.executable)
    with test_window('ordinary-test-window', 'visible') as other:
        for mode in ('visible', 'hidden'):
            with test_window(title, mode) as target:
                handle = reserve(lock)
                assert handle
                try:
                    assert after_exit(*args, lock) == 'new owner active'
                finally:
                    release(handle)
                assert after_exit(profile, 'stale', title, sys.executable, lock) == 'session changed'
                assert close_window(profile, 'owner', title, 'wrong.exe', startup=0).startswith('no unique')
                assert target.poll() is None
                assert after_exit(*args, lock) == 'closed'
                assert target.wait(timeout=3) == 0
                assert other.poll() is None
                print('PASS:', mode, 'closed; other window protected')
        with test_window(title, 'reject') as target:
            assert close_window(*args, timeout=0.25).startswith('still open')
            assert target.poll() is None and other.poll() is None
            print('PASS: rejected close is not forced')