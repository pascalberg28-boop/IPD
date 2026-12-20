# Local pilot validation

## Toolbar migration

The rebuilt library has ID `01d86cf4-24a2-43b5-960f-446e4ed144e8`. Before updating an existing installation, back up toolbar settings and customizations. If Rhino starts normally, close only the previous IPD library (`d903cadf-20e5-4ebb-aa64-537e96630fd7`) in Rhino's toolbar settings before replacing its file. Do not load both versions together or copy old overrides into the new library. If startup hangs, stop the update and diagnose in a separate Rhino scheme; do not reset the entire profile.

After updating, open `core/toolbar/Cline Window.rui` from the checkout, show **Cline Window** and **Cline Commands**, and restore their docking positions. Verify both buttons and restart Rhino to check that the layout reopens. The Python test checks file structure, not startup or window placement.

## Validation checklist

1. From the checkout root, run these checks in PowerShell with Windows Python 3.12. The Python tests are isolated; they do not prove live Rhino behavior. The final command checks installed junctions without changing them. For execution policy restrictions see [skill links](skill-links.md).

   ```powershell
   python -B -W error tests/smoke.py
   python -B -W error tests/exit_windows.py
   python -B -W error tests/cld_toolbar.py
   & .\core\skill-links.ps1
   ```

2. Launch Rhino 8 normally. Select Cline Window; verify overlay placement, resizing, minimizing and tab changes. ClineStart twice must not create duplicates. Verify the optional watcher log after exit.
3. Check all three GH junctions following docs/skill-links.md. Verify Cline loads the central gh-induction, gh-work and gh-clean from both ordinary VS Code and the overlay. Verify the backup target is the checkout's 00 BACKUPS. Stop on stale copies before editing. If MCP has no slots, run MCPStart in the intended Rhino. Never auto-spawn a target.
4. Launch a second Rhino. Check the command history for the busy notice and verify no second overlay opens. With the watcher enabled, test both exit orders and verify LoadMode=1. After the owner exits, run ClineStart in the remaining Rhino, verify the same layout, updated ipd-session.json PID and explicit MCP slot/document. Never edit when ambiguous.
5. Closing the non-owner must leave the overlay running. Closing the owner with the tab active or hidden must close the IPD window, not ordinary VS Code. Check local/logs/ipd_exit.log. An unsaved-work prompt must not be forced closed. Without external Python, check normal Rhino shutdown via RhinoApp.Closing instead.
6. On a disposable unsaved GH definition verify backup contents, archive readability and unique names. Check git status excludes local and 00 BACKUPS. Test a clean machine before release.
7. Verify both toolbar icons and alias targets. Only with explicit permission, test CLDStart in Rhino. With CLD absent, decline the download-page prompt. With CLD installed, verify toggling and restore its prior state. Record skipped cases as untested.
8. Before release, test a fresh clone on a second machine and an approved fast-forward update. Verify local settings, unrelated skills and backups survive. Repeat skill discovery and document targeting. Record actual outcomes in local/settings/ipd-state.json without secrets.
9. Rollback: close Rhino and stop editing settings. Use saved pre-change values for only managed alias, startup, toolbar and MCP entries. If files changed independently, merge those entries manually. Never replace entire profiles or touch legacy source directories. For junctions follow [skill link recovery](skill-links.md).
