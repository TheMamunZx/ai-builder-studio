# AI Model Integration

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Connect verified, configured model providers to application logic through a thin, vendor-agnostic adapter layer with typed contracts, structured outputs, resilience, and transparent error handling.

## Load when
Adding or refactoring provider SDK clients, model capability registries, structured output parsing, streaming normalization, timeout/retry/circuit-breaker logic, or multi-provider fallback routing.

## Scope
- Normalized request/response/stream adapter interfaces with explicit provider-specific escape hatches.
- Verified capability registry (context window, modalities, streaming, structured output, tool calling, prompt caching, rate limits).
- Structured output validation (JSON Schema / Zod / Pydantic) with bounded repair.
- Secret loading, timeouts, exponential backoff with jitter, circuit breaking, and normalized errors.
- Usage, cost, and provider metadata normalization (`prompt_tokens`, `completion_tokens`, `cached_tokens`, `request_id`).

## Out of scope
Do not invent model IDs, endpoints, or features from provider names alone; do not hard-code API keys; do not hide vendor capability differences that affect correctness.

## Architecture & implementation checklist
1. **Verify live docs and local config first:** record only verified model IDs, context limits, parameter names, and deprecation dates in `templates/provider-matrix.md`.
2. **Define a narrow internal interface:** support `generate`, `stream`, and `embed` (where needed) using canonical message/part types (`text`, `image`, `audio`, `tool_call`, `tool_result`). Preserve an optional typed `providerOptions` bag for verified vendor extensions (e.g., reasoning effort, cache markers).
3. **Load secrets safely:** read API keys from environment variables or a secret manager; fail fast at startup if required keys are missing (unless running explicit mock/offline tests). Redact `Authorization` headers and keys from logs and error objects.
4. **Enforce strict timeouts at two levels:** set both `connect/first-token` timeout (e.g., TTFT guard) and `overall request` timeout so stalled streams cannot pin workers indefinitely.
5. **Retry selectively with jitter:** retry only transient errors (`429`, `502`, `503`, `504`, network resets), honor `Retry-After`, cap total retry elapsed time, and never retry `400`, `401`, `403`, or deterministic schema errors blindly.
6. **Normalize errors into actionable categories:** map vendor exceptions to typed codes (`RATE_LIMITED`, `TIMEOUT`, `CONTEXT_LENGTH_EXCEEDED`, `CONTENT_FILTERED`, `INVALID_REQUEST`, `SCHEMA_MISMATCH`, `PROVIDER_UNAVAILABLE`, `AUTH_FAILED`) retaining upstream `request_id` for support.
7. **Pin fallback rules explicitly:** only fall back to models verified to satisfy the call's required capabilities (e.g., never silently fall back from a tool-calling/JSON-Schema model to one that lacks them).

## Modern patterns
- **Schema-constrained structured outputs:** prefer native provider JSON Schema / constrained decoding paired with runtime validation (`Zod` in TypeScript, `Pydantic` in Python). Treat parse failures as `SCHEMA_MISMATCH`; allow at most one bounded repair attempt with exact validation error feedback before failing cleanly.
- **Model routing by capability tier:** map abstract task tiers (`fast`, `balanced`, `reasoning`, `vision`, `embed`) to concrete model IDs in config so upgrading or deprecating a model is a single configuration change + eval run.
- **Capability gating at call time:** assert `model.supports.tools`, `model.supports.structuredOutput`, and `estimatedInputTokens + maxOutputTokens <= model.contextWindow` before making the HTTP call.
- **Deterministic test double:** ship an in-memory fake adapter adhering to the exact interface to test streaming, tool calls, `429` backoff, malformed JSON, and timeouts offline without burning paid tokens.

## Top failure modes & anti-patterns
- Leaking vendor SDK objects throughout business logic, making provider swaps or unit tests painful.
- Catching all exceptions and returning an empty string or generic `"Something went wrong"`, hiding `429` or `CONTENT_FILTERED` causes.
- Retrying non-idempotent or already-partially-streamed requests without deduplication.
- Parsing structured JSON with fragile regexes instead of native schema mode + runtime validation.
- Omitting `max_tokens` / output caps, allowing runaway generation cost and latency.
- Using deprecated or unverified model IDs copied from memory or outdated blog posts.

## Expected outputs
Verified `templates/provider-matrix.md`, canonical adapter interface and provider implementations, error/retry policy, config schema, and offline contract tests.

## Verification checks & acceptance gates
- [ ] Startup config validation catches missing env vars without printing secret values.
- [ ] Unit/contract tests verify happy path, streaming chunk normalization, `429` + `Retry-After` backoff, timeout abort, malformed JSON rejection, and `CONTENT_FILTERED` handling.
- [ ] Structured output paths validate against Zod/Pydantic/JSON Schema and reject extra/missing required fields.
- [ ] Fallback routing refuses to degrade to a model missing required capability flags (e.g., tool calling or vision).
- [ ] Grep/secret scan confirms zero hard-coded API keys or auth headers in source, fixtures, or logs.

## Handoffs and collaboration
Coordinate with: `ai-application-engineer` (app lifecycle & telemetry), `ai-agent-architect` (tool-call schema & execution), `ai-inference-optimizer` (TTFT/TPOT, caching & model routing), `ai-security-guardrails` (secret hygiene, redaction & moderation), `multimodal-ai-engineer` (media payloads), and `ai-evaluation-engineer` (adapter regression evals).
