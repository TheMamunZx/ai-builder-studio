# Changelog

## 1.0.0 - 2026-12-26
- **Expanded to 15 specialist playbooks:** added `ai-agent-architect.md` (tool schemas, MCP, bounded loops, idempotency, HITL approvals, checkpointing) and `ai-security-guardrails.md` (prompt-injection defense, tool sandboxing, PII redaction, SSRF/path-traversal guards, multi-tenant ACL isolation, audit logging).
- **Cleaned and deepened all 13 existing playbooks:** removed duplicate H1s, copy-pasted `## Operating rules` blocks, and phantom module references; added concrete architecture checklists, modern patterns, failure modes, acceptance gates, and AI-native UX/WCAG guidance.
- **Upgraded `SKILL.md` and `references/INDEX.md`:** added concrete activation/negative triggers, a Task-to-Module Routing Matrix, and fixed typos.
- **Upgraded templates (5 total):** enriched `project-brief.yaml` with AI-specific fields and added `eval-cases.jsonl` and `provider-matrix.md`.
- **Mirror parity:** synced `.claude/skills/ai-builder-studio/` and `.agents/skills/ai-builder-studio/` with UTF-8 LF line endings.
- **Updated `skill-manifest.json`:** added `version: "1.0.0"`, `index_file`, `module_count: 15`, and `templates` (removed `INDEX.md` from `internal_modules`).
- **Hardened `scripts/validate_pack.py`:** stdlib-only checks for strict CRLF-safe YAML frontmatter, single discoverable skill in both trees, normalized SHA-256 mirror parity, manifest/JSONL consistency, playbook hygiene, code-block-aware Markdown links, and secret scanning.
- **Upgraded `scripts/new_project.py`:** strict cross-platform project-name validation and automatic starter template copying into `docs/` and `tests/`.
- **Added `tests/test_smoke.py`:** stdlib `unittest` suite covering validator, manifest, scaffold output, duplicate rejection, and path-traversal guards.
- **Added multi-agent global installers:** `install-global-unix.sh` and `install-global-windows.ps1` supporting 8 agents (`agents`, `claude`, `antigravity`, `codex`, `cursor`, `vscode`, `opencode`, `windsurf`, `all`) with `--dry-run` / `-DryRun`.
- **Added CI & 100% community health files:** `.github/workflows/ci.yml`, MIT `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, issue templates, and PR template.
- **Updated documentation:** refreshed `AGENTS.md`, `CONSOLIDATION_MAP.md`, `README.md`, and `README_BN.md` with multi-agent compatibility, current provider SDKs, and accurate 15-module tables.

## 0.1.0
- Initial single-master-skill package.
- Added internal specialist reference playbooks.
- Added project brief, delivery report, decision log, and validator.
