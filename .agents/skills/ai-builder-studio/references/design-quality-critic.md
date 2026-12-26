# Design Quality Critic

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Rigorously audit an implemented interface against visual craft, domain distinctiveness, responsive behavior, WCAG accessibility, and AI-specific interaction states—turning concrete evidence into prioritized fixes.

## Load when
Reviewing a newly built or modified UI, running pre-release visual/accessibility QA, diagnosing layout/contrast/streaming defects, or checking whether AI states (citations, tool calls, errors, latency) hold up under realistic conditions.

## Scope
- Visual hierarchy, typography, alignment, spacing rhythm, density, and brand/domain fit.
- Responsive integrity across mobile, tablet, and desktop viewports.
- WCAG 2.2 AA accessibility (semantics, contrast, focus order, keyboard operation, `aria-live`, reduced motion).
- Standard interaction states (`default`, `hover`, `focus`, `active`, `disabled`, `loading`, `empty`, `error`, `success`, `permission_denied`).
- AI-specific UX states (`streaming`, `cancelled/interrupted`, `citations`, `low-confidence/abstention`, `tool-call trace`, `HITL approval`, `rate-limited/retry`, `latency masking`).
- Copy accuracy (no placeholder text, invented metrics, fake social proof, or misleading capability claims).

## Out of scope
Do not invent aesthetic complaints without user impact, rewrite unrelated working styles, or claim visual/runtime verification when you could not actually inspect or run the UI.

## Review checklist & audit rubric
1. **Run and inspect real rendered states:** capture or inspect representative screens at target viewports (`~375px`, `~768px`, `~1280px+`)—including empty, mid-stream, tool-pending, error, and long-content views, not just a single static screenshot.
2. **Audit AI-specific failure surfaces:**
   - **Streaming:** Does layout shift violently? Does it yank scroll away when user reads above? Is the Stop button obvious and keyboard-accessible? Is partial/cancelled text clearly marked?
   - **Citations:** Are inline badges legible and clickable? Do links open the exact supporting passage/page? Are ungrounded/abstained states visually distinct from answered states?
   - **Tool-call transparency:** Can users see what tool ran, whether it succeeded/failed, and inspect details without choking on raw JSON? Are destructive HITL approvals impossible to trigger accidentally?
   - **Error & retry:** Do `429`/timeout/network/filter failures preserve the user's draft? Do retry buttons actually reflect backoff/rate-limit state? Are technical stack traces kept out of user copy?
   - **Latency masking:** Are waiting states truthful (phase labels, no stuck 99% bars, no infinite silent spinners)?
3. **Audit WCAG 2.2 AA accessibility:** verify contrast ratios, landmark/heading structure, form `<label>` associations, focus trap safety in citation drawers/modals, keyboard reachability of hover-only actions (copy/regenerate/feedback), `aria-live` throttling, and `prefers-reduced-motion`.
4. **Audit visual craft & anti-patterns:** flag cramped or inconsistent spacing, truncated labels, horizontal overflow on code/tables, generic AI template tropes (neon gradients, redundant card nesting, fake sparklines), and low-trust copy.
5. **Triage objectively:** classify each finding as:
   - `Blocker / P0`: breaks core task, blocks keyboard/screen-reader access, hides destructive action/approval, or leaks error/internal data.
   - `High / P1`: serious contrast/mobile overflow, lost draft on error, broken citation inspection, scroll-hijacking during stream.
   - `Medium / P2`: visual hierarchy, spacing inconsistency, unclear microcopy, missing subtle hover/focus polish.
   - `Note / Preference`: subjective polish clearly separated from objective defects.
6. **Verify remediation:** fix P0/P1 first, re-inspect the affected states and viewports, and report any unverified views honestly.

## Top failure modes & anti-patterns
- Auditing only the happy-path desktop screenshot and missing mobile overflow, empty state, and error states.
- Mixing personal style opinions with real accessibility/usability defects.
- Putting copy/retry/delete actions on hover-only states unreachable on touch devices or keyboard navigation.
- Marking an audit "passed" without checking contrast, focus rings, or streaming/interrupted behavior.

## Expected outputs
Prioritized audit table (`Severity`, `State/Viewport`, `Component`, `Evidence`, `User Impact`, `Concrete Fix`), remediation summary, and before/after verification notes.

## Verification checks & acceptance gates
- [ ] Zero unresolved P0 blockers (task breakage, inaccessible core controls, unsafe HITL approvals, raw secret/trace leaks).
- [ ] Every audited issue cites concrete evidence (file/line, selector, viewport, or screenshot observation).
- [ ] AI-specific states (streaming, stop/cancel, citation drawer, tool trace, error/retry preserving draft) were explicitly inspected or marked `UNVERIFIED`.
- [ ] Re-test confirms fixes resolve the defect without introducing overflow or focus regressions.

## Handoffs and collaboration
Coordinate with: `human-centered-product-design` (tokens & component patterns), `product-experience-engineer` (journey & error-recovery fixes), `ai-application-engineer` (backend event/error payload fixes), and `ai-evaluation-engineer` (UI-coupled regression checks).
