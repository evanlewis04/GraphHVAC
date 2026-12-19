# GraphHVAC: safer quote decisions, not another chatbot

**The job:** A branch employee needs to answer a contractor without guessing about compatibility, stock, price, or delivery. GraphHVAC brings the evidence together and shows what still needs a human. The example and terms are synthetic, not a customer deployment.

## Why this workflow?

An order question can sound simple while depending on three different records:
the stock snapshot, the signed agreement, and an amendment that may not be
effective yet. The Desk exposes those checks in one place and leaves the
commercial decision to a person. This is a portfolio prototype, not evidence
of a customer deployment.

## 75-second walkthrough

1. **0–15s: Start with a decision.** Three units of MER-0001-080A at Branch 0001 North. Open **Ready to review**, not the architecture diagram.
2. **15–35s: Show why it can help.** The stock snapshot covers nine units: 14 on hand minus five allocated. Open the agreement and signed amendment. Unit price moves from $823 to $711 effective June 1; net 22 stays. The draft is not authority.
3. **35–55s: Show where it refuses to fill gaps.** Click **Missing stock evidence**: the older date still has the original terms, but no eligible stock record. Click **Similar part, different terms**: the different suffix has stock but no signed price to borrow. There is no automatic order or delivery promise.
4. **55–75s: Show the measurable tradeoff and what's next.** In Compare, hybrid found every required page for four of five stress questions, keyword for three. Graph did not beat hybrid. A branch pilot would measure review-inclusive time, errors, and unaided repeat use.

## What the evidence supports

At top 5, all three modes retrieved all required pages for 8/10 answerable generated questions. On separately written stress questions against the same PDFs, lexical retrieved all required pages for 3/5 answerable cases, hybrid and graph for 4/5 each. Graph showed no incremental lift. The appendix and multi-document arithmetic misses are actionable. This measures retrieval, not answer correctness, citation entailment, or actual abstention. The synthetic 12,000-PDF exercise tested scaling mechanics; the retrieval regression tests are not proof of customer results or production readiness.

For pre-sales emphasize discovery and the evidence walkthrough. For Applied AI/FDE emphasize the tricky handoff, evaluation and customer feedback. For engineering emphasize ingestion, evidence provenance and safe failure.

## Proposed first pilot

One branch, ten business days, 2–3 quote-desk staff, 20 approved historical or redacted cases. Mix model lookup, stock, signed terms and missing evidence. A branch lead validates decisions and sources independently. Use a read-only sidecar; no ERP writes, customer emails, or automatic quotes.

Compare human-only with assisted review on matched cases and vary presentation order. Measure time to approved decision including evidence review; track accuracy, unsupported promises, escalations, and reviewer corrections separately. Proposed progression gates: no unsupported delivery or compatibility promises in the pilot, no drop in decision accuracy, and at least 20% lower median review-inclusive handling time. Pause on any critical error and add a regression. Report actual counts as directional, then check whether staff still use it unaided after 30 days. No pilot results are claimed.


## One command to open the demo

From a clean checkout, install dependencies with
`python -m pip install -e . -r experiments/pdf_lab/requirements.txt`, then run
`python -m scripts.run_decision_demo`. Open the localhost address it prints.
This regenerates a disposable corpus and requires no API key. The guided desk
uses checked rules on the synthetic PDF format, not general AI reasoning.
