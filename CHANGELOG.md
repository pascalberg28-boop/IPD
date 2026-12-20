# Changelog

## 0.1.0-dev — Unreleased

- Added the Rhino 8 overlay with a persistent VS Code profile and a single owning Rhino process per Windows session.
- Added owner-aware shutdown and an optional LoadMode watcher.
- Added ClineStart and optional CLDStart toolbar commands. CLD binaries are not bundled.
- Rebuilt the toolbar with Rhino 8's native RUI writer and new identifiers. Existing installations may need to reopen the toolbar and dock the two tabs again. See [toolbar migration](docs/validation.md#toolbar-migration).
- Centralized the three Grasshopper skills through individual Windows junctions, with migration and recovery instructions.
- Added guided installation, updates, validation checks and MIT licensing.

Pending validation: fresh overlay skill discovery, live MCP target selection, live CLD toolbar behavior, second-machine installation and end-to-end updates.