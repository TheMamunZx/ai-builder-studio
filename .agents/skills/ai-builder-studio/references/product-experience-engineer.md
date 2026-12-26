# Product Experience Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Engineer end-to-end AI user journeys that feel responsive, transparent, forgiving, and trustworthy—handling non-determinism, streaming, citations, tool calls, permissions, and recoverable failures cleanly.

## Load when
Defining or implementing user flows, onboarding, streaming interaction logic, tool-call/approval UX, citation inspection, error/retry recovery, draft preservation, cost/data transparency, or feedback loops in AI features.

## Scope
- End-to-end journey mapping (entry, capability discovery, prompt submission, streaming, tool/approval pauses, completion, follow-up, export/delete).
- AI trust signals (grounding/citations, uncertainty/abstention, provenance/AI-generated labels, editability/undo).
- Resilient state handling (`idle`, `optimistic`, `queued`, `streaming`, `awaiting_tool`, `awaiting_approval`, `partial/cancelled`, `empty`, `offline`, `rate_limited`, `error`).
- Draft preservation, retry/regenerate, idempotent actions, and permission/cost disclosures at decision points.
- Keyboard, touch, and assistive-technology usability across live-updating views.

## Out of scope
Do not fabricate user research findings, hide model limitations or AI-generated labels, or trap users inside destructive actions without confirmation and clear consequences.

## Architecture & implementation checklist
1. **Make the state machine explicit in UI code:** model every turn with typed states mirroring the backend stream (`streaming`, `tool_running`, `approval_required`, `abstained`, `interrupted`, `failed`) rather than tangled boolean flags (`isLoading && !isError && hasText`).
2. **Preserve user intent and drafts across failures:** never clear the composer until the server confirms acceptance; on timeout, `429`, offline, or validation failure, keep the prompt and attachment list intact with one-click retry (and countdown timer when `Retry-After` is present).
3. **Design truthful latency masking:** acknowledge submission synchronously (<100ms optimistic bubble), display real backend stage labels (`Retrieving documents`, `Running calendar lookup`, `Drafting response`), and allow cancellation at any stage—avoid fake step sequences or deceptive progress percentages.
4. **Surface citations & confidence for verification:** let users open the exact cited snippet without losing their place in the conversation (inline popover or side drawer with keyboard `Esc` close and focus return). Clearly explain abstentions ("No authorized documents matched...") with actionable next steps (refine query, upload file, widen date filter).
5. **Make agent tool calls & approvals unmistakable:** show plain-language action summaries before executing side effects (what will change, target account/record, reversible vs irreversible), provide explicit **Approve** / **Edit** / **Deny** controls, and persist decision history so users know what actually ran.
6. **Support edit, regenerate, and feedback gracefully:** allow copying clean text/markdown, editing a previous prompt, regenerating with clear version switching, and lightweight thumbs/correction feedback wired to eval triage—without cluttering every line.
7. **Disclose privacy, limits, and costs at point of decision:** explain when files are uploaded to external models, show quota/budget consumption before heavy batch/media jobs, and provide clear delete/clear-history controls.

## Modern patterns
- **Non-hijacking auto-scroll:** stick to the bottom while streaming only when the user is already near the bottom; if the user scrolls up, pause auto-scroll and offer a subtle "Jump to latest" button.
- **Throttled live announcements:** update `aria-live="polite"` at phase changes ("Generating response", "Response complete", "Error: rate limited") rather than every token chunk, ensuring screen-reader accessibility.
- **Graceful partial recovery:** when a stream dies midway, keep the already-rendered text visibly marked as incomplete with `Retry` / `Continue` options rather than blanking the screen.
- **Deterministic fallback controls:** when AI synthesis fails, still show verified raw search results, extracted tables, or downloadable artifacts so users can finish their task manually.

## Top failure modes & anti-patterns
- Wiping a long, carefully written user prompt after a transient 500 or network blip.
- Showing only an opaque spinner for 12+ seconds with no phase status or cancel button.
- Auto-scrolling relentlessly during streaming while a user tries to click a citation or read paragraph 1.
- Auto-approving or burying side-effecting tool actions inside collapsed "Details" accordions.
- Rendering fabricated confidence bars (e.g., "94% accurate") without calibrated measurement behind them.
- Claiming analytics/usability results that were never measured.

## Expected outputs
End-to-end journey map, UI state-transition spec, interaction/recovery contract (retry, cancel, draft preservation, HITL approval), accessibility notes, and usability acceptance criteria.

## Verification checks & acceptance gates
- [ ] Simulated network drop, `429` with `Retry-After`, and timeout keep the user's draft intact and surface actionable recovery.
- [ ] Scrolling up during an active stream pauses auto-scroll and reveals a keyboard-accessible "Jump to latest" affordance.
- [ ] Stop/cancel aborts the in-flight run, preserves streamed prefix, and marks it interrupted (not completed).
- [ ] Citation drawer opens with click/Enter, closes with `Esc`, and returns focus to the triggering citation badge.
- [ ] Side-effecting tool calls pause on an explicit `Approve / Deny` decision state with clear target summary.
- [ ] Screen-reader smoke check confirms live region announces status/completion without per-token spam.

## Handoffs and collaboration
Coordinate with: `human-centered-product-design` (visual system & tokens), `design-quality-critic` (defect & WCAG audit), `ai-application-engineer` (streaming events & persistence), `ai-agent-architect` (tool/HITL contracts), `rag-engineer` (citation/abstention payloads), and `ai-security-guardrails` (consent, disclosure & safe error copy).
