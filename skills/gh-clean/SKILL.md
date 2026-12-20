---
name: gh-clean
description: Audit and improve existing Rhino 8 Grasshopper 1 definitions while preserving geometry, behavior and canvas architecture. Use for /gh-clean, GH Clean, GH_Clean, Performance, Nomenklatur, Codequalität, Datenfluss, Redundanzen or Robustheit in existing Grasshopper definitions. Plan Mode is read-only. In Act Mode implement only requested or approved changes with a backup and before/after checks.
---

## IPD session and paths (priority over defaults)

Resolve this SKILL.md to its physical path (follow directory junctions); IPD_ROOT is the ancestor containing manifest.json and skills/. Verify the manifest id is ipd. If unresolved, stop before writing; never guess backup paths. The only GH backup directory is IPD_ROOT/00 BACKUPS. Never save ordinary definitions there.

For an IPD overlay, read the current workspace's ipd-session.json before any Rhino operation. Call list_slots first. Match the Rhino process ID to exactly one existing user slot, verify the document with get_context, and pass that explicit slot on EVERY targeted call. If no PID is exposed, require explicit user confirmation of the slot and document before proceeding. Never guess, spawn or fall back to a default slot. Stop on any session mismatch or stale process. Outside an overlay also require an unambiguous user target.


# GH Clean — Existing Grasshopper definitions

Improve the implementation without redesigning the system. Reply in the user's language. Keep analysis thorough and reporting concise.

## Scope and collaboration

- `/gh-clean` alone requests a full audit, not edits. Accept natural language, combined focus areas and restrictions to selections, groups, components or branches. A named area alone requests an audit of that area. Respect narrower instructions, including analysis only, in either mode.
- Default to the entire active definition. For selected-only requests use the Grasshopper canvas selection, not the Rhino object selection. If empty or ambiguous, clarify rather than expanding scope. Inspect dependencies outside the scope only as needed; do not edit them without approval.
- Conduct audits independently. For live implementation invoke `gh-work` and follow its Rhino MCP, editing and verification rules. `gh-clean` determines scope, invariants and acceptance criteria. Use `gh-induction` only when reconstruction of unknown geometric rules from examples is actually required. Share findings; do not repeat analysis or reports.
- Preserve geometry, parametric behavior, component identities, ports and order, wires, positions, groups, data trees, preview settings, controls, materials, layers and block relationships. Only change the aspects explicitly authorized. Keep the existing component split. Do not silently change type hints, access modes, tolerances or defaults.
- Structural refactoring, deleting apparently unused objects and visual layout work (moving, aligning, grouping or rerouting) are separate, explicit opt-ins. Never bake, overwrite the active file or save a modified definition without a specific request.

## Plan Mode

1. Read only. Inspect `rhino__list_slots` first. Use an explicit existing user slot for `rhino__get_context`, `rhino__get_selection` and `rhino__g1_get_canvas_graph`. Confirm the active GH document. Never spawn a session, start GH, solve, expire components, change selection, edit files or create backups. If unavailable, explain the blocker; never substitute an unrelated saved file.
2. Map relevant GUIDs, inputs, outputs, intermediate parameters, recipients and tree behavior. Inspect existing volatile data, timings, messages and script source where available. Do not execute inspected source. Mark inaccessible scripts, clusters or missing data as coverage limitations.
3. Apply only the requested review areas below. Rank findings by likely benefit, evidence and risk. Distinguish **observed facts**, **potential improvements** and **recommended changes**. Do not infer intent from geometry or names alone.
4. Give a short high-level report with the main findings, priorities, proposed scope and checks. Ask only about ambiguities that materially affect the result. Stop before implementation.

## Review areas

### Performance

- Rank actual hot spots before optimizing. Examine repeated searches, invariant operations inside loops, redundant intersections, boolean operations, exact bounds, conversions, copies, meshing, preview rebuilds and repeated construction of equivalent parts.
- Prefer simple local reuse. Check equality, transforms, orientation, tolerances and mutability before sharing geometry. Prefer per-solution caches; persistent caches need complete invalidation for relevant changes and bounded lifetime. Do not remove necessary validation.
- Separate component processor times, their sum and elapsed solve time. Existing timings can come from different solutions. Label snapshots as such. Compare like-for-like inputs, solve scope, preview, compilation and cache state; report regressions too. Never claim speedups from incomplete or failed outputs. Run repeated benchmarks only on request.

### Nomenclature / Nomenklatur

