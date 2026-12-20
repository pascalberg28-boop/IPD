"""Validate the portable toolbar and mock all Rhino, browser and CLD calls."""
import base64
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / 'manifest.json').read_text())
cld = manifest['optionalExternal']['CLD']
folder = root / cld['scripts']
for path in folder.glob('*.py'):
    compile(path.read_bytes(), str(path), 'exec')
toolbar = manifest['toolbar']
rui = ET.parse(root / toolbar['file'])
bars = rui.findall('tool_bars/tool_bar')
assert [b.findtext('text/locale_1033') for b in bars] == toolbar['tabs']
assert not bars[0].findall('tool_bar_item')
# Check the disk format emitted by Rhino 8, not the per-profile XML overrides.
buttons = bars[1].findall('tool_bar_item')
assert len(buttons) == len(toolbar['commands']) == 2
assert len(rui.findall('macros/macro_item')) == len(rui.findall('icons/icon')) == 2
ids = [e.get('guid') for e in rui.iter() if 'guid' in e.attrib]
assert all(ids) and len(ids) == len(set(ids))
images = set()
for button, command in zip(buttons, toolbar['commands']):
    macro = rui.find("macros/macro_item[@guid='%s']" % button.findtext('left_macro_id'))
    assert macro is not None and macro.findtext('script') == command
    icon = rui.find("icons/icon[@guid='%s']" % macro.get('bitmap_id'))
    assert icon is not None
    image = icon.find('light/{http://www.w3.org/2000/svg}svg/{http://www.w3.org/2000/svg}image')
    assert image is not None
    prefix, data = image.get('href', '').split(',', 1)
    assert prefix == 'data:image/png;base64'
    png = base64.b64decode(data, validate=True)
    assert png.startswith(b'\x89PNG\r\n\x1a\n')
    images.add(png)
assert len(images) == 2
assert not any({'file_guid', 'control_source', 'source_tool_bar_guid'} & set(e.attrib) for e in rui.iter())
print('PASS: standalone toolbar, two local macros and icons')

proc, file, dialog, app = Mock(), Mock(), Mock(), Mock()
modules = {'Rhino': NS(RhinoApp=app), 'System.Diagnostics': NS(Process=proc, ProcessStartInfo=Mock()),
           'System.IO': NS(File=file), 'clr': Mock(), 'System.Windows': NS(MessageBox=dialog,
           MessageBoxButton=NS(YesNo=4), MessageBoxResult=NS(Yes=6))}
with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, modules), patch.dict(os.environ, {'LOCALAPPDATA': tmp}), patch.object(os, 'startfile', create=True) as browser:
    source = (folder / 'CLDStart.py').read_bytes()
    def run():
        ns = {'__file__': str(Path(tmp) / 'integrations/cld/CLDStart.py')}
        exec(compile(source, ns['__file__'], 'exec'), ns)
        return ns['result']
    dialog.Show.return_value = 7
    assert 'nicht gefunden' in run()
    browser.assert_not_called()
    dialog.Show.return_value = 6
    assert cld['source'] in run()
    browser.assert_called_once_with(cld['source'])
    proc.Start.assert_not_called()
    exe = Path(tmp) / 'Programs/CLD/CLD.exe'
    exe.parent.mkdir(parents=True)
    exe.touch()
    child = Mock(Id=42, SessionId=9, HasExited=False, MainModule=NS(FileName=str(exe)))
    proc.GetCurrentProcess.return_value.SessionId = 9
    proc.GetProcessesByName.side_effect = [[], [child], [child]]
    file.ReadAllText.return_value = '42'
    child.WaitForExit.side_effect = [False, True]
    with patch('shutil.which', return_value=None):
        assert 'CLD gestartet' in run()
    proc.Start.assert_called_once()
    assert 'erfolgreich beendet' in run()
    file.WriteAllText.assert_called_once_with(str(Path(tmp)/'CLD/daemon.shutdown'), '42')
    assert dialog.Show.call_count == 2
print('PASS: missing CLD, decline/accept, simulated start and stop')