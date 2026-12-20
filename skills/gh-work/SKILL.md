---
name: gh-work
description: Independently plan, analyze, optimize, create and edit Rhino 8 Grasshopper 1 definitions. Use for GH_Work, GH Work, /gh-work, parametrisches Grasshopper-Tool, Python-3-Komponente, sliders, geometry inputs, data trees or existing GH components. In Act Mode use official Rhino MCP tools on the active canvas, preserve wires and verify changes. Optionally combine with gh-induction when deriving generative rules from examples.
---

## IPD session and paths (priority over defaults)

Resolve this SKILL.md to its physical path (follow directory junctions); IPD_ROOT is the ancestor containing manifest.json and skills/. Verify the manifest id is ipd. If unresolved, stop before writing; never guess backup paths. The only GH backup directory is IPD_ROOT/00 BACKUPS. Never save ordinary definitions there.

For an IPD overlay, read the current workspace's ipd-session.json before any Rhino operation. Call list_slots first. Match the Rhino process ID to exactly one existing user slot, verify the document with get_context, and pass that explicit slot on EVERY targeted call. If no PID is exposed, require explicit user confirmation of the slot and document before proceeding. Never guess, spawn or fall back to a default slot. Stop on any session mismatch or stale process. Outside an overlay also require an unambiguous user target.


# GH_Work — Cline to Rhino / Grasshopper

Interpret `GH_Work Ich möchte ein Tool, das ...` as a request to **build or modify a usable definition on the active Grasshopper canvas**, not just to write a Python file. Reply in the user's language. Follow the user's requested function rather than recreating a stock example. Use the official McNeel Rhino MCP Platform tools; avoid a new MCP server unless genuinely necessary.

## Independent development and optional integration with gh-induction

- Work independently from requirements, existing definitions and confirmed rules. Develop geometric and mathematical solutions, compare algorithms, and design data flow, component boundaries and validation. Prefer simple, maintainable solutions. No other skill is required.
- Use `gh-induction` when the task requires discovering unknown generative rules from modeled examples. Geometry used as an input, test fixture or illustration is not by itself a trigger. If the rules are already clear, proceed directly. For reconstruction alone, do not initiate canvas work.
- When combined, `gh-induction` guides reconstruction; `gh-work` governs Grasshopper architecture, live edits and the scope of live tests. Share context directly: construction principle, input geometry, independent parameters, dependencies and invariants, constraints and boundary conditions, construction sequence and validation criteria. No formal handoff or duplicate report is needed.
- Reuse prior findings and decisions without repeating analysis. Keep observations, hypotheses and confirmed intent distinct. If a geometric contradiction emerges, revisit only the affected rule. If materially different behaviors remain plausible, ask a focused question before implementing that part. Continue independent work where safe. If `gh-induction` is unavailable, apply these distinctions directly.

## Modes

- **Plan Mode:** Inspect relevant existing geometry and definitions read-only, compare viable approaches, and outline data flow, component architecture and checks. Do not start a session, modify the canvas or project files, or run a solve.
- **Act Mode:** Reuse the agreed plan or work directly from a clear request. Confirm the current target before editing, implement only the requested changes and verify them. Reopen settled decisions only when new evidence materially affects them. A question or analysis request alone does not authorize edits.

## Grounding before editing

1. Inspect `rhino__list_slots` and `rhino__get_context` before acting. Target the **user's Rhino 8 session**, passing its `slot` explicitly if needed. A call without a slot can spawn another Rhino: if the router spawned an empty instance while the user has an open one, stop and ask the user to run `MCPStart` in the intended window. Never silently edit the wrong document.
2. Inspect `rhino__g1_get_canvas_graph` (including data when useful) and the Rhino selection. Start GH1 with `rhino__g1_start` only if needed. Do not clear an existing canvas, close Rhino, overwrite a definition, or replace unrelated geometry. For a new definition, place its components in free canvas space; for a modification, identify the target component by instance GUID and verify its inputs, outputs, and connections first. Ask a focused question only when the intended target or a destructive choice is genuinely ambiguous.
3. Identify the user's inputs, outputs, defaults, slider bounds, access modes (item/list/tree), geometry preview, edge cases, and whether a sample input can be created without changing their existing work. Prefer geometry inputs exposed through suitable GH parameters so the user can attach their own geometry. Keep externally connected inputs intact.

## Build and modify