- Trace each data stream from its producer through relays to all consumers. Inspect merges, conversions, tree operations and transformations before treating values as identical. Distinguish homonyms, e.g. storey labels versus storey solids.
- Derive the vocabulary from this project, not a fixed building dictionary. Prefer one name for unchanged data and related names for derived states: subject + geometry kind + qualifier. Match language, casing, singular/plural and established Rhino terms. Preserve meaningful type variants. Use valid identifiers; prefer ASCII transliterations for German script identifiers.
- Prepare a per-component, per-port mapping keyed by GUID and direction. Include relevant intermediate nicknames. Check collisions, reserved words, external consumers, dynamic access, string-based lookups and bindings. Preserve built-in port contracts, standard diagnostic outputs and unrelated labels. Flag unresolved public or external dependencies rather than guessing.
- When approved, synchronize display names, script variables, signatures and actual name-based references. Use language-aware, scope-aware changes, not global text substitution. Do not rename unrelated local symbols, API members, layer names or block definitions. Check syntax and read back effective names and source.

### Code quality / Codequalität

Identify unnecessary work, dead code, stale comments, duplicated logic and misleading names. Check dynamic references and side effects before removal. Prefer readable local simplifications over new dependencies, global state or wholesale rewrites. Similar code in independent components is not necessarily repeated computation.

### Data flow and redundancy / Datenfluss und Redundanzen

Trace equivalent upstream operations and unnecessary conversions, duplication, grafting, flattening or repeated list matching. Compare input values, settings, tree paths, ordering and semantics, not just component names or wires. An unconnected output may support preview, debugging or future use. Report structural opportunities separately; do not automatically merge or delete.

### Robustness / Robustheit

Check missing references, nulls, invalid or degenerate geometry, type conversion, units, tolerances, boundary conditions and error handling. Separate existing warnings from newly introduced failures. Do not mask errors, change accepted inputs or invent fallback geometry to make checks pass.

## Act Mode

1. Reuse an approved plan or a clear direct implementation request. A question or mode switch alone is not blanket permission. Reconfirm active slot, document, GUIDs and relevant source, wiring and input state. Reassess only changed assumptions. Pause affected work if scope or intent is unclear.
2. Before edits, capture the live definition including unsaved edits as a unique `.gh` backup **only** in `<IPD_ROOT>/00 BACKUPS`. Create the directory if needed. Include the definition name, timestamp and unique suffix. Verify existence, nonzero size and archive readability without replacing or opening the active document. If backup fails, stop before editing.
3. Record an in-memory baseline and rollback information: component and port GUIDs, ordered connections, layout, affected source and settings, existing messages, representative outputs, tree paths and branch counts. Capture meaningful geometry checks and available performance data. Do not assume a prior report describes the current inputs. Check for document-writing or external side effects before solving; pause if an unsafe effect cannot be avoided.
4. Apply only approved, reversible changes in place. Preflight mappings and syntax. Preserve existing parameter objects and use undo support. Confirm the target has not changed immediately before writing. Do not delete and recreate components to simplify editing.
5. Solve once with `rhino__g1_solve_graph` and check the resulting graph, including downstream consumers. Compare identities, exact wire endpoints and order, effective port settings, source, paths, counts, messages and representative values. Compare geometry as appropriate: position, bounds, orientation, dimensions, topology, validity, volume or instance transforms within document tolerances. Counts alone do not prove equivalence. Do not vary sliders or run extended tests unless requested.
6. Investigate conflicting solve and graph statuses; disclose unresolved discrepancies. Correct concrete regressions within scope or revert affected edits, then recheck only as necessary. Do not silently broaden scope to repair unrelated failures. If safe rollback is uncertain, stop, preserve user work and report the backup and remaining issue. Functional equivalence takes precedence over speed.
7. Report changes, meaningful before/after results, checks passed, regressions or unverified behavior, backup path and save status. Keep technical detail optional. Distinguish measured results from expectations and live canvas changes from saved files.

## Examples

- `/gh-clean` — audit all five areas, no edits.
- `/gh-clean Performance und Datenfluss, nur die Auswahl` — inspect only the selected GH components and necessary dependencies.
- `/gh-clean Nomenklatur` — propose consistent naming families and a mapping, no renaming yet.
- `/gh-clean Setze nur die freigegebenen Umbenennungen um` — in Act Mode apply the agreed mapping and verify the affected paths.
- `/gh-clean Optimiere nur die drei rechenintensivsten Komponenten` — in Act Mode use verified timings and preserve the architecture. If ranking is unavailable, state the limitation rather than guessing.
