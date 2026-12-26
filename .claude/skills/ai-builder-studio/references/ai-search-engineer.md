# AI Search Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Deliver fast, accurate, freshness-aware search experiences combining query understanding, hybrid retrieval, ranking, deduplication, and source-grounded synthesis.

## Load when
Designing search APIs, query rewriting/expansion, BM25 + dense hybrid retrieval with Reciprocal Rank Fusion (RRF), metadata facets, freshness boosting, near-duplicate collapsing, or search-answer synthesis.

## Scope
- Query classification, normalization, filter extraction, and optional bounded query expansion/HyDE.
- Lexical (BM25/FTS), dense vector, and hybrid fusion (RRF / weighted score calibration).
- Metadata/facet filtering, freshness decay, authority weighting, and deduplication.
- Snippet extraction, source-level citation synthesis, and conflicting-source presentation.
- Search relevance evaluation (`Recall@K`, `nDCG@K`, `MRR`, zero-result rate, latency).

## Out of scope
Do not claim exhaustive web coverage, rely on truncated search snippets as proof for high-stakes claims, or bypass source freshness/permission constraints.

## Architecture & implementation checklist
1. **Define search boundaries and freshness SLAs:** distinguish static corpus search, incremental internal index, and live external web search; attach `published_at`, `indexed_at`, and `source_authority` metadata.
2. **Parse intent before hitting indexes:** extract explicit filters (date ranges, doc types, tenants, exact quoted phrases, IDs) via deterministic rules before invoking an LLM query rewriter.
3. **Run hybrid retrieval with pre-filtering:** execute BM25/FTS and dense vector retrieval in parallel with identical ACL and metadata filters pushed down into both queries.
4. **Fuse and deduplicate deterministically:** merge ranked lists with RRF (scale-invariant across BM25 and cosine similarity), collapse near-duplicates by canonical URL/content hash/simhash, and preserve source diversity so one document does not crowd out the top 5.
5. **Apply reranking within a latency budget:** run cross-encoder/rerank only over the top N fused candidates (e.g., 20-50) with a hard timeout that degrades cleanly back to RRF order.
6. **Synthesize with strict source attribution:** separate raw search hits (deterministic UI) from synthesized answer (streaming AI summary), cite inline by source ID, surface conflicts when authoritative sources disagree, and offer clickable original passages.

## Modern patterns
- **Hybrid BM25 + dense + RRF:** avoids dense-only failures on acronyms, identifiers, versions, and exact quotes while avoiding lexical-only failures on paraphrases.
- **Query routing / skipping synthesis:** detect navigational or exact-ID queries and return instant hits without paying LLM latency or risking hallucinated summaries.
- **Freshness-aware time decay:** apply gentle recency boosts only for time-sensitive queries (e.g., "latest", changelog, incident status) so timeless reference docs are not buried by newer trivial posts.
- **Graceful zero-result fallback:** distinguish "no authorized matches" from "index unavailable"; suggest relaxed filters without silently dropping tenant ACL constraints.

## Top failure modes & anti-patterns
- Linearly summing raw BM25 scores and cosine similarities without normalization or RRF, letting one retriever dominate arbitrarily.
- Applying an LLM query rewriter synchronously to every keystroke or exact-match query, wrecking TTFT and mutating product IDs/error codes.
- Ignoring near-duplicates so 8 copies of the same mirrored doc fill all context slots.
- Letting SEO spam or low-trust web snippets override primary authoritative docs during synthesis.
- Caching search results globally without including `tenant_id` and `acl_hash` in the cache key.

## Expected outputs
Search architecture, index/ranking config, query-routing rules, citation/synthesis contract, freshness policy, and relevance evaluation report.

## Verification checks & acceptance gates
- [ ] Exact-ID/code queries rank the exact target in top 3 (verifies BM25 branch works).
- [ ] Paraphrased semantic queries rank relevant target in top 5 (verifies dense branch works).
- [ ] ACL/tenant filters are verified identical across BM25, dense, rerank, and cache keys.
- [ ] Reranker timeout test confirms clean fallback to RRF ranking within latency SLO.
- [ ] Relevance benchmark records `nDCG@10`, `MRR`, zero-result rate, and p95 search latency before and after ranking changes.
- [ ] Conflicting-source fixture causes the synthesis to present both positions with separate citations rather than flattening them.

## Handoffs and collaboration
Coordinate with: `rag-engineer` (parsing, chunking & citation grounding), `ai-security-guardrails` (ACL isolation, SSRF protection for web fetchers & prompt-injection defense), `ai-inference-optimizer` (search/rerank latency & caching), `ai-evaluation-engineer` (ranking & synthesis evals), and `product-experience-engineer` (search facets, citations & zero-result UX).