- Use `rhino__g1_search_components` / `rhino__g1_describe_component` to find available components, especially **Python 3 Script** (Rhino 8 GH1), and `rhino__g1_place_component`, `rhino__g1_place_slider`, `rhino__g1_connect` / `rhino__g1_connect_many` for layout and wiring. Set meaningful numeric slider ranges and integer vs. floating precision; provide appropriate nonnumeric input components when needed.
- The platform's GH1 placement/wiring tools do not themselves set Python source or fully configure script ports. Use the official `rhino__run_python` or `rhino__run_csharp` tool for that **small, in-process RhinoCommon / Grasshopper API step**. With `rhino__run_python`, access the current GH1 document via `Grasshopper.Instances.ActiveCanvas.Document`; look up the exact target with `FindObject(System.Guid('...'), False)` and check its type. Use the Python 3 script component's `SetSource(source)` and `TryGetSource()`; script variable parameters support `Name`, `NickName`, `VariableName`, `PrettyName`, `Access`, `Optional`, and `TypeHints.Select(...)` (check available hint names on the actual Rhino version). Call `Params.OnParametersChanged()` after port changes, expire the solution, then solve. Consult live API types/methods rather than guessing signatures. For `rhino__run_csharp` or `rhino__run_python` that operate on the Rhino document, use injected `__rhino_doc__`, not an assumed active RhinoDoc.
- For additional inputs/outputs, use the component's supported variable-parameter APIs (`CreateParameter`, parameter registration, `OnParametersChanged`) only after inspecting the current component. Map access modes correctly. Do not claim list/tree support has been validated unless actually checked; do not generate extra test cases solely to validate it.
- To change an existing function, update **the same component** rather than deleting/replacing it. Record its GUID and incoming/outgoing wires first; keep compatible port objects, names, and ordering where possible. Do not disconnect or remove an existing port without explaining and obtaining agreement where connections would be lost. Confirm the edited source and relevant connections in the single post-edit check.
- Write self-contained Python 3 code using RhinoCommon and, when useful, Grasshopper APIs. Define outputs on every execution path; handle missing geometry, invalid values, open/closed geometry, tolerances, and unexpected data access without hardcoded test geometry in the production component.

## Verify and hand off

1. **Apply the relevant checks, then stop.** Combine checks in one post-edit pass whenever possible. GH preview geometry is **not baked** into the Rhino document; zero Rhino objects does not prove there is no GH preview.
   - **Technical — after every implementation:** Solve once with `rhino__g1_solve_graph`. Check the changed components' runtime messages, one representative output or count, relevant wires and any edited script source. Query the graph or target only for missing information. Ignore unrelated global errors. Fix concrete issues and re-solve only when necessary.
   - **Geometric — additionally for inductive reconstruction:** Use the same solution to compare representative generated elements with their references in document units and appropriate tolerances. Check relevant relationships, invariants and boundaries, not just counts. State any discrepancy or missing evidence. Matching the reference does not prove generalization.
   - **Extended — only on explicit request:** Test relevant parameter variations, robustness and boundary cases against confirmed rules. Prefer isolated tests; preserve and restore the original state. Otherwise treat the generalization and robustness checks from `gh-induction` as proposed tests, not authorization to vary inputs. Distinguish executed checks from proposals. Avoid unnecessary sweeps and repeated screenshots.
2. If a user-provided input is unavailable and the function cannot otherwise be checked, use at most one clearly labeled, reversible test input when safe; otherwise state that the function could not be tested. Tell the user how to replace a sample input. Avoid destructive alterations to Rhino objects.
3. Save new definitions only on request, at a user-selected destination outside the backup directory. Ask if the destination is missing. Never overwrite an existing file without explicit approval. Verify the saved file.
4. Whenever a backup of a `.gh` file is requested or needed, place it **only** in `<IPD_ROOT>/00 BACKUPS`. Create the directory if it does not exist. Use a unique filename containing the original definition name and a timestamp; never overwrite an existing backup. Do not treat saving the active definition as permission to create a backup, and do not save or overwrite the active `.gh` file unless the user requested it. Verify any backup file exists after writing it.
5. Report what was built or changed on the **actual canvas**, what was verified (including errors or untested modes), how to provide one's own geometry, whether the result is preview-only or baked, and where anything was saved. If the Rhino MCP server is unavailable, explain the blocker rather than presenting an untested Python file as a finished Grasshopper tool.

## Example requests

- `GH_Work Ich möchte ein Tool, das eine Kurve in N gleichmäßig verteilte Punkte teilt.`
- `GH_Work Ändere die vorhandene Python-Komponente: gib zusätzlich die Tangenten aus, aber behalte Slider und Verbindungen.`
- `/gh-work Baue ein Tool für mehrere Eingabekurven mit separaten Ergebniszweigen.`
- Standalone: `/gh-work Verteile entlang dieser Referenzkurve N Punkte mit gleichem Bogenabstand.` The rule is given.
- Combined: `/gh-work Leite aus dieser modellierten Fassade das Wiederholungsmuster ab und parametrisiere es.` Reconstruct the unknown rule before implementing it.
