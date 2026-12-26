# Contributing to AI Builder Studio

Thank you for contributing to `ai-builder-studio`. Please follow these rules to keep the package clean, consistent, and compatible across AI coding agents.

## Core Principles

1. **Single master skill architecture:** Keep `ai-builder-studio` as the only discoverable skill in both `.claude/skills/` and `.agents/skills/`. Do **not** add separate top-level skill directories.
2. **Internal specialist playbooks:** Add or update domain guidance under `references/` as internal playbooks (single `# ` H1 heading, `## Load when`, no copy-pasted `## Operating rules`, and valid `## Handoffs and collaboration` references only).
3. **Mirror parity rule:** `.claude/skills/ai-builder-studio/` and `.agents/skills/ai-builder-studio/` must stay 100% identical (UTF-8, LF line endings). Whenever you edit one tree, sync the exact change to the other.
4. **Manifest consistency:** If you add, rename, or remove any specialist playbook or template, update `skill-manifest.json`, `references/INDEX.md`, `SKILL.md`, and `CONSOLIDATION_MAP.md`.
5. **No secrets or unverified claims:** Never commit API keys, tokens, credentials, or unverified model/provider claims.

## Local Workflow

1. Create a feature branch from `main`.
2. Make minimal, focused edits preserving existing conventions and LF line endings.
3. Run the validator and smoke tests before opening a pull request:
   ```bash
   python scripts/validate_pack.py
   python -m unittest discover -s tests -v
   ```
4. If you changed `install-global-unix.sh`, also run:
   ```bash
   bash -n install-global-unix.sh && ./install-global-unix.sh --target all --dry-run
   ```
5. Update `CHANGELOG.md` and documentation (`README.md` / `README_BN.md`) when behavior, modules, or install targets change.

## Pull Request Checklist

- Single discoverable master skill preserved in both `.claude/skills/` and `.agents/skills/`.
- Mirror trees pass normalized SHA-256 parity.
- `python scripts/validate_pack.py` exits `0`.
- `python -m unittest discover -s tests -v` passes.
