# Local pilot validation

1. Run tests/smoke.py with Windows Python 3.12. This is a simulation, not a Rhino test.
2. Launch Rhino 8 normally. Select Cline Window; verify overlay placement, resizing, minimizing and tab changes. ClineStart twice must not create duplicates. Verify the optional watcher log after exit.
3. In the overlay check that the active gh-work and gh-clean instructions reference the current checkout and 00 BACKUPS, not legacy global paths. If not, stop before any edits. If MCP has no slots, run MCPStart in the intended Rhino. Never auto-spawn a target.
4. Open two disposable Rhino sessions with different documents. From each overlay check ipd-session.json, list_slots, then explicit get_context and g1_get_canvas_graph for the matching existing slot. Verify different documents, close one Rhino and check the other overlay. Do not edit if ambiguous.
5. On a disposable unsaved GH definition verify backup contents, archive readability and unique names. Check git status excludes local and 00 BACKUPS. Test a clean machine before release.
6. Rollback: close Rhino and stop editing settings. Use saved pre-change values for only managed alias, startup, toolbar and MCP entries. If files changed independently, merge those entries manually. Never replace entire profiles or touch legacy source directories.
