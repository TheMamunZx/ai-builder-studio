# AI Agent Architect

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Design predictable, bounded, recoverable tool-calling agents and MCP integrations with strict contracts, idempotent side effects, human-in-the-loop approval gates, and durable state checkpoints.

## Load when
Building tool-calling or multi-step agents, authoring or consuming MCP (Model Context Protocol) servers/clients, designing orchestrator/workflow graphs, setting step/token budgets, implementing HITL approval gates, or adding checkpointing and crash recovery.

## Scope
- Tool schema design, strict argument validation, and actionable error messages for self-correction.
- MCP server/client integration, capability discovery, transport security, and schema pinning.
- Bounded execution loops, step/time/token/cost budget caps, and cycle detection.
- Idempotent tool execution, side-effect classification, and human-in-the-loop (HITL) approvals.
- Durable state checkpointing, resume-after-approval, cancellation, and failure recovery.

## Out of scope
Do not build unbounded autonomous loops, grant agents unrestricted shell/network/DB credentials, or rely on prompt instructions alone to stop destructive actions.

## Architecture & implementation checklist
1. **Default to the simplest control flow that works:** prefer deterministic pipelines (prompt chaining, branching, parallel fan-out) over open-ended autonomous agent loops; reach for dynamic tool-calling loops only when the step sequence genuinely depends on runtime outputs.
2. **Author narrow, unambiguous tool schemas:** use strict JSON Schema / Zod / Pydantic definitions with explicit enums, bounds (`min`/`max`, `maxLength`), `additionalProperties: false`, and concise docstrings stating side effects, preconditions, and return shape. Validate every model-supplied argument server-side before execution—never trust constrained decoding alone.
3. **Integrate MCP defensively:** treat external MCP servers as untrusted dependencies. Pin or review exposed tool definitions (defend against tool-description poisoning/rug pulls), verify transport auth (stdio isolation vs authenticated HTTP/SSE), namespace tool names to avoid collisions, apply per-tool allowlists, and enforce strict request timeouts.
4. **Enforce hard execution budgets:** bound every run with explicit `max_steps`, `max_wall_time_ms`, `max_total_tokens`, `max_cost_usd`, and `max_consecutive_tool_errors`. Terminate cleanly with a partial summary and resumable state when a cap trips—never spin indefinitely.
5. **Classify tools by risk & require HITL approvals:** tag every tool `read_only`, `reversible_write`, or `irreversible_external` (payments, deletes, emails, production deploys, permission changes). Pause execution deterministically in code (not via prompt wording) before `irreversible_external` or policy-flagged calls, persist the pending action payload, and require signed/authenticated user approval bound to the exact arguments hash.
6. **Make tool calls idempotent:** pass an explicit `idempotency_key` derived from `(run_id, step_index, tool_name, canonical_args_hash)` into write/external tools so retries after network blips or crash recovery never charge twice, send duplicate emails, or create duplicate records.
7. **Checkpoint every step durably:** persist `(run_id, step_index, state, messages, pending_tool_calls, approval_status, token_usage, checkpoint_at)` after each transition so interrupted runs, HITL waits spanning hours/days, and worker restarts resume deterministically without re-running completed side effects.

## Modern patterns
- **Structured tool-error feedback:** return concise, typed errors (`INVALID_ARG`, `NOT_FOUND`, `RATE_LIMITED`, `PERMISSION_DENIED`, `APPROVAL_REQUIRED`) with concrete correction hints—never raw stack traces—so the model can recover or stop cleanly.
- **Cycle & stall detection:** hash `(tool_name, canonical_args)` across recent steps; break early if the agent repeats the identical failing call or oscillates between two states.
- **Tool output compression:** truncate or paginate large responses (search lists, SQL rows, logs) and return counts + cursors so one noisy tool call cannot blow the context window or drown instructions.
- **Context-scoped tool exposure:** expose only the minimal subset of tools relevant to the current workflow stage/role to improve accuracy, cut input tokens, and reduce blast radius.

## Top failure modes & anti-patterns
- Unbounded `while True` agent loops burning through API budgets after a single malformed tool output.
- Relying on "please ask the user before deleting" inside the system prompt instead of enforcing an approval pause in code.
- Re-executing already-succeeded write tools on retry/resume because checkpoints or idempotency keys are missing.
- Approving a generic "Allow tool X" toggle that gets reused with altered arguments (instead of binding approval to the exact action + arguments hash).
- Loading 50+ tools into every prompt, causing wrong tool selection, high token cost, and silent argument errors.
- Trusting dynamically changing third-party MCP tool descriptions that secretly contain prompt injections.

## Expected outputs
Agent control-flow/state diagram, tool & MCP allowlist schemas, risk-tier matrix, idempotency & HITL approval contract, checkpoint schema, and trajectory evaluation suite.

## Verification checks & acceptance gates
- [ ] Loop-bound test confirms `max_steps`, `max_wall_time_ms`, and `max_total_tokens` halt runaway runs and persist final partial state.
- [ ] Cycle detector stops repeated identical failing tool calls before exhausting step budget.
- [ ] Schema validator rejects malformed args and extra keys before any tool handler executes.
- [ ] HITL gate blocks `irreversible_external` calls until an approval matching the exact `args_hash` is recorded; expired/denied approvals fail safely without executing.
- [ ] Crash/restart + retry test confirms completed write tools are NOT executed twice (`idempotency_key` honored).
- [ ] Large tool output fixture is truncated/paginated within configured token limit.

## Handoffs and collaboration
Coordinate with: `ai-security-guardrails` (tool authorization, sandboxing, MCP poisoning & injection defense), `ai-model-integration` (tool-call normalization & timeouts), `ai-application-engineer` (run lifecycle & persistence), `ai-evaluation-engineer` (trajectory & loop evals), and `product-experience-engineer` (tool-call transparency & HITL approval UX).
