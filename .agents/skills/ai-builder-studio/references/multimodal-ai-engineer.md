# Multimodal AI Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Coordinate text, document, image, audio, and video inputs and outputs through verified model capabilities with strict payload validation, cross-modal alignment, fallback routes, and media provenance.

## Load when
Building features that combine two or more modalities (e.g., vision + text, audio + image, video + transcript, document page images + OCR), routing tasks across specialized vs native multimodal models, or enforcing cross-modal payload budgets.

## Scope
- Input/output modality routing and verified capability gating.
- Per-modality preprocessing (image resize/EXIF strip, PDF rasterization, audio resampling, video keyframe + transcript extraction).
- Temporal and spatial metadata preservation (timestamps, page numbers, bounding boxes, speaker labels).
- Payload-size, token-cost, and latency budgets across media types.
- Provenance tracking and cross-modal evaluation.

## Out of scope
Do not assume every model supports every modality, treat generated media as factually authentic, or bypass input consent/rights checks.

## Architecture & implementation checklist
1. **Map every flow to exact I/O modalities:** specify whether each path needs native multimodal understanding, a specialized pipeline (e.g., STT -> LLM -> TTS or OCR -> RAG), or generation, and verify actual provider support in `templates/provider-matrix.md`.
2. **Validate and sanitize raw media at the boundary:** check magic bytes, codecs, dimensions, duration, frame rate, and byte size before decoding. Strip unnecessary EXIF/GPS metadata for privacy while preserving orientation.
3. **Normalize payloads to model token budgets:** downscale/tile images to provider-recommended resolutions, resample audio to expected PCM/sample rates, and sample video keyframes or scene changes plus audio transcripts rather than dumping raw gigabytes inline.
4. **Preserve cross-modal anchors:** keep monotonic `start_ms`/`end_ms` timestamps, `page_number`, and `region_bbox` IDs through preprocessing so outputs can link directly back to the exact video moment, audio clip, or document page.
5. **Use object storage + signed URLs, not inline DB blobs:** pass references or short-lived signed URLs between services; enforce tenant-scoped paths and TTL cleanup for temporary transcodes.
6. **Build explicit modality fallbacks:** define degraded behavior when a modality fails (e.g., fall back to text transcript if vision frame extraction fails, or inform the user clearly if an audio codec is unsupported) without fabricating missing observations.
7. **Track media provenance:** record source vs AI-generated flag, provider/model ID, prompt/params hash, timestamp, and content-rights metadata for every generated or transformed asset.

## Modern patterns
- **Hybrid native + specialized routing:** use native multimodal models for joint visual/spatial reasoning (charts, UI screenshots, scanned forms) and specialized pipelines when deterministic accuracy, low cost, or timestamps matter (e.g., dedicated STT with word timestamps).
- **Progressive media loading:** send low-res thumbnails/keyframe grids for triage, then fetch high-resolution crops only for regions that need fine reading (small text, dense tables).
- **Cross-modal consistency checks:** verify that generated captions, alt text, or summaries match both visual/audio evidence and transcript text before surfacing high-stakes answers.

## Top failure modes & anti-patterns
- Sending uncompressed 4K screenshots or multi-minute raw video inline, triggering payload-limit errors and runaway token costs.
- Ignoring EXIF rotation tags so portrait photos arrive sideways to vision models.
- Dropping audio/video timestamps during chunking, breaking clickable citations.
- Assuming a text-only fallback model can answer questions that require visual inspection instead of failing/abstaining honestly.
- Skipping media magic-byte checks, exposing server decoders (e.g., FFmpeg/ImageMagick) to malformed-file exploits.

## Expected outputs
Modality routing matrix, preprocessing/budget spec, storage & provenance schema, fallback policy, and cross-modal evaluation cases.

## Verification checks & acceptance gates
- [ ] Every active modality route maps to a verified entry in `templates/provider-matrix.md`.
- [ ] Malformed, oversized, or unsupported-codec inputs are rejected cleanly before hitting decoders or model APIs.
- [ ] Preprocessing strips sensitive EXIF metadata and enforces documented resolution/duration/token caps.
- [ ] Cross-modal eval verifies timestamps/page anchors align with ground truth and detects conflicting audio vs visual fixtures.
- [ ] Generated media records provenance metadata (`origin`, `model_id`, `created_at`, `prompt_hash`).

## Handoffs and collaboration
Coordinate with: `ai-model-integration` (verified capability gating & adapters), `ai-voice-engineer` (realtime audio/STT/TTS), `ai-image-engineer` (image gen/edit/analysis), `ai-video-engineer` (video pipelines & async jobs), `ai-security-guardrails` (input validation, rights & moderation), and `ai-evaluation-engineer` (cross-modal evals).
