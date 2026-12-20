# IPD - Inductive Parametric Design

Local pilot for Windows x64, Rhino 8 / GH1, VS Code + configured Cline and the McNeel Rhino MCP Platform. Not a tested release. Python 3 for the optional exit watcher is separate from Rhino Python. Start from a trusted checkout: read manifest.json and skills/ipd-install/SKILL.md before changing the machine. For existing installs read skills/ipd-update/SKILL.md. Resolve all relative paths from this checkout.

ClineStart is an alias for the listener, not a compiled plug-in. Select the Cline Window tab to see the overlay. Each Rhino process gets a separate VS Code data directory and workspace under local/vscode-profiles. New profiles may require workspace trust, opening Cline and authentication. Profiles may accumulate; do not remove profiles belonging to running processes. Project skills are generated at launch; global skills stay untouched. Check skill precedence before editing. The MCP server is shared logically: explicit slot selection is required, not enforced by the transport.

00 BACKUPS contains GH backups only. local contains private settings, configuration snapshots, profiles and logs. Neither belongs in Git. Keep a separate offline backup. Never publish third party assets without reviewing redistribution rights, including the toolbar icon. See docs/validation.md before use.
