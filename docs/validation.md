# Local pilot validation

1. Run tests/smoke.py with Windows Python 3.12. This is a simulation, not a Rhino test.
2. Launch Rhino 8 normally. Select Cline Window; verify overlay placement, resizing, minimizing and tab changes. ClineStart twice must not create duplicates. Verify the optional watcher log after exit.
3. In the overlay check that the active gh-work and gh-clean instructions reference the current checkout and 00 BACKUPS, not legacy global paths. If not, stop before any edits. If MCP has no slots, run MCPStart in the intended Rhino. Never auto-spawn a target.
4. Launch a second Rhino. Check the command history for the busy notice and verify no second overlay opens. With the watcher enabled, test both exit orders and verify LoadMode=1. After the owner exits, run ClineStart in the remaining Rhino, verify the same layout, updated ipd-session.json PID and explicit MCP slot/document. Never edit when ambiguous.
5. On a disposable unsaved GH definition verify backup contents, archive readability and unique names. Check git status excludes local and 00 BACKUPS. Test a clean machine before release.
6. Rollback: close Rhino and stop editing settings. Use saved pre-change values for only managed alias, startup, toolbar and MCP entries. If files changed independently, merge those entries manually. Never replace entire profiles or touch legacy source directories.
