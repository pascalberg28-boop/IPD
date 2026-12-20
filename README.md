# IPD — Inductive Parametric Design

IPD helps designers turn modeled examples into editable Grasshopper definitions. Start with geometry in Rhino, describe what should stay fixed and what should vary, then use Cline to investigate the construction rules before building the definition.

**Development preview · 0.1.0-dev · Windows x64 · Rhino 8 / Grasshopper 1**

Clean-machine installation and end-to-end updates still need validation. Start with a disposable model.

## The method

Imagine a row of fins along a curved facade. A single model might fit two rules: keep the number of fins fixed, or keep their spacing fixed. Extending the facade reveals the difference. IPD separates what can be measured from what must be inferred, so you can choose the rule before the agent builds it.

## Requirements

- Windows x64, Rhino 8 with Grasshopper 1, Git, and VS Code with Cline configured for your own model provider.
- McNeel Rhino MCP Platform for live access. The installation workflow can help you obtain it through Rhino PackageManager with your approval.
- Optional: external Windows Python 3 for watcher features and tests, separate from Rhino Python. CLD dictation is also optional.

## Install with Cline

1. With repository access, clone the project into a permanent folder. From PowerShell in its intended parent directory:

   ```powershell
   git clone https://github.com/pascalberg28-boop/IPD.git
   ```

2. Open the cloned `IPD` folder in ordinary VS Code. Review the [manifest](manifest.json) and [installation instructions](skills/ipd-install/SKILL.md). Do not copy another user's settings or credentials.
3. Paste this into Cline in **Plan** mode. Referencing the file directly works without a registered installation skill:

   > Read README.md, manifest.json and skills/ipd-install/SKILL.md in this checkout. Check prerequisites without changing anything. Show me the detected paths, conflicts and proposed changes. Leave automatic startup and the LoadMode watcher disabled unless I opt in.

4. Review the plan. In **Act** mode, ask Cline to apply the approved steps, preserve unrelated settings and report which [validation checks](docs/validation.md) actually passed.

The installer registers three individual Windows directory junctions in the global Cline skills folder. Both ordinary Cline and the Rhino overlay use the same source files. Only `ipd-install` and `ipd-update` are copied into the overlay workspace. Read [Skill links](docs/skill-links.md) before moving the checkout or switching versions.

## First session

Open Rhino and a blank Grasshopper definition. Run `ClineStart` and select the **Cline Window** tab. This alias starts a script, not a compiled Rhino plug-in. The overlay uses a separate persistent VS Code profile. Keep its window title unchanged.

Try this in **Plan** mode after drawing a curve:

> /gh-work Verify the Rhino document and active Grasshopper definition. Explain how to place 12 equally spaced points along my open curve, including both endpoints. Do not edit anything.

After confirming the target, switch to **Act** mode:

> Build the proposed definition with an adjustable point count. Verify the count and endpoints. Preview only; do not bake or save.

### Skills

| Skill | When to use it | Example request |
| --- | --- | --- |
| [gh-induction](skills/gh-induction/SKILL.md) | Infer rules from examples | Which dimensions repeat across these panels? Separate measurements from assumptions. |
| [gh-work](skills/gh-work/SKILL.md) | Build or modify a definition | Add a spacing slider and preserve the existing output wires. |
| [gh-clean](skills/gh-clean/SKILL.md) | Audit an existing definition | Identify redundant operations without editing the canvas. |
| [ipd-install](skills/ipd-install/SKILL.md) | Configure this computer | Check prerequisites and propose an installation plan. |
| [ipd-update](skills/ipd-update/SKILL.md) | Review updates or repair links | Check the installed revision and report missing skill links. |

The **Cline Commands** toolbar also includes `CLDStart`. It toggles optional dictation software or offers to open the [CLD releases page](https://github.com/MarvinFS/CLD/releases) if absent. IPD includes integration scripts, not CLD binaries, models or microphone settings. Set `cldPath` in `local/settings/ipd-settings.json` for a custom executable location. An external `pythonwPath` can be used to hide the CLD overlay.

## Updates

Open the original checkout in VS Code. In Plan mode, paste:

> Follow skills/ipd-update/SKILL.md. Check the trusted remote, local changes and skill links. Report any conflicts and propose a safe update or local repair. Do not change files yet.

Approve the source and review incoming changes before applying a fast-forward update in Act mode. Without a trusted remote, use local diagnosis or repair only. Recheck both Cline environments afterward.

## Safety and troubleshooting

- **Wrong document or no MCP connection:** Stop before editing. If no slots are available, run `MCPStart` in the intended Rhino. Verify the session, slot and document. The overlay lock does not restrict MCP access.
- **Second Rhino has no overlay:** The first Rhino to start Cline owns the overlay for that Windows session. After it exits, run `ClineStart` in the remaining Rhino.
- **Missing or outdated skill:** Check the [junctions and workspace overrides](docs/skill-links.md), then reload Cline. Do not create duplicate skill folders.
- **Backups:** Request a verified backup before edits. `00 BACKUPS/` is for Grasshopper backups only; save normal definitions elsewhere. `local/` holds settings, logs, configuration snapshots and the overlay profile. Git excludes both folders. Keep a separate offline backup.
- **Confidential projects:** Review what your model provider receives before sharing geometry or project data. Git exclusions do not control agent access.

See [validation and rollback](docs/validation.md) and the [changelog](CHANGELOG.md).

## Authors and collaboration

**Pascal Nikolas Berg** — Project lead, design methodology, workflow architecture and practical validation.

**Exekutor** — AI development partner and collaborator on backend implementation, automation, debugging, testing and documentation.

## License

IPD is available free of charge under the [MIT License](LICENSE). Repository access is by invitation; the license permits recipients to redistribute copies with the required notices. External applications and services have their own terms and may incur costs.
