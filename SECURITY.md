# Security Policy

## Scope

This repository ships **agent instructions, internal reference playbooks, project templates, installer scripts, and stdlib Python validation/scaffolding utilities only**. It does **not** bundle AI models, API keys, cloud runtimes, or third-party credentials.

## Reporting a Vulnerability

If you discover a security issue in this repository (for example, path traversal or injection in `scripts/new_project.py` or the installer scripts, unsafe instructions in a playbook, or an accidentally committed credential):

1. **Do not** open a public issue containing exploit details or live secrets.
2. Use GitHub's private vulnerability reporting on the repository's **Security** tab (`https://github.com/TheMamunZx/ai-builder-studio/security/advisories/new`) if enabled, or contact the maintainer (`@TheMamunZx`) directly via GitHub.
3. Include:
   - Affected file(s) and commit/version (`1.0.0`, etc.).
   - Clear reproduction steps or proof of concept.
   - Expected impact and suggested fix, if any.

## Response Targets

- Initial acknowledgment: within 7 days.
- Triage and remediation plan for confirmed issues: as quickly as practical, with a follow-up patch and changelog note.

## Hygiene Expectations

- Never commit secrets, tokens, or real user data to issues, PRs, or eval fixtures.
- `scripts/validate_pack.py` includes a baseline credential regex scan, which does not replace dedicated secret-scanning tools in downstream projects.
