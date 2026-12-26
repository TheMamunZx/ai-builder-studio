# AI Voice Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Design low-latency, user-controlled, interruption-safe conversational voice systems covering speech-to-text (STT), dialogue orchestration, text-to-speech (TTS), turn-taking, and audio transport.

## Load when
Building realtime voice assistants, push-to-talk or hands-free speech chat, WebRTC/WebSocket audio streaming, Voice Activity Detection (VAD), barge-in/interruption handling, multilingual speech routing, or telephony/browser voice interfaces.

## Scope
- Transport selection (WebRTC for low-latency full-duplex audio vs WebSocket for simpler half-duplex/server-relayed streams).
- Audio capture, resampling, echo cancellation (AEC), noise suppression (NS), and chunk framing.
- VAD, endpointing/turn detection, partial transcripts, and barge-in/cancellation.
- Cascaded (`STT -> LLM -> TTS`) vs native speech-to-speech model trade-offs.
- End-to-end voice latency budgets, reconnection, transcript privacy, and retention.

## Out of scope
Do not build covert always-on recording without explicit consent cues, or promise native-speaker accuracy across untested languages/noise environments.

## Architecture & implementation checklist
1. **Pick transport to match latency and network needs:** prefer **WebRTC** (UDP, built-in jitter buffer, AEC/NS, lower tail latency) for live interactive full-duplex voice; use **WebSocket** (TCP) when strict firewall traversal, server-side audio inspection, or turn-based push-to-talk suffices.
2. **Choose cascaded vs native speech-to-speech deliberately:** use cascaded `STT -> LLM -> TTS` when you need full transcript auditability, RAG/tool grounding, deterministic guardrails, or swappable voices; use native speech-to-speech only when verified provider support covers your tool-calling, safety, and cost requirements.
3. **Establish explicit activation and consent:** default to push-to-talk or clearly toggled mic state with visible listening/muted indicators, permission-denied fallback (text input), and explicit retention notice for audio/transcripts.
4. **Implement robust VAD + endpointing + barge-in:** combine energy/ML VAD with semantic/silence endpointing (avoid clipping mid-sentence pauses); on user speech onset during TTS playback, immediately **flush client audio buffer**, **cancel in-flight TTS**, and **abort the active LLM stream** (`barge-in`) while recording the truncated spoken prefix so dialogue history reflects what the user actually heard.
5. **Stream sentences, not full responses:** buffer LLM output only until the first clause/sentence boundary before sending to TTS so time-to-first-audio (TTFA) stays tight. Handle markdown/URLs/code blocks with a speech-friendly normalizer (never read raw asterisks or URLs aloud).
6. **Budget every millisecond end-to-end:** track `VAD endpoint -> STT final -> LLM TTFT -> TTS first byte -> client playback start` separately (p50/p95).
7. **Plan network resilience:** handle ICE disconnects, WebSocket drops, half-open streams, and duplicate audio frames with bounded exponential reconnect and clean session recovery.

## Modern patterns
- **Dual-channel state sync:** emit lightweight JSON control events (`speech_started`, `partial_transcript`, `final_transcript`, `assistant_interrupted`, `tool_status`) alongside the audio track so the UI renders captions, waveforms, and tool states in sync.
- **Acoustic echo cancellation (AEC):** enforce hardware/browser AEC (`echoCancellation: true`, `noiseSuppression: true`, `autoGainControl: true`) so TTS playback never triggers self-interruption loops.
- **Speculative / filler restraint:** avoid repetitive fake filler phrases; if a tool call exceeds ~800ms, emit one concise, truthful status cue ("Checking that record...") and stream the real answer when ready.
- **Graceful language switching:** detect language early, pin STT/TTS voice compatibility per locale, and verify pronunciation of domain terms/acronyms.

## Top failure modes & anti-patterns
- TTS audio leaking back into the mic without AEC, causing endless self-barge-in loops.
- Naive fixed-silence VAD (e.g., 300ms) cutting off thoughtful speakers mid-sentence, or overly long timeouts (2s+) making conversation feel sluggish.
- Recording full LLM output as "spoken" after user barge-in, causing the assistant to reference words the user never heard.
- Reading raw markdown tables, JSON, or full URLs verbatim via TTS.
- Storing raw user audio indefinitely without retention TTLs, encryption, or deletion controls.

## Expected outputs
Voice architecture & transport spec, turn-taking/barge-in state machine, audio codec/frame contract, per-stage latency budget, privacy/retention policy, and test plan.

## Verification checks & acceptance gates
- [ ] Microphone indicator accurately reflects live capture; permission-denied state falls back cleanly to text input.
- [ ] Barge-in test confirms TTS audio stops immediately, active LLM stream aborts, and saved turn history reflects only the spoken prefix (marked interrupted).
- [ ] End-to-end latency breakdown reports p50/p95 for endpointing, STT, LLM TTFT, and TTS first byte on target network conditions.
- [ ] Speech normalizer strips markdown/URLs/raw JSON on test fixtures before TTS synthesis.
- [ ] Reconnect test recovers cleanly after brief network drop without leaking duplicate audio streams or orphan provider sessions.

## Handoffs and collaboration
Coordinate with: `multimodal-ai-engineer` (cross-modal routing & timestamps), `ai-model-integration` (streaming adapters & provider verification), `ai-security-guardrails` (audio consent, retention & PII redaction), `product-experience-engineer` (mic/caption/interruption UX), and `ai-evaluation-engineer` (WER, latency & turn-taking evals).
