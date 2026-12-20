# IPD - Inductive Parametric Design

Local pilot for Windows x64, Rhino 8 / GH1, VS Code + configured Cline and the McNeel Rhino MCP Platform. Not a tested release. Python 3 for the optional exit watcher is separate from Rhino Python. Start from a trusted checkout: read manifest.json and skills/ipd-install/SKILL.md before changing the machine. For existing installs read skills/ipd-update/SKILL.md. Resolve all relative paths from this checkout.

ClineStart is an alias for the listener, not a compiled plug-in. Select the Cline Window tab to see the overlay. The first Rhino to start Cline holds a Windows session lock until that process ends. Other Rhinos only start the optional LoadMode watcher. Use ClineStart after the owner exits. The single persistent local/vscode-profile is separate from ordinary VS Code. Keep its window title unchanged. The workspace session marker and project skills refresh on each launch. Always verify the MCP slot and document before editing; the overlay lock does not restrict MCP calls.

00 BACKUPS contains GH backups only. local contains private settings, configuration snapshots, profiles and logs. Neither belongs in Git. Keep a separate offline backup. Never publish third party assets without reviewing redistribution rights, including the toolbar icon. See docs/validation.md before use.
