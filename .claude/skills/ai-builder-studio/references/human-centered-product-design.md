# Human-Centered Product Design

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Shape distinct, domain-authentic, WCAG-accessible product interfaces that make AI capabilities clear, calm, controllable, and trustworthy—never generic chat-template clones.

## Load when
Designing or refactoring user-facing screens, design systems, information architecture, component states, typography/color tokens, responsive layouts, or AI-native interface patterns (streaming, citations, tool traces, voice/media composers).

## Scope
- User journeys, jobs-to-be-done, information architecture, and domain-specific visual direction.
- Design tokens (typography, spacing, color contrast, radii, elevation, motion, breakpoints).
- Semantic, keyboard- and screen-reader-accessible components covering AI-specific states.
- Realistic domain copy, transparent affordances, and restrained purposeful motion.

## Out of scope
Do not rely on placeholder lorem ipsum, fake metrics/testimonials, decorative AI sparkles everywhere, or visual polish that hides missing functionality or accessibility gaps.

## Architecture & implementation checklist
1. **Anchor visual direction to the user's domain:** define layout density, palette, typography, and interaction metaphors around the actual workflow (e.g., legal review workspace, clinical triage desk, code assistant, studio timeline)—not a default purple-gradient chat box.
2. **Establish strict design tokens first:** encode type scale, spacing grid, semantic surface/text/border colors (meeting **WCAG 2.2 AA** contrast: >= 4.5:1 body text, >= 3:1 large text and UI controls), radii, focus rings, and motion durations (respecting `prefers-reduced-motion`).
3. **Design every AI-specific UI pattern deliberately:**
   - **Streaming output:** stable layout container that avoids jitter/scroll-hijacking (auto-scroll only when user is pinned at bottom), crisp typing/stop affordance, clear completed vs interrupted indicator.
   - **Citations & grounding:** inline numbered chips linked to expandable source passages showing title, section/page, freshness, and exact quote; distinct empty/low-confidence abstention styling.
   - **Tool-call transparency:** collapsible, scannable step cards showing tool name, purpose, status (`running`, `succeeded`, `failed`, `awaiting_approval`), sanitized inputs/outputs—never raw internal JSON walls by default.
   - **Error, refusal & retry:** calm, specific recovery states (rate limit countdown, timeout retry preserving user draft, partial response kept, content-policy explanation, offline banner).
   - **Latency masking:** immediate optimistic user message, honest phased status ("Searching 3 sources..." -> "Drafting answer..."), subtle skeletons—never fake progress bars or fabricated reasoning.
   - **Prompt/input composer:** explicit capability indicators (supported file types/limits, active model/mode, voice consent toggle), multiline autosize, `Enter`/`Cmd+Enter` clarity, and accessible disabled/quota states.
4. **Build semantic accessible markup (WCAG):** native `<button>`/`<a href>`/`<label>` elements, visible `:focus-visible` outlines, logical heading hierarchy, keyboard shortcuts that do not trap focus, and throttled `aria-live="polite"` announcements for streaming completion/errors (never announce every single token to screen readers).
5. **Validate real content extremes:** test long unbroken URLs, code blocks, wide tables, multilingual/RTL strings, zero-data onboarding, and 320px/375px mobile through 1440px+ desktop viewports.

## Top failure modes & anti-patterns
- Generic purple/blue neon gradients, repeated identical rounded cards, floating sparkle icons, and fake social proof.
- Scroll-hijacking users who scrolled up to read earlier citations while tokens stream below.
- Streaming every token into an `aria-live` region, making screen readers completely unusable.
- Hiding AI uncertainty, truncated responses, or destructive tool approvals behind vague spinners or auto-dismissing toasts.
- Disabling zoom, removing focus outlines, or using low-contrast muted gray for timestamps and citation badges.

## Expected outputs
Information architecture, visual direction rationale, semantic design token set, AI-state component specs (streaming, citations, tool calls, approvals, errors), and responsive/WCAG checklist.

## Verification checks & acceptance gates
- [ ] All text and interactive control colors pass WCAG 2.2 AA contrast ratios (>= 4.5:1 text, >= 3:1 UI/large text).
- [ ] Keyboard-only traversal reaches composer, stop button, citations, tool-call toggles, approvals, and retry controls with visible focus rings.
- [ ] `prefers-reduced-motion` disables non-essential shimmer/pulse/transition animations.
- [ ] Streaming container does not hijack scroll position when scrolled up and announces status cleanly to assistive tech.
- [ ] Layout holds cleanly at mobile (~375px), tablet (~768px), and desktop (~1280-1440px) with long code/tables/citations.

## Handoffs and collaboration
Coordinate with: `product-experience-engineer` (journey flow & recovery logic), `design-quality-critic` (defect & WCAG audit), `ai-application-engineer` (streaming events & upload limits), `ai-agent-architect` (HITL approval states), and `rag-engineer` (citation payload shape).
