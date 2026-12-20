"""Windows smoke test: no Rhino, registry writes or actual VS Code launches."""
from pathlib import Path
import json, runpy, sys, tempfile
from types import SimpleNamespace as NS
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
source = root / 'core/cline-in-rhino/cline_overlay.py'
for script in root.glob('core/*/*.py'):
    compile(script.read_bytes(), str(script), 'exec')
with tempfile.TemporaryDirectory() as tmp:
    paths = []
    for pid in (111, 222):
        stamp = NS(Ticks=101)
        process = NS(StartTime=NS(ToUniversalTime=lambda: stamp))
        system = NS(Diagnostics=NS(Process=NS(GetCurrentProcess=lambda: process)))
        rhino = NS(RhinoApp=NS(WriteLine=lambda msg: None))
        with patch.dict(sys.modules, {'System':system, 'Rhino':rhino}), patch('os.getpid',return_value=pid), patch('subprocess.Popen') as launch:
            launch.return_value.pid = pid + 1000
            # Redirect output even when running on a machine with a real installation.
            ns = {'__file__':str(source)}
            code = source.read_text(encoding='utf-8').replace("LOCAL = IPD / 'local'", 'LOCAL = Path(' + repr(tmp) + ')')
            exec(compile(code, str(source), 'exec'), ns)
            ns['CODE'] = Path(sys.executable)
            ns['Overlay']().launch()
            assert launch.call_count == 1
            profile = ns['PROFILE']
            paths.append(profile)
            assert str(profile) in launch.call_args.args[0]
            assert json.loads((profile/'User/settings.json').read_text())['window.title'] == ns['TITLE']
            ws = ns['WORKSPACE']
            session = json.loads((ws/'ipd-session.json').read_text(encoding='utf-8'))
            assert session['rhinoPid'] == pid and Path(session['root']) == root
            for name in json.loads((root/'manifest.json').read_text())['skills']:
                text = (ws/'.cline/skills'/name/'SKILL.md').read_text(encoding='utf-8')
                assert 'name: ' + name in text and 'GH_CLINE' not in text
                if name in ('gh-work','gh-clean'):
                    assert str(root) + '/00 BACKUPS' in text and '<IPD_ROOT>' not in text
    assert paths[0] != paths[1]
print('PASS: two simulated sessions, settings, profile isolation, workspace skills, GH backup targets')
