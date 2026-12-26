# Agent Operating Guide

- This repository uses a **single discoverable master skill** (`ai-builder-studio`) mirrored across two canonical entry points:
  - `.agents/skills/ai-builder-studio/SKILL.md` — universal Agent Skills standard path (Google Antigravity, OpenAI Codex, Cursor, VS Code GitHub Copilot, OpenCode, Gemini CLI, Windsurf).
  - `.claude/skills/ai-builder-studio/SKILL.md` — Claude Code path.
- Keep both trees **100% identical** (UTF-8, LF line endings) whenever editing the master skill, playbooks, or templates.
- Specialist modules are internal reference playbooks under `references/` (15 modules + `INDEX.md`), not standalone discoverable skills.
- Inspect the target project before editing. Preserve its conventions and working behavior.
- Never invent tool, API, provider, model ID, or test capabilities. Verify them in the current environment.
- Ask before paid usage, destructive operations, production deployment, or external publication.
- Never commit secrets or private credentials.
- Run `python scripts/validate_pack.py` and `python -m unittest discover -s tests -v` before finishing changes, and report actual results and unresolved limitations honestly.
