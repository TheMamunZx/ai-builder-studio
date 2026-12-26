# AI Builder Studio — বাংলা গাইড

প্রোডাকশন-মানের AI অ্যাপ্লিকেশন তৈরির জন্য একটি মাত্র সমন্বিত Master Skill (`ai-builder-studio`)। এটি Provider-aware আর্কিটেকচার, RAG ও Hybrid Search, Tool-calling/MCP Agent, Multimodal (Voice/Image/Video), Security Guardrails, Evaluation এবং Human-Centered UX একসাথে পরিচালনা করে।

## মূল নিয়ম

এই Repository-তে একটি মাত্র Discoverable Master Skill আছে: `ai-builder-studio`। এটি দুটি Canonical Path-এ হুবহু একইভাবে (Mirrored) রাখা আছে:

- `.agents/skills/ai-builder-studio/SKILL.md` — Universal Agent Skills Standard (Antigravity, Codex, Cursor, VS Code Copilot, OpenCode, Gemini CLI, Windsurf)
- `.claude/skills/ai-builder-studio/SKILL.md` — Claude Code

বাকি **15টি Specialist Module** `references/` ফোল্ডারে Internal Playbook হিসেবে থাকে (আলাদা Skill হিসেবে Invoke করতে হয় না)।

## সমর্থিত AI Coding Agent সমূহ

| Agent | Project Path | Global Path | Installer Target |
|---|---|---|---|
| **Google Antigravity** | `.agents/skills/ai-builder-studio` | `~/.gemini/antigravity/skills/ai-builder-studio` | `antigravity` |
| **OpenAI Codex** | `.agents/skills/ai-builder-studio` | `~/.codex/skills/ai-builder-studio` (বা `~/.agents/skills/...`) | `codex` / `agents` |
| **Cursor** | `.agents/skills/ai-builder-studio` | `~/.cursor/skills/ai-builder-studio` (বা `~/.agents/skills/...`) | `cursor` / `agents` |
| **VS Code (GitHub Copilot)** | `.agents/skills/ai-builder-studio` | `~/.copilot/skills/ai-builder-studio` (বা `~/.agents/skills/...`) | `vscode` / `agents` |
| **Claude Code** | `.claude/skills/ai-builder-studio` | `~/.claude/skills/ai-builder-studio` | `claude` |
| **OpenCode** | `.agents/skills/ai-builder-studio` | `~/.config/opencode/skills/ai-builder-studio` | `opencode` / `agents` |
| **Gemini CLI** | `.agents/skills/ai-builder-studio` | `~/.agents/skills/ai-builder-studio` | `agents` |
| **Windsurf** | `.agents/skills/ai-builder-studio` | `~/.codeium/windsurf/skills/ai-builder-studio` | `windsurf` |

## 15টি Internal Specialist Module

1. `ai-application-engineer` — Conversation lifecycle, streaming, context budget, quotas, observability
2. `ai-model-integration` — Vendor-agnostic adapters, structured outputs, timeouts, retries, fallbacks
3. `ai-agent-architect` — Tool schemas, MCP integration, bounded loops, idempotency, HITL approval, checkpoints
4. `ai-security-guardrails` — Prompt injection defense, tool sandboxing, PII redaction, SSRF/path traversal, tenant ACL
5. `rag-engineer` — Parsing, chunking, embeddings, pre-retrieval ACL filtering, reranking, citations
6. `ai-search-engineer` — Query understanding, BM25 + dense hybrid search (RRF), freshness, deduplication
7. `multimodal-ai-engineer` — Cross-modal routing, preprocessing, payload budgets, provenance
8. `ai-voice-engineer` — WebRTC/WebSocket realtime voice, STT/TTS, VAD, barge-in
9. `ai-image-engineer` — Image generation/editing/analysis, validation, moderation, async jobs
10. `ai-video-engineer` — Video understanding/generation, async job state machines, clip assembly
11. `ai-inference-optimizer` — TTFT/TPOT budgets, prompt/semantic caching, routing, batching, quantization
12. `ai-evaluation-engineer` — Golden eval sets, deterministic checks, calibrated LLM-as-a-judge, release gates
13. `human-centered-product-design` — Domain-fitted visual direction, design tokens, AI-native components
14. `design-quality-critic` — Visual, responsive, WCAG 2.2 AA, এবং AI-state defect audit
15. `product-experience-engineer` — Streaming, citations, tool transparency, error/retry ও draft recovery UX

## দ্রুত ইনস্টলেশন (Quick Install)

**Repository Clone করুন:**
```bash
git clone https://github.com/TheMamunZx/ai-builder-studio.git
cd ai-builder-studio
```

**Global Install — macOS / Linux:**
```bash
# Universal Agent Skills path (~/.agents/skills/ai-builder-studio)
./install-global-unix.sh --target agents

# নির্দিষ্ট এজেন্ট (যেমন claude, antigravity, codex, cursor, vscode, opencode, windsurf) বা সবগুলোতে:
./install-global-unix.sh --target all
```

**Global Install — Windows (PowerShell):**
```powershell
# Universal Agent Skills path
.\install-global-windows.ps1 -Target agents

# সব সমর্থিত এজেন্টে ইনস্টল করতে:
.\install-global-windows.ps1 -Target all
```

**Dry-run করে আগে যাচাই করতে:**
```bash
./install-global-unix.sh --target all --dry-run
```
```powershell
.\install-global-windows.ps1 -Target all -DryRun
```

**Project-Local Install:**
```bash
# Universal Agent Skills compatible agents
mkdir -p .agents/skills
cp -r /path/to/ai-builder-studio/.agents/skills/ai-builder-studio ./.agents/skills/

# Claude Code
mkdir -p .claude/skills
cp -r /path/to/ai-builder-studio/.claude/skills/ai-builder-studio ./.claude/skills/
```

## ব্যবহার

- Claude Code: `/ai-builder-studio`
- OpenCode: `@ai-builder-studio`
- অন্যান্য এজেন্ট (Antigravity, Codex, Cursor, VS Code Copilot, Gemini CLI, Windsurf): আপনার AI অ্যাপ্লিকেশন প্রম্পটে `ai-builder-studio` উল্লেখ করুন বা Skill Auto-Discovery ব্যবহার করুন।

## Validation ও Test

প্যাকেজ স্ট্রাকচার, `.claude`/`.agents` mirror parity, manifest, Markdown link ও secret scan যাচাই করতে:

```bash
python scripts/validate_pack.py
python -m unittest discover -s tests -v
```

নতুন প্রোজেক্ট Scaffold তৈরি করতে (Templates সহ):

```bash
python scripts/new_project.py my-ai-app --output .
```

## গুরুত্বপূর্ণ নোট

এই Repository কোনো AI Model, API Key বা Cloud Subscription প্রদান করে না। বাইরের Provider, API Key, Tool, Permission, Dependency ও Hardware প্রয়োজন হলে সেগুলো আলাদাভাবে Configure করতে হবে। কাজ সত্যিই Build/Test/Generate না হলে Agent সেটি সম্পন্ন হয়েছে বলে দাবি করতে পারবে না।

License: [MIT](./LICENSE) | বিস্তারিত ইংরেজি নির্দেশনা: [README.md](./README.md)
