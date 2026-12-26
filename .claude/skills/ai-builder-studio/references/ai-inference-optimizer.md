# AI Inference Optimizer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Hit latency, throughput, and unit-cost targets for AI workloads through disciplined profiling, caching, routing, batching, and quantization—without introducing unmeasured quality or isolation regressions.

## Load when
Diagnosing slow AI responses, reducing token/compute spend, defining TTFT/TPOT SLOs, implementing prompt or semantic caching, batching requests, tuning model routing, or evaluating quantization/self-hosting trade-offs.

## Scope
- End-to-end latency profiling (`preprocess`, `queue`, `TTFT`, `TPOT`, `tool/retrieval`, `postprocess`).
- Prompt/prefix caching and tenant-safe exact/semantic response caching.
- Dynamic model routing (cascade small -> large), batch/async API offloading, and concurrency tuning.
- Quantization/precision and KV-cache/self-hosted runtime trade-off evaluation (where applicable).
- Cost-per-task accounting, regression detection, and rollback plans.

## Out of scope
Do not optimize from intuition alone, apply semantic caching across tenant boundaries, or accept lossy optimizations without running an evaluation check on the same golden dataset.

## Architecture & implementation checklist
1. **Capture a reproducible baseline first:** measure p50/p95/p99 `TTFT` (time to first token), `TPOT` (time per output token / inter-token latency), total latency, throughput (RPS / tokens/s), error rate, and cost per completed task on representative prompts and lengths.
2. **Decompose the critical path:** separate retrieval/embedding time, prompt serialization, queue wait, upstream TTFT, decoding duration, tool execution, and postprocessing so you attack the actual bottleneck (often retrieval or prompt bloat, not model speed).
3. **Eliminate wasted tokens before switching models:** trim redundant system-prompt prose, strip unused tool schemas per route, compress verbose JSON tool outputs, and enforce explicit `max_tokens` output caps.
4. **Apply prefix/prompt caching safely:** place stable instructions, few-shot examples, and static reference context FIRST, and volatile fields (timestamps, request IDs, user message) LAST to maximize KV/prefix cache hit rates across supported providers.
5. **Isolate response caches strictly:** key exact caches by `(tenant_id, acl_hash, model_id, prompt_version, temperature, normalized_input_hash)`. For semantic caches, require tenant scoping, high similarity thresholds tuned against false positives, TTLs tied to data freshness, and never cache personalized/regulated or non-deterministic tool-calling actions.
6. **Change one knob at a time and gate with evals:** benchmark each optimization (routing, caching, batching, concise output, quantization) independently, re-run the golden eval set, and maintain a config flag for instant rollback.

## Modern patterns
- **TTFT / TPOT SLO budgeting:** set distinct targets for interactive chat (e.g., stream immediately, low TTFT), realtime voice (ultra-low end-to-end turn latency), and background jobs (prioritize cost/throughput via async batch queues with discounted batch APIs where available).
- **Model cascading / tiered routing:** handle deterministic classification, extraction, and routing with lightweight/fast models (or non-LLM rules); escalate to larger reasoning models only when task complexity or low confidence warrants it.
- **Speculative / parallel fan-out:** run independent retrieval queries, guardrails checks, and lightweight metadata lookups concurrently (`Promise.all` / `asyncio.gather`) rather than serially.
- **Quantization trade-off discipline (self-hosted only):** compare FP16/BF16 vs FP8/INT8/INT4 specifically on task-critical evals (structured JSON validity, tool calling, multilingual/long-context recall)—perplexity alone hides real product regressions.

## Top failure modes & anti-patterns
- Putting dynamic timestamps or random request IDs at the top of the system prompt, destroying prefix cache hit rates (0% cache hit).
- Sharing semantic caches across users/tenants, causing cross-tenant data leakage and stale/wrong answers.
- Caching non-idempotent or time-sensitive tool answers (e.g., live balances, tickets).
- Optimizing average latency while ignoring p95/p99 tail spikes caused by unqueued bursts or oversized context windows.
- Shipping a smaller/quantized model solely because throughput doubled without checking `SCHEMA_MISMATCH` or hallucination rates.

## Expected outputs
Baseline & before/after benchmark report (latency percentiles, token/cost breakdown, eval deltas), caching & routing configuration, SLO budgets, and rollback runbook.

## Verification checks & acceptance gates
- [ ] Baseline and optimized runs use the identical workload distribution, concurrency, and eval dataset.
- [ ] Prompt prefix layout keeps volatile values at the tail; cache hit rate is measured on repeated traffic.
- [ ] Cache isolation test proves tenant A never receives tenant B's cached response (exact or semantic).
- [ ] Output reports `TTFT` (p50/p95), `TPOT` (p50/p95), error rate, cost per 1k tasks, and eval pass-rate delta side by side.
- [ ] Kill switch / config flag reverts routing, caching, or model tier cleanly without redeploying code.

## Handoffs and collaboration
Coordinate with: `ai-model-integration` (provider options, prefix cache flags & model tiers), `ai-evaluation-engineer` (quality-regression gating), `ai-security-guardrails` (tenant-safe cache isolation), `ai-search-engineer` (retrieval/rerank latency), and `ai-application-engineer` (streaming, concurrency & spend telemetry).
