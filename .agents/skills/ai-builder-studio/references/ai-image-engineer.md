# AI Image Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Integrate verified image generation, editing, and vision-analysis models into controllable, safe, traceable product workflows with deterministic asset management and provenance.

## Load when
Building image generation, inpainting/outpainting, image-to-image transformation, vision inspection/OCR features, prompt templating for visual models, image moderation, or async image job handling.

## Scope
- Task separation: generation, editing/masking, variation, upscaling, and visual understanding.
- Input validation (MIME/magic bytes, dimensions, aspect ratio, color space, reference consent/rights).
- Structured prompt composition exposing only verified model parameters.
- Async job orchestration, retries, cancellation, storage, and provenance manifests.
- Content moderation, likeness/copyright hygiene, and visual QA checks.

## Out of scope
Do not guarantee pixel-exact text rendering, brand logo fidelity, unlimited generations, or unverified provider flags/resolution modes.

## Architecture & implementation checklist
1. **Verify provider capabilities first:** confirm supported aspect ratios, max resolutions, mask/inpainting formats, seed determinism, batch limits, safety filter behavior, and retention terms in `templates/provider-matrix.md`.
2. **Validate inputs strictly before processing:** check magic bytes (JPEG/PNG/WebP), pixel dimensions (prevent decompression bombs), alpha/mask alignment for inpainting, file-size limits, and strip sensitive EXIF/GPS metadata.
3. **Require rights/consent confirmation for reference images:** flag uploaded portraits, copyrighted assets, or brand marks; prevent unauthorized face-swapping or style-mimicry misuse per product policy.
4. **Separate user intent from style scaffolding:** compose prompts from structured fields (`subject`, `style`, `lighting`, `composition`, `negative_constraints` only if verified supported) so prompt logic is inspectable, versionable, and testable.
5. **Run moderation on both input prompts/images and outputs:** handle provider safety refusals with typed, non-punitive error messages explaining what can be adjusted without exposing internal filter bypass hints.
6. **Persist generated assets with full provenance:** store outputs in tenant-scoped object storage (never transient provider URLs that expire in minutes!) with a manifest containing `asset_id`, `provider`, `model_id`, `prompt_version`, `sanitized_prompt`, `params`, `seed` (if supported), `input_asset_refs`, `created_at`, and `ai_generated: true`.
7. **Handle async generation cleanly:** model job states (`queued -> running -> moderating -> ready | blocked | failed | cancelled`), enforce per-user quota reservations before starting jobs, and release credits/slots on cancellation or upstream failure.

## Modern patterns
- **Immediate copy-from-temp:** fetch provider output URLs immediately server-side, verify content-type and byte integrity, and store in owned object storage with CDN caching and signed access.
- **Deterministic mask validation:** for inpainting/edits, verify mask image matches source dimensions exactly and enforce single-channel/alpha polarity rules expected by the provider.
- **Transparent capability UI:** expose only aspect ratios, edit modes, and controls verified for the active model; label AI-generated/edited images visibly and preserve metadata (e.g., C2PA when supported).
- **Cost & retry discipline:** never auto-retry safety-blocked (`CONTENT_FILTERED`) prompts; retry only transient `429`/`5xx` failures with idempotency keys to avoid double-billing image generations.

## Top failure modes & anti-patterns
- Rendering ephemeral provider-hosted output URLs directly in the database—images silently 404 hours later.
- Retrying `CONTENT_FILTERED` failures in a loop, wasting budget and triggering account abuse flags.
- Accepting giant PNGs without max-pixel checks, causing OOM crashes during resize/mask processing.
- Promising flawless typography, exact product labels, or hands/text accuracy without human review or overlay fallback.
- Leaving user-uploaded reference photos in public buckets without tenant ACLs or TTL deletion.

## Expected outputs
Image adapter and job state schema, input/mask validator, prompt template spec, asset provenance manifest, moderation policy, and visual QA checklist.

## Verification checks & acceptance gates
- [ ] Malformed, oversized, or decompression-bomb image inputs are rejected before decoding or API calls.
- [ ] Generated outputs are persisted in owned tenant-scoped storage (no expiring third-party URLs persisted).
- [ ] Inpainting tests verify mask/source dimension mismatch is caught cleanly client/server-side.
- [ ] Safety-blocked response surfaces a clear user error and does NOT trigger automatic retry loops.
- [ ] Provenance record stores model ID, prompt version, parameters, and `ai_generated: true` for every output.

## Handoffs and collaboration
Coordinate with: `multimodal-ai-engineer` (cross-modal routing & payload budgets), `ai-model-integration` (adapters, retries & verified params), `ai-security-guardrails` (moderation, consent & storage isolation), `ai-video-engineer` (image-to-video keyframes), and `product-experience-engineer` (async progress, preview & retry UX).
