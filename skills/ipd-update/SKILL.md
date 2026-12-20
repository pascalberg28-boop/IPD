---
name: ipd-update
description: Inspect, update or repair a local IPD checkout on explicit request. Preserve user changes and private data.
---
Read the checkout README.md, manifest.json and local/settings/ipd-state.json. In Plan mode inspect only. Inspect root, branch, status, ignored paths, remote and current commit. Without a trusted configured remote, only diagnose or repair locally. Never guess a remote. Stop on dirty tracked files, conflicting untracked files or diverging branches. Fetch only an approved source, inspect changes including scripts and skill instructions, and reject any version tracking local/ or 00 BACKUPS/.

Check all three globalSkillLinks via core/skill-links.ps1 before and after updates, including repair-only runs without a remote. Follow docs/skill-links.md to repair missing or stale links, archive old workspace copies and verify all three in Cline. Preserve unrelated skills. Edit GH skill sources only in the checkout.

Update the bundled CLD scripts and Cline Commands toolbar independently of CLD itself. Verify ClineStart and CLDStart alias targets and icons after updates. Preserve local toolbar customizations and cldPath. Do not install, upgrade or toggle CLD without explicit approval.

Close the affected applications with user consent. Record previous commit and back up changed settings under local/system-backups. Use fast-forward only to the reviewed commit. Never reset hard, clean, force push or replace personal configuration. Compare defaults and preserve user overrides. Check router, toolbar and startup references using ipd-install, never duplicate them. Follow docs/validation.md. On failure stop, report changed files and restore only owned settings still matching the applied values. Return to the recorded version only with user approval and a clean tree. Write verified results to local/settings/ipd-state.json only after checking. Keep backups.
