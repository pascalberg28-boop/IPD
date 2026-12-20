# IPD - Inductive Parametric Design

The three GH skills live only under skills/. Installation registers individual Windows junctions in the user's global Cline skills directory. Only ipd-install and ipd-update are copied to the overlay workspace. See docs/skill-links.md before moving a checkout or switching versions.

Local pilot for Windows x64, Rhino 8 / GH1, VS Code + configured Cline and the McNeel Rhino MCP Platform. Not a tested release. Python 3 for the optional exit watcher is separate from Rhino Python. Start from a trusted checkout: read manifest.json and skills/ipd-install/SKILL.md before changing the machine. For existing installs read skills/ipd-update/SKILL.md. Resolve all relative paths from this checkout.

ClineStart is an alias for the listener, not a compiled plug-in. Select the Cline Window tab to see the overlay. The first Rhino to start Cline holds a Windows session lock until that process ends. Other Rhinos only start the optional LoadMode watcher. Use ClineStart after the owner exits. The single persistent local/vscode-profile is separate from ordinary VS Code. Keep its window title unchanged. The workspace session marker and project skills refresh on each launch. Always verify the MCP slot and document before editing; the overlay lock does not restrict MCP calls.

The same RUI includes Cline Commands: ClineStart loads the overlay; CLDStart toggles optional dictation software. Register both aliases even without CLD. Only the Rhino scripts are bundled. If CLD is missing the button offers to open https://github.com/MarvinFS/CLD/releases without installing anything. For custom locations set cldPath to the absolute CLD.exe path in local/settings/ipd-settings.json. An external Python 3 interpreter (pythonwPath) is optional for hiding the CLD overlay. IPD does not configure microphones, models or shortcuts.

00 BACKUPS contains GH backups only. local contains private settings, configuration snapshots, profiles and logs. Neither belongs in Git. Keep a separate offline backup. Never publish third party assets without reviewing redistribution rights, including the toolbar icons. See docs/validation.md before use.
