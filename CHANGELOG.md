# Changelog

## v0.3.0 — 2026-12-18

- **Rename:** the skill id is now `deepseek-harness-efficiency` (was `gaoxiao`); the GitHub repository is now `fishlv007-crypto/deepseek-harness-efficiency` (old links redirect).
- **New public name:** DeepSeek Harness 高效交付 Skill — “少一点雷霆大思考，多一点有效交付”。The old names "高效 Skill / 效率 Skill / gaoxiao" remain valid trigger aliases in natural language.
- Added a non-official community disclaimer; this project is not affiliated with or endorsed by DeepSeek.
- `install.ps1` now installs to `.dsh\skills\deepseek-harness-efficiency`, automatically moves a legacy `.dsh\skills\gaoxiao` install aside, and stores backups under `.dsh\skill-backups\` (outside the scanned skills root).
- HTTP(S) links and shell paths in README/SKILL.md were updated to the new repository, skill id and install directory.
- Repositioned the README around the main promise: several-fold efficiency gains, faster delivery, quality not reduced.
- Moved the two 3D demo cases lower as delivery examples rather than the headline feature.
- Added a measured-results section led by the 2D animation MV before/after case: 51 minutes for the first run, then 8m34s–9m43s for three comparable 1080p30 MVs (and 4m28s for a 15s short), with the waste removed and the quality gates kept intact.

## v0.2.1 — 2026-12-18

First public release.

- Added the MIT `LICENSE`, open-source `README.md`, `.gitignore`, `CHANGELOG.md` and one-command Windows installer.
- Synced `references/lessons.md` with the live skill, including the 3D web-animation delivery lessons.
- Replaced machine-specific example paths in the docs with portable examples.
- Added two showcase images under `assets/`.
- No breaking change to the Skill workflow or scripts.

## v0.2.0 — 2026-12-18

- Merged the earlier Fast Deliver and Anim Eval ideas into one `gaoxiao` skill.
- Workflows: task brief, hard quality gates, reuse first, minimal closed loop, one-pass acceptance, retrospective.
- Model-evaluation helpers: three fixed golden tests, scoring guide, eval project generator, contact sheet and video technical audit.
- Bundled `check_deliverable.py` for lightweight delivery checks.

## v0.1.0 — 2026-12-18

- Early internal versions of the delivery workflow and animation evaluation workflow.
