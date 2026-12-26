![AI Builder Studio](./assets/ai-builder-studio-banner.png)

<div align="center">

[![GitHub](https://img.shields.io/badge/GitHub-ai--builder--studio-181717?logo=github)](https://github.com/TheMamunZx/ai-builder-studio)
[![CI](https://github.com/TheMamunZx/ai-builder-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/TheMamunZx/ai-builder-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-0969DA)](./CHANGELOG.md)
[![Master Skill](https://img.shields.io/badge/Master_Skill-1-2EA043)](./skill-manifest.json)
[![Specialist Modules](https://img.shields.io/badge/Specialist_Modules-15-8250DF)](./CONSOLIDATION_MAP.md)
[![Agent Skills Standard](https://img.shields.io/badge/Agent_Skills_Standard-Compatible-00A67E)](#compatible-ai-coding-agents)

**Production-grade AI application engineering framework for coding agents**

[Quick Start](#quick-start) • [Compatible Agents](#compatible-ai-coding-agents) • [Installation](#installation) • [Modules](#internal-specialist-modules) • [বাংলা গাইড](./README_BN.md)

</div>

---

## About AI Builder Studio

**AI Builder Studio** is a single discoverable master skill that coordinates production-grade AI application engineering across **8 major AI coding agents**. It loads only the internal specialist playbooks needed for each task—covering LLM integration, tool-calling/MCP agents, security guardrails, RAG and hybrid search, multimodal voice/image/video, inference optimization, evaluations, and human-centered AI UX.

### Key Features

- **Single Master Skill Architecture** — One discoverable entry point coordinates **15 internal specialist playbooks** via a Task-to-Module Routing Matrix.
- **Universal Multi-Agent Compatibility** — Mirrored identically across `.agents/skills/` (Agent Skills standard) and `.claude/skills/` (Claude Code), with one-command Unix and Windows global installers.
- **Agent & Security Ready** — Dedicated playbooks for tool schemas, MCP integration, bounded loops, HITL approvals, prompt-injection defense, SSRF/path-traversal guards, PII redaction, and multi-tenant ACL isolation.
- **Modern Retrieval & Optimization** — Hybrid search (BM25 + dense + RRF), pre-retrieval ACL filtering, citation verification, TTFT/TPOT budgets, and prompt/semantic caching.
- **Evaluation & Release Gates** — Starter golden/adversarial dataset (`eval-cases.jsonl`), deterministic checks, calibrated LLM-as-a-judge guidance, and provider matrix template.
- **Human-Centered AI UX** — Domain-fitted design tokens, streaming/citation/tool-call transparency, error/retry draft preservation, and WCAG 2.2 AA accessibility.
- **Stdlib-Only Tooling & CI** — Zero-dependency Python 3 validator, project scaffolder, `unittest` smoke tests, and cross-platform GitHub Actions CI.

---

## Project Overview

| Field | Value |
|---|---|
| **Repository** | `ai-builder-studio` |
| **Version** | `1.0.0` |
| **Master Skill** | `ai-builder-studio` |
| **Discoverable Skills** | `1` (identical mirror in `.agents/skills/` and `.claude/skills/`) |
| **Internal Specialist Modules** | `15` (+ `references/INDEX.md`) |
| **Starter Templates** | `5` (`project-brief.yaml`, `decision-log.md`, `delivery-report.md`, `eval-cases.jsonl`, `provider-matrix.md`) |
| **License** | [MIT](./LICENSE) |
| **Tooling Requirements** | Python 3 stdlib only (no third-party pip packages) |

---

## Compatible AI Coding Agents

AI Builder Studio follows the open **Agent Skills** convention (`.agents/skills/ai-builder-studio/SKILL.md`) plus Claude Code's `.claude/skills/ai-builder-studio/SKILL.md`. Both trees are kept 100% byte-identical and verified in CI.

| Agent | Repo-Local Path | Global Install Path | Installer Target |
|---|---|---|---|
| **Claude Code** | `.claude/skills/ai-builder-studio` | `~/.claude/skills/ai-builder-studio` | `claude` |
| **OpenAI Codex** | `.agents/skills/ai-builder-studio` | `~/.codex/skills/ai-builder-studio` *(or `~/.agents/skills/...`)* | `codex` / `agents` |
| **Google Antigravity** | `.agents/skills/ai-builder-studio` | `~/.gemini/antigravity/skills/ai-builder-studio` | `antigravity` |
| **Cursor** | `.agents/skills/ai-builder-studio` | `~/.cursor/skills/ai-builder-studio` *(or `~/.agents/skills/...`)* | `cursor` / `agents` |
| **VS Code (GitHub Copilot)** | `.agents/skills/ai-builder-studio` | `~/.copilot/skills/ai-builder-studio` *(or `~/.agents/skills/...`)* | `vscode` / `agents` |
| **OpenCode** | `.agents/skills/ai-builder-studio` | `~/.config/opencode/skills/ai-builder-studio` *(or `~/.agents/skills/...`)* | `opencode` / `agents` |
| **Gemini CLI** | `.agents/skills/ai-builder-studio` | `~/.agents/skills/ai-builder-studio` | `agents` |
| **Windsurf** | `.agents/skills/ai-builder-studio` | `~/.codeium/windsurf/skills/ai-builder-studio` | `windsurf` |

> The default installer target `agents` installs to the universal `~/.agents/skills/ai-builder-studio` path shared by Codex, Gemini CLI, OpenCode, Cursor, and VS Code Copilot. Use `--target all` / `-Target all` to populate every path above.

---

## Master Skill Architecture

```text
User invokes ai-builder-studio (one discoverable master skill)
        │
        ▼
SKILL.md (Task-to-Module Routing Matrix + Operating Protocol)
        │
        ├─ Loads only the 2-4 relevant internal playbooks
        ▼
references/ (15 specialist playbooks + INDEX.md)
```

### Task-to-Module Routing

| Task Type | Modules Loaded |
|---|---|
| Chatbot / AI Assistant | `ai-application-engineer`, `ai-model-integration`, `ai-security-guardrails`, `ai-evaluation-engineer` |
| RAG / Hybrid Search | `rag-engineer`, `ai-search-engineer`, `ai-security-guardrails`, `ai-evaluation-engineer` |
| Tool-Calling / MCP Agent | `ai-agent-architect`, `ai-model-integration`, `ai-security-guardrails`, `ai-evaluation-engineer` |
| Multimodal Voice / Image / Video | `multimodal-ai-engineer`, `ai-model-integration`, + matching modality playbook |
| Inference / Cost Optimization | `ai-inference-optimizer`, `ai-model-integration`, `ai-evaluation-engineer` |
| Eval & Release Gate | `ai-evaluation-engineer`, `ai-security-guardrails`, `ai-inference-optimizer` |
| UI / UX Polish | `human-centered-product-design`, `product-experience-engineer`, `design-quality-critic` |

---

## Internal Specialist Modules

All 15 modules live in `references/` as internal playbooks (not standalone discoverable skills):

| Module | Focus Area |
|---|---|
| **ai-application-engineer** | Conversation lifecycle, streaming transport, context budgets, file ingestion, quotas, observability |
| **ai-model-integration** | Vendor-agnostic provider adapters, structured outputs (JSON Schema/Zod/Pydantic), timeouts, retries, fallbacks |
| **ai-agent-architect** | Tool schemas, MCP integration, bounded loops, token/step budgets, idempotency, HITL approval gates, checkpoints |
| **ai-security-guardrails** | Direct/indirect prompt-injection defense, least-privilege tool sandboxing, PII redaction, SSRF/path-traversal guards, tenant ACLs, audit logs |
| **rag-engineer** | Structural parsing, chunking, pinned embeddings, pre-retrieval ACL filtering, reranking, citation verification |
| **ai-search-engineer** | Query understanding, BM25 + dense hybrid search with RRF, freshness decay, deduplication, grounded synthesis |
| **multimodal-ai-engineer** | Cross-modal routing, media preprocessing, payload/token budgets, temporal/spatial alignment, provenance |
| **ai-voice-engineer** | WebRTC/WebSocket realtime voice, STT/TTS pipelines, VAD, echo cancellation, barge-in, latency budgets |
| **ai-image-engineer** | Image generation/editing/analysis, mask & input validation, moderation, async jobs, asset provenance |
| **ai-video-engineer** | Video understanding/generation, durable async job state machines, webhooks/polling, clip assembly |
| **ai-inference-optimizer** | TTFT/TPOT profiling, prompt & tenant-safe semantic caching, model routing, batching, quantization trade-offs |
| **ai-evaluation-engineer** | Golden/adversarial datasets, deterministic checks, calibrated LLM-as-a-judge rubrics, regressions, release gates |
| **human-centered-product-design** | Domain-fitted visual direction, design tokens, WCAG 2.2 AA semantics, AI-native UI component specs |
| **design-quality-critic** | Evidence-based visual, responsive, WCAG, and AI-state defect audits (streaming, citations, tool calls, errors) |
| **product-experience-engineer** | End-to-end AI user journeys, draft preservation, non-hijacking streaming, HITL approvals, recovery UX |

---

## Quick Start

### Clone the Repository

```bash
git clone https://github.com/TheMamunZx/ai-builder-studio.git
cd ai-builder-studio
```

### Invoke in Your Coding Agent

- **Claude Code:** `/ai-builder-studio`
- **OpenCode:** `@ai-builder-studio`
- **Antigravity, Codex, Cursor, VS Code Copilot, Gemini CLI, Windsurf:** Reference `ai-builder-studio` in your prompt or rely on automatic skill discovery from `.agents/skills/` (or your agent's global skills folder).

### Example Prompts

```text
/ai-builder-studio Build a multi-tenant PDF Q&A assistant with hybrid search (BM25 + dense + RRF), inline citations, and evals.
```

```text
/ai-builder-studio Design a tool-calling MCP support agent with bounded loops, idempotent write tools, and HITL approval gates.
```

```text
/ai-builder-studio Audit my AI chat UI for streaming scroll behavior, citation drawer accessibility, and error/retry draft recovery.
```

---

## Installation

### Global Installation (Recommended)

**macOS / Linux (`install-global-unix.sh`):**

```bash
# Default: universal Agent Skills path (~/.agents/skills/ai-builder-studio)
./install-global-unix.sh

# Specific target: agents | claude | antigravity | codex | cursor | vscode | opencode | windsurf
./install-global-unix.sh --target claude
./install-global-unix.sh --target antigravity

# Install to every supported target path
./install-global-unix.sh --target all

# Preview actions without modifying files
./install-global-unix.sh --target all --dry-run
```

**Windows PowerShell (`install-global-windows.ps1`):**

```powershell
# Default: universal Agent Skills path (~/.agents/skills/ai-builder-studio)
.\install-global-windows.ps1

# Specific target: agents | claude | antigravity | codex | cursor | vscode | opencode | windsurf
.\install-global-windows.ps1 -Target claude
.\install-global-windows.ps1 -Target antigravity

# Install to every supported target path
.\install-global-windows.ps1 -Target all

# Preview actions without modifying files
.\install-global-windows.ps1 -Target all -DryRun
```

### Project-Local Installation

Copy the skill folder directly into your target project:

```bash
# Universal Agent Skills path (Antigravity, Codex, Cursor, VS Code Copilot, OpenCode, Gemini CLI, Windsurf)
mkdir -p .agents/skills
cp -r /path/to/ai-builder-studio/.agents/skills/ai-builder-studio ./.agents/skills/

# Claude Code
mkdir -p .claude/skills
cp -r /path/to/ai-builder-studio/.claude/skills/ai-builder-studio ./.claude/skills/
```

Verify the installed structure contains `SKILL.md`, `references/`, `templates/`, `scripts/`, and `assets/`.

---

## Project Scaffolding

Create a starter AI project workspace with pre-populated templates (`docs/project-brief.yaml`, `docs/provider-matrix.md`, `docs/decision-log.md`, `docs/delivery-report.md`, and `tests/eval-cases.jsonl`):

```bash
python scripts/new_project.py my-ai-app --output .
```

The scaffolder validates project names strictly for Windows and POSIX safety, rejects path traversal and reserved device names, and refuses to overwrite an existing directory.

---

## Provider SDKs & Configuration

**AI Builder Studio provides architecture, playbooks, and templates—not model access or API keys.** Verify current model IDs, capabilities, context windows, and pricing against each provider's live documentation and record them in `templates/provider-matrix.md`.

### Current Provider SDKs

**Anthropic:**
```bash
export ANTHROPIC_API_KEY=<your-anthropic-api-key>
npm install @anthropic-ai/sdk   # or: pip install anthropic
```

**OpenAI:**
```bash
export OPENAI_API_KEY=<your-openai-api-key>
npm install openai              # or: pip install openai
```

**Google Gemini:**
```bash
export GEMINI_API_KEY=<your-gemini-api-key>
npm install @google/genai       # or: pip install google-genai
```

### Model-Agnostic Environment Template

```bash
# Provider credentials (never commit real values)
ANTHROPIC_API_KEY=sk-ant-xxx
OPENAI_API_KEY=sk-xxx
GEMINI_API_KEY=your_gemini_key_here

# Model routing (set to current verified provider model IDs)
DEFAULT_MODEL=<provider-model-id>
FAST_MODEL=<fast-tier-model-id>
FALLBACK_MODEL=<fallback-model-id>
MAX_TOKENS=4096
REQUEST_TIMEOUT_MS=30000
MAX_REQUESTS_PER_MINUTE=60

# Optional: Vector store / retrieval
VECTOR_DB_URL=<vector-store-endpoint>
VECTOR_DB_API_KEY=<vector-store-api-key>
VECTOR_INDEX_NAME=knowledge-base
```

---

## Validation & Smoke Tests

Run the stdlib-only validator and smoke test suite (no third-party packages required):

```bash
python scripts/validate_pack.py
python -m unittest discover -s tests -v
```

`scripts/validate_pack.py` verifies:
- Strict CRLF-safe YAML frontmatter in `SKILL.md`
- Single discoverable skill in both `.claude/skills/` and `.agents/skills/`
- 100% normalized SHA-256 mirror parity between both trees
- `skill-manifest.json` consistency (`version`, `index_file`, `module_count`, `internal_modules`, `templates`, and valid JSONL in `eval-cases.jsonl`)
- Playbook hygiene (single `# ` H1, no copy-pasted `## Operating rules`, valid handoff references)
- Code-block-aware local Markdown links across the repository
- Baseline credential/secret regex scan (ignoring placeholders)

GitHub Actions CI (`.github/workflows/ci.yml`) runs these checks on both `ubuntu-latest` and `windows-latest`, plus `bash -n install-global-unix.sh && ./install-global-unix.sh --target all --dry-run` on Linux.

---

## Development Workflow

```mermaid
flowchart TD
    A[User Request] --> B[Inspect Repo & Brief]
    B --> C[Load 2-4 Relevant Playbooks]
    C --> D[Verify Providers & Matrix]
    D --> E[Design Adapters, Guardrails & UX]
    E --> F[Implement Vertical Slice]
    F --> G[Run Evals, Security & Failure Tests]
    G --> H[Report Results & Limitations]
```

---

## Documentation and Resources

- [SKILL.md](./.claude/skills/ai-builder-studio/SKILL.md) — Master skill definition and routing matrix
- [references/INDEX.md](./.claude/skills/ai-builder-studio/references/INDEX.md) — Index of all 15 specialist playbooks
- [CONSOLIDATION_MAP.md](./CONSOLIDATION_MAP.md) — Full module and template map
- [AGENTS.md](./AGENTS.md) — Agent operating guide
- [CHANGELOG.md](./CHANGELOG.md) — Version history
- [CONTRIBUTING.md](./CONTRIBUTING.md) — Contribution guidelines
- [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) — Community standards
- [SECURITY.md](./SECURITY.md) — Security policy and reporting
- [README_BN.md](./README_BN.md) — Bangla guide (বাংলা গাইড)

---

## License

Released under the [MIT License](./LICENSE) © 2026 TheMamunZx.

This repository contains agent instructions, internal reference playbooks, templates, installer scripts, and helper utilities only. It is **not** a model, API subscription, cloud runtime, media generation engine, or deployment service. Actual capabilities depend on the tools, credentials, permissions, provider terms, quotas, dependencies, and hardware configured in your environment.

---

<div align="center">

**AI Builder Studio** — Production-grade AI application engineering for coding agents

Built by [TheMamunZx](https://github.com/TheMamunZx) • [Issues](https://github.com/TheMamunZx/ai-builder-studio/issues)

</div>
