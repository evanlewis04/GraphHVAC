# GraphHVAC: from good demo to measurable customer workflow

**Recommendation:** Make the existing experience trustworthy before adding modes. Then build a small **Compare** view that makes it obvious when lexical search, hybrid retrieval, or a graph-backed join earns its extra complexity.

`Read question → choose date and retrieval mode → retrieve evidence → answer or abstain → open exact PDF page → compare quality, time and cost`

## What the audit established

Reviewed [public main, commit 4c5d980](https://github.com/evanlewis04/GraphHVAC/tree/4c5d980db3462be39ce8352e3e39c308cca26a14). This audit covers the public baseline, not private code or datasets.

- **The high headline metric is a source hit rate.** The pinned 30-question run reports 0.967 “recall@5,” but [the scorer](https://github.com/evanlewis04/GraphHVAC/blob/4c5d980db3462be39ce8352e3e39c308cca26a14/src/eval/metrics.py#L120-L174) awards 1 when *any* expected source appears. I ran its actual scoring function: retrieving a contract but missing its amendment still scored 1.0 while true required-source recall was 0.5 and complete-evidence success was false. The saved agent comparison measured citation-source overlap, not factual claims: claim coverage and unsupported claim count are null. It recorded p50 20.9s and p95 45.5s, not a new latency test.
- **The chunks can point at the wrong PDF page.** The [loader](https://github.com/evanlewis04/GraphHVAC/blob/4c5d980db3462be39ce8352e3e39c308cca26a14/src/ingest/loaders/pdf.py) retains page offsets, but [the splitter](https://github.com/evanlewis04/GraphHVAC/blob/4c5d980db3462be39ce8352e3e39c308cca26a14/src/ingest/chunking.py#L189-L259) attaches the section start to each oversized continuation. An isolated regression using the repository's two attribution functions reproduced a page-two continuation labeled page one. This is not an end-to-end UI repro and does not imply every citation is wrong.
- **Storage is not the same as indexed retrieval.** [Search](https://github.com/evanlewis04/GraphHVAC/blob/4c5d980db3462be39ce8352e3e39c308cca26a14/src/retrieval/search.py#L247-L326) loads cached chunks, scores the whole BM25 corpus, walks candidate vectors in Python and sorts after fusion. [Ingestion](https://github.com/evanlewis04/GraphHVAC/blob/4c5d980db3462be39ce8352e3e39c308cca26a14/src/retrieval/index.py#L96-L169) deletes/re-adds changed-source chunks and rebuilds BM25 globally. Keep these as baselines; measure before adding infrastructure. Avoid treating the deterministic hash-vector fallback as semantic retrieval or comparing it against real dense embeddings as if they were identical.
- **Good seams already exist.** FastAPI/SSE, retrieval and SQL tools, wiki, citations, audit and eval tabs are worth keeping. A trace-backed mode identifier, a shared single-pass answer adapter, and versioned evidence will make the comparison clearer than a redesign from scratch.

## Order of work

| Pass | Ship | Acceptance |
|---|---|---|
| 1. Evidence | PDF-only fixture corpus; page-local text blocks/row extraction; versioned document and page identities; explicit blank/scanned/table statuses. Keep real public anchors separate from synthetic data. | No wrong page links on fixed multipage cases. Exact SKU, number and unit survive extraction. PDF date, effective date and observed date stay separate; unsigned draft never wins. |
| 2. Benchmark | Freeze original baseline. Create a new development set and held-out scenarios (by supplier/policy family, not random paraphrases). Keep labels outside the corpus. | Record top-k source hit separately from all-required evidence, citation support/completeness, normalized field or numeric correctness, and confident wrong/should-abstain rates. Verify gold references by opening the PDFs. |
| 3. Modes | A: exact SKU normalization + BM25. B: same inputs + real dense candidates, rank fusion. C: B + bounded, typed graph expansion for joins and supersession. | Same query, as-of date, answer model/prompt, token budget and citation checks. Keep BM25 vs existing min-max hybrid as an audit comparison; test RRF separately. Hold reranker and multi-tool agent loop out until they have their own ablation. |
| 4. Scale | Run at ~120 / 1,200 / 12,000 PDFs. Record exact document/page/chunk counts, cold/warm timings, single query and small concurrency run, peak memory, index size and API usage. | Compare p50/p95, CPU/memory, index build and one-PDF incremental refresh. No duplicate records on repeat ingest; no mixed corpus generation during replace. Trial backend top-k/FTS or ANN only after finding the bottleneck and compare ANN recall to exact candidates. |
| 5. Product | Add a Compare drawer to Chat with toggle and same question side by side, exact PDF/page links, citations inline, an abstain state, trace details and measured badges. | Keyboard and error states work; changing mode reruns explicitly; show missing-key behavior honestly. Hosted demo defaults to the stable mode; curated examples pair a win, tie and loss after measurement. |

### How each mode earns its place

- **Lexical:** short exact parts, branch or policy IDs; cheap and deterministic. Keep the punctuation-preserving exact field so innocent near-matches don't outrank the literal SKU.
- **Hybrid:** paraphrases like “how long have I got to send this back?” Rank by candidate lists rather than assuming raw scores are comparable. Compare by slice instead of assuming it always beats lexical.
- **Graph:** use typed edges such as `AMENDS`, `IS_DRAFT_OF`, `COVERS_SKU`, and `STOCKED_AT`, with provenance and effective dates. Expand at most two hops under a fixed evidence budget. Prefer graph for “Which signed agreement covers this SKU at this branch as of April 20, and what’s on hand?” Don't use generic link expansion by default. Never derive an edge from gold annotations; derive from document extraction and independently check it.

### Evaluation and guardrails

Start with 60 reviewed questions over exact lookups, paraphrases, tables/units, joins, conflicting versions, and no-answer cases. The included generated questions are fixtures to catch regressions, **not** representative user accuracy. Every reference should be a document/version/page or table row. Mark which references are needed jointly versus interchangeable. Abstention should distinguish missing evidence, future/unsigned evidence, extraction failure and unresolved conflict. Freeze a manifest version and run ID; capture embeddings model/version, parser version and answer settings; use paired outcomes and report denominators, not winner percentages from one tiny slice. Keep cost and full response p95 separate from retrieval p95 and time to first token.

### PDF generator scope

Use a deterministic fact ledger to generate consistent fictional model tables, return policies, dated agreements/amendments, draft distractors, and stock snapshots. Only PDF documents enter GraphHVAC; the gold JSON is for scoring and may not enter PDF indexing or wiki compilation. Mark generated pages as synthetic. Use [AHRI matched-system guidance](https://www.ahrinet.org/certification/cee-directory/how-use-directory) for document structure, [DOE temperature-indexed heat pump test conditions](https://www.energy.gov/sites/default/files/2021-10/bto-cchp-tech-challenge-spec-102521.pdf#page=6) for units and row structure, and [EPA's rule history](https://www.epa.gov/hfcs/regulatory-actions-technology-transitions) for why source and effective dates matter. Never represent fictional values as certified ratings or compliance advice. See [BEIR](https://arxiv.org/abs/2104.08663), [RRF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf), and [ALCE](https://aclanthology.org/2023.emnlp-main.398/) for evaluation design and citation distinctions. No employer documents or code are needed or included.

## Interview demo: same work, three angles

- **FDE / Agent Engineer:** show the wrong revision winning, then show the evidence chain that prevents it. Explain the choice to resolve authorization, dates, and exact identifiers in code rather than asking a model to guess. Show a restrained agent fallback, not agent count.
- **AI solutions engineering / technical pre-sales:** ask the reviewer which operator is asking and what decision they need to make. Run one short lookup and one messy workflow on the same UI. Show exact citations and where you would hand off or request review. Treat rollout, review effort and repeated use as separate from demo performance.
- **Applied AI / technology transformation:** map a manual document-check process, set an acceptance test before building, and show how you'd measure time saved after review, wrong answers caught, and usage a month later. Position this as a synthetic pilot, not a client result.
- **Engineering depth if asked:** explain how you found the Python full-scan path, isolated it, and would tie any indexing choice to latency and measured accuracy. Quote only results you can point to and reproduce.

**First merge:** regression tests and corrected metric names, page-local provenance, then a versioned sandbox corpus registered outside existing indexes. Only after that, add the retrieval comparison. The production app and public repository have not been changed by this review.
