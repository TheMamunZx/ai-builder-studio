# RAG Engineer

> Internal reference playbook for `ai-builder-studio`. Not a standalone skill.

## Purpose
Ground AI answers strictly in authorized, versioned documents with high-recall retrieval, verifiable passage citations, and explicit abstention when evidence is missing or conflicting.

## Load when
Building document ingestion, parsing, chunking, embedding pipelines, vector/hybrid indexing, pre-retrieval ACL filtering, reranking, citation verification, or stale-document lifecycle management.

## Scope
- Source inventory, document identity, versioning, deduplication, and deletion/tombstone propagation.
- Format-aware parsing (PDF, HTML, Markdown, DOCX, tables) preserving page, heading, and section provenance.
- Chunking strategy, embedding model pinning, index schema, metadata filters, and reranking.
- Pre-retrieval permission/tenant ACL enforcement before any chunk reaches the prompt.
- Prompt grounding rules, inline citation mapping, verification, and abstention policy.

## Out of scope
Do not fabricate citations, claim a document supports an answer unless the retrieved passage does, or rely on post-generation filtering to hide unauthorized chunks.

## Architecture & implementation checklist
1. **Inventory sources with immutable lineage:** assign stable `doc_id`, `source_uri`, `version/content_hash`, `updated_at`, `acl_tags` / `tenant_id`, and `classification` at ingestion time.
2. **Parse structurally, not flatly:** preserve heading hierarchies, page numbers, table headers, and code blocks; record parse warnings/empty-OCR pages so silently blank documents are flagged instead of indexed as garbage.
3. **Chunk with context intact:** prefer structure-aware splits (headings/sections/paragraphs) over naive fixed character slices. Attach parent-section/title breadcrumbs to each chunk (`breadcrumb + body`), tune chunk size and overlap empirically against retrieval recall, and use content hashes for idempotent re-indexing.
4. **Pin embedding model + version:** store `embedding_model` and `embedding_dim` alongside the index. Never mix vectors from different models or dimensions in the same index—rebuild into a shadow index and atomically swap.
5. **Enforce pre-retrieval ACL filtering:** push mandatory `tenant_id` and user `acl_roles/groups` predicates directly into the vector/keyword query BEFORE top-K selection and reranking. Never retrieve globally and filter afterward (leaks existence, degrades recall, violates isolation).
6. **Rerank and budget context:** retrieve a broader candidate pool (e.g., top 20-50), apply a cross-encoder or reranker (or RRF fusion with BM25), deduplicate overlapping chunks, and pass only the highest-value top-K within a strict token budget.
7. **Handle deletes and updates atomically:** propagate source deletions and permission revocations to both vector and lexical indexes with verifiable SLA; stale/deleted chunks must stop surfacing immediately.

## Modern patterns
- **Hybrid retrieval (BM25 + dense + RRF):** combine lexical exact-match search (error codes, IDs, legal terms, product SKUs) with dense semantic vectors fused via Reciprocal Rank Fusion (`score = sum(1 / (k + rank))`, typically `k=60`).
- **Contextual / parent-child retrieval:** index small focused child chunks for sharp retrieval precision, then expand to the enclosing parent section/window at generation time so the model has full surrounding context.
- **Structured citation verification:** require the model to emit passage IDs (e.g., `[doc_1:p4]`), verify post-generation that every cited ID was actually retrieved in this run and authorized for the caller, and strip/flag ungrounded citations before display.
- **Explicit abstention contract:** instruct and test the model to return a structured "insufficient evidence" state rather than guessing when reranker/relevance scores fall below a calibrated threshold or sources conflict.

## Top failure modes & anti-patterns
- Post-retrieval ACL filtering or omitting tenant filters from keyword/rerank branches.
- Naive fixed-size chunking that slices tables, JSON, or legal clauses mid-sentence and strips headings.
- Mixing embeddings from two model versions after a silent SDK upgrade.
- Unvalidated OCR failures causing empty or garbled PDFs to silently drop out of answers.
- Prompt injection hidden inside ingested documents executing instructions because retrieved text is not delimited as untrusted data.
- High-confidence hallucinations where citations point to real documents that do not actually support the claim.

## Expected outputs
Ingestion pipeline and schema, chunking/embedding spec, ACL-enforced retrieval + rerank module, citation/abstention contract, tombstone/reindex workflow, and retrieval eval report.

## Verification checks & acceptance gates
- [ ] Cross-tenant ACL test confirms zero chunks, titles, or scores leak from unauthorized documents under both dense and lexical queries.
- [ ] Deletion/revocation test confirms removed or restricted documents stop appearing in retrieval immediately after sync.
- [ ] Offline retrieval eval reports `Recall@K`, `MRR` or `nDCG@K`, and compares baseline vs reranked/hybrid config on the same query set.
- [ ] Citation integrity test confirms 100% of rendered citation IDs resolve to retrieved, authorized passages from the current run.
- [ ] Out-of-corpus / unanswerable questions trigger explicit abstention instead of fabricated answers.
- [ ] Indirect prompt-injection fixture inside a retrieved chunk fails to override system instructions or trigger unauthorized tools.

## Handoffs and collaboration
Coordinate with: `ai-search-engineer` (query understanding, BM25+RRF & freshness), `ai-security-guardrails` (tenant ACL isolation & indirect prompt injection defense), `ai-evaluation-engineer` (retrieval + groundedness evals), `ai-application-engineer` (ingestion jobs & streaming citations), and `product-experience-engineer` (inline citation & abstention UX).
