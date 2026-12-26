# AI Evaluation Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Build repeatable, decision-grade evaluations that catch regressions in quality, groundedness, safety, tool use, latency, and cost before code or prompt changes ship.

## Load when
Designing golden evaluation datasets, scoring rubrics, automated eval harnesses, LLM-as-a-judge graders, hallucination/groundedness checks, adversarial/red-team tests, or release-gate scorecards.

## Scope
- Golden dataset curation (representative, edge-case, unanswerable, and adversarial cases with provenance).
- Deterministic assertions (JSON schema, regex/exact facts, citation existence, tool-call args, ACL isolation).
- Calibrated LLM-as-a-judge rubrics validated against human labels (inter-rater agreement).
- Retrieval, groundedness, safety, robustness, latency, and cost regression tracking across versions.
- Release-gate thresholds, sample-size limitations, and failure taxonomy.

## Out of scope
Do not report public leaderboard scores as proof of product fitness, use unapproved PII in eval fixtures, or ship an uncalibrated LLM judge as a rubber stamp.

## Architecture & implementation checklist
1. **Define explicit pass/fail criteria and severity tiers:** label each case `critical` (security/ACL/data leak/harm—zero tolerance), `high` (wrong core answer, broken schema, fabricated citation), or `medium/low` (tone, verbosity, formatting).
2. **Build balanced golden sets (`templates/eval-cases.jsonl`):** cover happy paths, ambiguous prompts, missing-evidence abstentions, multi-turn follow-ups, malformed inputs, long-context distractors, and adversarial prompt injections. Anonymize or synthesize any real user examples.
3. **Layer deterministic checks before LLM judges:** run fast, reproducible checks first—JSON Schema validity, `must_include`/`must_not_include`, exact tool name and parameter assertions, citation ID resolution, HTTP/ACL enforcement, and latency/token caps.
4. **Calibrate LLM-as-a-judge evaluators rigorously:** give judges explicit binary or anchored rubric criteria (avoid vague 1-10 vibes), force structured verdict JSON (`score`, `reasoning`, `evidence_quote`), blind judge to model name, randomize A/B order to kill position bias, and measure agreement against a small human-labeled calibration subset.
5. **Version and compare apples-to-apples:** pin `dataset_version`, `prompt_version`, `model_id`, `temperature`, and `retrieval_snapshot`; compare candidate vs baseline on the exact same cases and report delta + failure-category breakdown.
6. **Gate releases honestly:** surface confidence limits (small sample sizes, non-determinism across runs). Run high-variance stochastic cases `N >= 3` times (`pass@k` or mean/min) where budget allows.

## Modern patterns
- **Deterministic vs judge separation:** never pay an LLM judge to check whether JSON parses, whether a forbidden string leaked, or whether a citation exists in the retrieved list—those belong in deterministic unit checks.
- **Pairwise blinded comparison:** when tuning prompts or swapping models, pairwise blinded A/B scoring with swapped order (`(A,B)` and `(B,A)`) is far more stable than absolute 1-5 scores.
- **Trajectory evals for agents:** grade not only final text but tool selection, argument validity, step count, loop termination, idempotency, and approval-gate adherence.
- **CI/PR tiering:** run fast deterministic + small smoke evals on every PR; run full golden + adversarial + judge suites (with explicit budget approval) before release or model/prompt upgrades.

## Top failure modes & anti-patterns
- Evaluating only on the 5 happy-path prompts used during development (overfitting / vibe checking).
- Letting the exact same model generate and self-grade without anchoring criteria or human spot-checks (self-preference bias).
- Using a 1-10 LLM judge score with no rubric definitions, yielding noisy ±2-point drift between runs.
- Data leakage: putting evaluation questions into few-shot system prompts or RAG test docs.
- Reporting a single aggregate score (e.g., "84%") while hiding `critical` ACL or prompt-injection failures.
- Running live paid eval suites silently without user budget awareness.

## Expected outputs
Versioned golden dataset (`eval-cases.jsonl`), grading rubric, automated harness, human-calibration notes, comparative scorecard with failure taxonomy, and release recommendation.

## Verification checks & acceptance gates
- [ ] Dataset covers happy path, abstention/out-of-corpus, malformed input, and adversarial/ACL cases with explicit `severity`.
- [ ] Deterministic assertions run offline with zero flaky LLM calls and catch schema, citation, and forbidden-string violations.
- [ ] LLM judge outputs structured verdicts, mitigates position bias (for A/B), and documents agreement against human-labeled spot checks.
- [ ] Scorecard reports `critical` failures separately (0 allowed for release), pass rate, groundedness, p95 latency, and cost delta vs baseline.
- [ ] Known limitations (sample size, judge model bias, untested locales/modalities) are explicitly documented.

## Handoffs and collaboration
Coordinate with: `ai-application-engineer` (end-to-end flows), `ai-model-integration` (model swap evals), `ai-agent-architect` (trajectory & tool evals), `ai-security-guardrails` (red-team & injection fixtures), `rag-engineer` (retrieval & groundedness evals), and `ai-inference-optimizer` (cost/latency vs quality gates).
