# AI Application Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Build reliable, user-facing AI application backends and workflows around conversations, streaming responses, context budgets, file ingestion, user controls, quotas, and observability.

## Load when
Designing or implementing conversation lifecycles, streaming transport, context-window management, session/memory persistence, file upload pipelines, usage quotas, or AI application telemetry.

## Scope
- Conversation state machines, message persistence, branching/regeneration, and cancellation.
- Token-budgeted context assembly (system prompt, pinned facts, rolling summary, recent turns, retrieved context).
- Streaming transport (SSE / WebSocket / fetch ReadableStream) with abort propagation.
- File and attachment ingestion with MIME/size validation, async parsing, and retention controls.
- Per-user/per-tenant rate limits, spend caps, structured logging, and OpenTelemetry-style traces.

## Out of scope
Do not conflate application features (UI buttons, history, uploads) with model capabilities, or promise parity with commercial assistants without verified runtime evidence.

## Architecture & implementation checklist
1. **Separate product contract from provider contract:** keep domain models (`Conversation`, `Message`, `Attachment`, `Run`) independent of vendor SDK shapes so providers can be swapped without migrations.
2. **Design explicit run lifecycle states:** `queued -> streaming -> awaiting_tool | awaiting_approval -> completed | cancelled | failed` with persisted run IDs and timestamps.
3. **Budget the context window deterministically:** allocate fixed token envelopes (system instructions, tool schemas, retrieved evidence, conversation history, output reserve). Truncate oldest turns or roll up verified summaries before hitting hard context limits; never silently drop the system prompt or user's latest turn.
4. **Propagate cancellation end-to-end:** wire client `AbortController` to server request signals and upstream provider streams so stopped runs release concurrency slots and stop billing tokens where supported.
5. **Validate and isolate uploads:** inspect magic bytes (not just file extensions), enforce size/page/duration limits, strip dangerous active content, store behind tenant-scoped keys, and parse asynchronously off the request thread.
6. **Enforce quotas and backpressure:** apply per-user and per-tenant concurrency limits, RPM/TPM caps, and monthly spend ceilings before invoking upstream providers; return explicit `429`/retry-after signals.
7. **Instrument every run:** emit structured traces capturing `run_id`, `tenant_id` (hashed/opaque), `provider`, `model`, `prompt_version`, `ttft_ms`, `total_ms`, `input_tokens`, `output_tokens`, `cached_tokens`, `finish_reason`, and error class—without logging raw secrets or unredacted PII.

## Modern patterns
- **Event-typed streaming protocol:** stream typed NDJSON/SSE frames (`delta`, `citation`, `tool_call`, `tool_result`, `usage`, `error`, `done`) with monotonic sequence IDs so UI state stays deterministic and resumable.
- **Explicit memory tiers:** separate ephemeral turn buffer, structured user-editable memory items (with delete/export controls), and external RAG knowledge instead of dumping unbounded history into prompts.
- **Idempotent submission:** require a client-generated `idempotency_key` on message creation so retries after flaky networks do not duplicate assistant runs or double-bill tokens.
- **Graceful partial persistence:** save completed prefix text and `finish_reason: "cancelled" | "length" | "error"` so users do not lose work on interrupted streams.

## Top failure modes & anti-patterns
- Unbounded conversation history causing sudden context-overflow failures or exploding token costs.
- Buffering entire model responses server-side before responding, blowing TTFT budgets.
- Treating client abort as UI-only while the backend continues streaming and billing tokens.
- Persisting raw base64 attachments inside message JSON blobs, degrading database performance.
- Swallowing provider `finish_reason: "length"` or content-filter blocks and rendering truncated text as complete.
- Silently swapping to a weaker fallback model without recording or surfacing the degradation.

## Expected outputs
Application architecture diagram/spec, conversation and run state schema, streaming event contract, context-budget policy, quota/telemetry hooks, and integration tests.

## Verification checks & acceptance gates
- [ ] Streaming emits incremental tokens and respects client abort within one read cycle (upstream stream closed).
- [ ] Context overflow test confirms truncation/summarization preserves system prompt, latest user turn, and reserved output tokens.
- [ ] Duplicate `idempotency_key` requests return the existing run without firing a second provider call.
- [ ] Invalid file MIME/oversized upload is rejected before parsing or model invocation.
- [ ] Quota exhaustion and simulated provider outage produce typed errors and recoverable UI states—never silent hangs or stack traces.
- [ ] Trace logs contain latency/token metrics and zero raw API keys or unredacted PII.

## Handoffs and collaboration
Coordinate with: `ai-model-integration` (provider adapters), `ai-agent-architect` (tool loops & HITL state), `rag-engineer` (document ingestion & grounding), `ai-security-guardrails` (tenant isolation, PII & rate-limit abuse controls), `product-experience-engineer` (streaming/error UX), and `ai-evaluation-engineer` (end-to-end evals).
