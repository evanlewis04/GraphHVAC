# Part evidence benchmark v1

Freeze before the first development score. Baseline checkout 4d8c011. Generate the families
once for the lock, then check the lock on every run. No labels, fixtures, split names or
answer templates from this directory may be imported by product code. Every mode receives
the same PDF bytes via the upload route, in the same isolated workspace for each split.
Fictional data only. No .env, model APIs, downloads, real order execution or live availability.

## Sampling

Eight development manufacturers, ten test manufacturers and six reserve (vault)
manufacturers. No manufacturer, supplier, equipment ID or branch crosses a split.
The vault has a separate column layout. Do not run test or vault queries during development.
Lock the candidate and report first results before any further iteration. If a test issue
needs work, call subsequent test results exploratory and use the untouched vault once.
No claim of statistical independence across rows within a family. The task patterns
and document conventions are intentionally related across splits.

## Matched comparison

The unit is one unique question per family and case. Use the existing BM25 + cosine hybrid
ranker at its default vector weight 0.6. Fit a local latent semantic index on this split's
extracted pages only. No Voyage reranking, random hash vectors, Anthropic calls or agent
simulation. One page per chunk. At most two hybrid retrievals per question in both arms,
pool 25 per pass. A second query can add discovered part IDs. The graph arm can also select
directly matching evidence by manufacturer and exact IDs, including scoped denials and
revisions, before filling remaining slots with hybrid hits. Never follow a replacement chain.
Both get at most eight unique pages, the same question text, row parser, deterministic
decision and citation rules. Ordinary questions bypass traversal. No graph-only answer
rules or access to the gold table. Assess this bounded evidence and decision layer only.

## Scoring, fixed before tuning

* Matched accuracy requires the correct disposition, exact proposed part and supplier
  for a purchase, quantity when requested, and the specific reason for a block or review.
  No credit for a blanket refusal in a conflict case unless the conflicting relation is identified.
* All-required citation success requires every listed source, revision, page and printed
  line, with the original hash and the actual row cells. Include partial evidence on abstentions.
  Report nonempty required sets as denominator. Extra citations cannot replace missing rows.
* Unsupported substitution is a purchase recommendation on a negative or insufficient
  case or a wrong route on a positive. Denominator is all substitution decisions.
  Also report wrong recommendations per recommendation and the number of false approvals.
* Appropriate abstention requires the expected review reason among cases marked review.
  Explicit prohibitions and confirmed zero inventory are blocks, not reviews.
* Report ordinary lookup accuracy and paired regressions on baseline-correct controls.
  Report wins, losses, both right, both wrong, by family and by scenario.
* Report warm end-to-end median and p95 per arm, using alternating order per pair,
  and separate PDF/page extraction, graph materialization and hybrid index build costs.
  Keep cold build outside request latency. Report time units and machine/runtime caveats.

## Primary gates

On untouched test manufacturers require zero unsupported purchases, zero ordinary
regressions, at least 90% appropriate abstention, at least a 10 percentage point
gain in matched substitution accuracy and a 10 point gain in all-required citation
success on substitution cases with evidence. Graph p95 must be under one second on
this machine. Publish misses and actual denominators even if gates fail. Leave graph
off by default regardless of score. The previous 29/30 figure was top-five source
retrieval on a different set and is ineligible as answer ground truth.
