# AI Video Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Build reliable video understanding, generation, and editing pipelines using verified async provider APIs, durable job state machines, strict media validation, and traceable asset provenance.

## Load when
Designing text-to-video or image-to-video generation flows, video understanding/summarization pipelines, shot/scene segmentation, long-running async video job polling/webhooks, or clip assembly and transcoding workflows.

## Scope
- Separation of video understanding (analysis), generation (synthesis), editing, and deterministic assembly/transcoding.
- Async job orchestration (submit, webhook/poll, idempotency, timeout, cancel, retry, cost reservation).
- Media validation and normalization (container, codec, FPS, resolution, duration, aspect ratio, audio track).
- Clip lifecycle, storage tiers, retention cleanup, and provenance metadata.
- Temporal consistency, artifact, and prompt-adherence QA.

## Out of scope
Do not assume synchronous HTTP responses for video generation, invent unverified duration/resolution modes, or run unbounded paid batch renders without explicit user approval.

## Architecture & implementation checklist
1. **Separate probabilistic AI from deterministic media assembly:** use AI models for understanding, keyframe/shot generation, or captions; use deterministic media tooling (e.g., FFmpeg, only when verified installed) for trimming, concatenation, muxing, burning captions, and container transcoding.
2. **Verify async API limits and cost upfront:** document max duration, supported aspect ratios, FPS, input-image rules, webhook/polling intervals, retention window of provider URLs, and per-second billing in `templates/provider-matrix.md`. Require user approval before paid large/batch generation jobs.
3. **Model a durable job state machine:** persist `job_id`, `tenant_id`, `idempotency_key`, `provider_job_id`, `status` (`pending -> uploading -> submitted -> processing -> downloading -> verifying -> ready | blocked | failed | cancelled | timed_out`), `progress`, `cost_estimate`, `actual_cost`, and `error_code` in a database—never keep job tracking solely in process memory.
4. **Use webhooks + bounded fallback polling:** verify webhook signatures and handle duplicate delivery idempotently. When webhooks are unavailable, poll with capped exponential backoff and a hard wall-clock timeout.
5. **Validate uploaded and output videos defensively:** check magic bytes/container metadata, enforce max duration/file size/resolution caps before transcoding, verify non-zero duration and playable video/audio streams on downloaded outputs (`ffprobe`-style check when available), and reject corrupted files before marking `ready`.
6. **Copy outputs immediately & enforce lifecycle:** download provider-hosted video blobs to owned tenant-scoped object storage before temporary URLs expire, generate lightweight thumbnails/proxies for UI previews, and apply TTL cleanup to failed/intermediate clips.
7. **For video understanding, budget frames + audio:** combine scene-change or uniform keyframe sampling (with timestamps) + STT transcript so long videos stay within model context and token budgets while preserving exact seekable timestamps.

## Modern patterns
- **Storyboard-first / image-to-video gating:** validate cheap keyframes/storyboards (`ai-image-engineer`) with the user before spending credits on expensive multi-second video generation.
- **Per-clip isolation for assembly:** generate and verify independent shots with shared style/character reference constraints; re-render only failed shots instead of regenerating an entire sequence.
- **Audio/video sync checks:** track explicit PTS/duration drift when muxing generated narration or music with video clips.
- **Provenance & rights manifest:** record `source_type`, `provider/model_id`, `input_refs`, `prompt_hash`, `license/consent_ref`, and `ai_generated: true` per clip and final composite.

## Top failure modes & anti-patterns
- Holding open an HTTP request waiting for a 60-300s video generation job until gateway timeouts drop the paid job.
- Tracking async job IDs in memory so a server restart orphans paid jobs and leaves users stuck on "processing...".
- Generating duplicate paid jobs on webhook retries or user double-clicks because `idempotency_key` is missing.
- Persisting expiring provider download URLs instead of archiving assets to owned object storage.
- Treating a 0-byte or truncated MP4 as `ready` because the provider API returned HTTP 200.

## Expected outputs
Video workflow architecture, durable job state machine, webhook/polling contract, media validation spec, provenance manifest, and failure/cost tests.

## Verification checks & acceptance gates
- [ ] Submitting the same `idempotency_key` twice creates only one provider job and one cost reservation.
- [ ] Server restart mid-job resumes polling/webhook handling cleanly from persisted state.
- [ ] Duplicate or out-of-order webhook deliveries are handled idempotently and signature-verified.
- [ ] Output verification rejects 0-byte, corrupt, or wrong-container artifacts before setting status `ready`.
- [ ] Budget/approval gate blocks batch or high-cost generation jobs without explicit confirmation.
- [ ] Video understanding outputs preserve valid seekable timestamps within clip bounds.

## Handoffs and collaboration
Coordinate with: `ai-image-engineer` (keyframes & storyboard gating), `multimodal-ai-engineer` (frame+transcript budgets & cross-modal sync), `ai-model-integration` (async adapters & retries), `ai-security-guardrails` (moderation, consent & SSRF-safe media fetch), and `product-experience-engineer` (long-job progress, preview & cancel UX).
