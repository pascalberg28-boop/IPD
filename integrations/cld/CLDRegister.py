"""Register the CLDStart alias once in the current Rhino profile."""
import os
from Rhino import RhinoApp
from Rhino.ApplicationSettings import CommandAliasList as aliases

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CLDStart.py')
macro = '_-RunPythonScript "{}"'.format(path)
if os.path.isfile(path) and not aliases.IsAlias('CLDStart'):
    aliases.Add('CLDStart', macro)
if aliases.IsAlias('CLDStart') and aliases.GetMacro('CLDStart') == macro:
    RhinoApp.WriteLine('CLDStart registriert.')
else:
    RhinoApp.WriteLine('CLDStart konnte nicht registriert werden.')