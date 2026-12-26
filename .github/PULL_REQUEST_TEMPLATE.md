## Summary
Briefly explain what changed and why.

## Type of Change
- [ ] Bug fix
- [ ] Playbook / template enhancement
- [ ] Script / installer / CI change
- [ ] Documentation update

## Checklist
- [ ] Single discoverable master skill preserved in both `.claude/skills/` and `.agents/skills/`.
- [ ] `.claude/skills/ai-builder-studio/` and `.agents/skills/ai-builder-studio/` are mirrored identically (UTF-8, LF).
- [ ] `skill-manifest.json`, `references/INDEX.md`, `SKILL.md`, and `CONSOLIDATION_MAP.md` updated if modules/templates changed.
- [ ] `python scripts/validate_pack.py` passes with exit code `0`.
- [ ] `python -m unittest discover -s tests -v` passes.
- [ ] No secrets, tokens, or unverified provider/model claims added.
