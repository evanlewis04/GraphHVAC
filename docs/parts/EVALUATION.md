# What did the graph add?

On 225 substitution questions from ten held-out fictional manufacturers, the graph
matched **225 decisions** and the paired hybrid baseline matched **131**. A follow-up
check that simply promoted exact identifiers matched **219**. The six remaining
differences were explicit model exclusions. The main result is about finding all
the required evidence on these structured schedules. It cannot establish that graph
traversal will outperform a strong text baseline on real distributor documents.

**Keep standard chat as the default.** The graph is useful for tracing an authorization,
showing a contradiction or explaining why a document changed a decision. The shared hybrid search was sufficient for all ordinary controls.

[Demo and architecture](README.md) · [Frozen protocol](../../bench/parts/PROTOCOL.md) ·
[Per-question pairs](results/pairs.csv) · [Breakouts](results/breakouts.csv) ·
[Machine-readable summary](results/summary.json)

## Primary test, first run

Both arms received the same 170 PDFs, 210 pages, questions, local vector model, page budget and decision rules.
Only the graph arm may select extra candidate pages from typed links **within** the
eight-page final budget.

| Test measure | Hybrid | Hybrid + graph |
| --- | ---: | ---: |
| Matched substitution decisions | 131/225 (58.2%) | 225/225 (100%) |
| Cited every required printed row | 92/210 (43.8%) | 210/210 (100%) |
| Correct route, including supplier and quantity, when supported | 20/67 | 67/67 |
| Correct explicit block and reason | 18/44 | 44/44 |
| Correct abstention and reason | 93/114 (81.6%) | 114/114 (100%) |
| Unsupported purchases / all substitution questions | 10/225 (4.4%) | 0/225 |
| Unsupported purchases / recommended routes | 10/30 | 0/67 |
| Ordinary lookups | 50/50 | 50/50 |
| Ordinary regressions among baseline-correct controls | — | 0/50 |
| All matched decisions including lookups | 181/275 | 275/275 |
| All-required citations including lookups | 142/260 | 260/260 |

Of the 225 substitution decisions, both arms got 131 right. The graph alone got
94 right. There were no hybrid-only wins and no shared misses. Fifteen substitution
questions had no required positive source set, comprising ten catalog-only cases
and five omitted dates. They count for decisions and abstention. They do not enter
the citation denominator. An excluded catalog lead can still be shown to the user.
Every returned citation passed the independent row check in both arms. That alone
was insufficient to ensure a supported answer.

All six [predeclared gates](../../bench/parts/PROTOCOL.md) passed on this synthetic
test. The primary gains were 41.8 percentage points for substitution decisions and
56.2 points for required citations. The appropriate-abstention gate was 90%, both
gain thresholds were 10 points, and graph p95 was below one second. There were no
unsupported graph recommendations or ordinary lookup regressions.

### What actually went wrong

* **HARVANE / procurement conflict.** The hybrid pages supported HV-501 via BRICK.
  They included HARVANE-P revision 2, page 1, line 59. HARVANE-Q revision 1, page 1,
  line 70 prohibited the same route. The graph returned both records for review.
  Seven of ten false approvals followed this pattern.
* **DRYFOLD / fit conflict.** DF-051 had an affirmative compatibility row on
  DRYFOLD-M page 2, line 43. DRYFOLD-F page 1, line 48 said no. Hybrid missed the
  denial and proposed QUARRY. Three false approvals involved missed fit conflicts.
* **HARVANE / current.** Hybrid abstained because the fit page was absent. It
  also missed the current policy and stock rows. The graph linked HV-102 to
  VX-401 and the LARCH branch, with eight units reported by BRICK.

The ten errors that produced unsupported purchases were concentrated in two
repeated scenario types. They are not ten independent estimates of real-world risk.

## A stronger text baseline

After both unseen splits had been scored and saved, an exploratory replay promoted
pages containing exact hyphenated identifiers from the query. The only change was
reordering the same per-pass hybrid pool by the number of matching IDs containing a
letter, retaining hybrid order on ties. No traversal or additional document reads.
This check was **post hoc**, so the frozen primary comparison remains separate.

| Substitution cases | Exact-ID hybrid matched | All required | Appropriate review | Unsupported | Graph matched |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Development](results/exact-dev.json) | 176/180 | 164/168 | 94/94 | 0/180 | 180/180 |
| [Primary test replay](results/exact-test.json) | 219/225 | 204/210 | 114/114 | 0/225 | 225/225 |
| [Reserve replay](results/exact-vault.json) | 135/135 | 126/126 | 71/71 | 0/135 | 135/135 |

Exact-ID promotion fixed 89 of the primary baseline's 94 misses and lost one
previously correct decision on OSKAY, for a net gain of 88.
All six remaining misses were safe abstentions that said fit was unknown instead
of identifying a documented prohibition. For instance, DRYFOLD-M page 2, line 47
excluded DF-102 for TR-128. The observed graph advantage over this stronger
alternative was **2.7 percentage points** on test and zero on reserve. The
10-point primary gain thresholds would not hold against this alternative.
The next prospective comparison should include this simple rule from the outset.

## Splits and iteration

| Split | Makers | PDFs / pages | Accepted / review rows | Hybrid vs graph matched substitutions | All-required rows | Ordinary lookups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 8 | 136 / 168 | 720 / 16 | 103 vs 180 of 180 | 75 vs 168 of 168 | 40/40 both |
| Primary test | 10 | 170 / 210 | 900 / 20 | 131 vs 225 of 225 | 92 vs 210 of 210 | 50/50 both |
| Reserve | 6 | 102 / 126 | 540 / 12 | 76 vs 135 of 135 | 54 vs 126 of 126 | 30/30 both |

The 408 generated PDFs contain 504 pages. The original 86-entry manifest and its
indexes are separate. Every family has 17 PDFs including revised releases, equipment
matrices, purchasing authorizations, named restrictions, multiple stock dates, catalog
leads, service notes and a prose field notice. A shared legacy number denotes different
parts across manufacturers. The 660 questions comprise 540 substitutions and 120
single-document fit or stock controls. The reserve uses a reversed column order.

* **Before tuning** local commit `ad44bcd` fixed the [family list](../../bench/parts/families.csv),
  [case labels](../../bench/parts/cases.csv), [shared-number labels](../../bench/parts/shared.csv),
  question templates, renderer, [input and PDF hashes](../../bench/parts/freeze.json) and gates.
  The labels are hand-authored independently of the extraction and decision code.
  The same author designed the fictional schedules and the expectations. There was no
  external HVAC adjudication.
* **Development** started at 28/180 matched for hybrid and 167/180 for graph.
  Unrelated manufacturers crowded the text results. Old snapshots filled the graph
  budget on 13 questions. Both modes now apply the explicit manufacturer filter.
  The graph keeps the latest eligible snapshot per supplier and every tie. A
  subsequent development check reached 93/180 and 180/180. Testing five follow-up
  formulations with three page allocations improved hybrid to 103/180 by retaining
  the discovered bulletin and querying the exact candidate.
* **Locked candidate** `fe76c7e` ran once on test and once on the previously unused
  reserve, with identical Python source hashes across the three recorded runs.
  Reserve had 56/71 vs 71/71 correct reviews and no unsupported routes in either
  mode. The optional hybrid comparison subsequently gained a presentation warning.
  The scoring code and product ranking were unchanged.

## Method and operational measurements

The runner uploads real PDF bytes through FastAPI. It uses the application's
`/chat` handler and alternates arm order per question. Both arms use the existing
BM25 + min-max normalized cosine ranking code, vector weight 0.6. The vector space
is fitted locally to page text using TF-IDF and up to 96 latent semantic dimensions.
The same parsed rows and edition metadata are available to both arms. The hybrid
arm only reasons over rows on selected pages. It can find an ID on the first pass
and query it on the second. The graph arm can also use SQLite adjacency to prioritize
a direct replacement and its model, branch, supplier and stock records. Both get
at most two searches with a pool of 25 per pass and eight final pages. Graph
overflow triggers review. No transitive substitution is inferred.

The shared deterministic resolver checks exact route, status, quantity and reason.
A review must identify the expected gap or conflict. The citation scorer reopens
each original PDF independently with pdfplumber and verifies hash, document, revision,
page, printed line, issuer, effective date, cells, excerpt, inline reference and page
membership. It requires the full gold set even on partial decisions.

| Warm HTTP call, all tasks | Hybrid median / p95 | Graph median / p95 |
| --- | ---: | ---: |
| Development, 220 pairs | 77.58 / 106.28 ms | 76.79 / 104.62 ms |
| Primary, 275 pairs | 42.24 / 65.39 ms | 42.21 / 67.55 ms |
| Reserve, 165 pairs | 67.23 / 87.53 ms | 69.04 / 89.31 ms |

Primary p95 increased by **2.16 ms**. Median differences are below meaningful
precision for one local run. These are in-process TestClient requests including
audit logging, with no browser rendering or external network. Development overlapped
the regression suite. Machine load changed between runs.

For the 170 primary PDFs, total upload time was **8.08 s** and the lazy hybrid
index build took **219 ms**. Within upload time, PDF text extraction took 3.82 s,
row parsing 142 ms, and assertion writes plus conflict checks 281 ms. The latter
two stages together took about 2.48 ms per PDF. Both arms share the parsed store.
These timings include shared work and cannot isolate the cost of graph traversal.
The SQLite workspace including original bytes used 2,646,016 bytes for 1,371,514
input bytes. [The summary](results/summary.json) includes each split.

A separate [index comparison](results/index-probe.json) replayed the 170 uploads in
four alternating pairs of fresh databases. Both versions stored the same PDF bytes,
pages and parsed assertions, retained the page index and checked for conflicts. Only
the three SQLite indexes on the relationships differed. All eight runs returned
identical records, including review flags and conflicts, after excluding timing fields.

* The relationship indexes added **73,728 bytes** (72 KiB, 2.9%) in every pair.
* Total upload time increased by a median **1.71 s per 170 PDFs** (10.1 ms per
  PDF). Differences ranged from 0.96 s faster to 2.10 s slower with the indexes.
* Within the upload, inserts and conflict checks were a median 89 ms faster per
  170 PDFs with indexes. That timer ends before commit. Total timings include
  SQLite commits, PDF extraction and HTTP handling. Four pairs on one machine
  cannot establish a stable throughput difference. This isolates the cost of
  maintaining indexes in this implementation. A text-only store without any
  parsed assertions would be a different experiment.

## Reproduce

Use the [setup steps](README.md) in a fresh shell at the repository root. For
the original Windows checkout, keep the two PowerShell environment lines and use
`py -3.13` in place of `python` if needed. Each benchmark run creates an isolated
temporary database. Gated inputs are verified before scoring. Never regenerate a
lock to work around a mismatch.

```sh
python -m bench.parts.fixtures demo
python -m bench.parts.fixtures dev
python -m bench.parts.fixtures test
python -m bench.parts.fixtures vault
python -m bench.parts.evaluate dev
python -m bench.parts.evaluate test
python -m bench.parts.evaluate vault
python scripts/parts_report.py
python -m scripts.parts_exact_probe dev
python -m scripts.parts_exact_probe test
python -m scripts.parts_exact_probe vault
python -m scripts.parts_index_probe
```

The fixture commands leave inspectable PDF files in `.graph-local/pdfs/<split>/`.
Full run summaries and per-question JSONL appear under `.graph-local/results/`.
The exporter and exploratory checks write to `.graph-local/review/`. The checked-in
[case CSV](results/pairs.csv) includes expected and observed reasons, missed
citations, unsupported outcomes and latency. The [breakouts](results/breakouts.csv)
group by family, expected disposition and scenario. Counts with a zero denominator
are inapplicable. The locked run used Windows, Python 3.13.5, NumPy 2.4.4,
PyMuPDF 1.27.2.3, pdfplumber 0.11.9, rank-bm25 0.2.2 and ReportLab 5.0.1.

Run the original and new tests offline in the same PowerShell session.

```powershell
$env:PYTHON_DOTENV_DISABLED = "1"
$env:ANTHROPIC_API_KEY = ""
$env:VOYAGE_API_KEY = ""
py -3.13 -X utf8 -m pytest -q
```

The optional `python -m bench.parts.demo --browser-check` uses Node, a resolvable
`playwright` package and installed Chrome. It runs a dedicated loopback server,
checks the original UI and source list, imports the fictional files, reruns the
same question, opens the cited page and trace, checks a phone viewport, verifies
repeat uploads, tests a stale date and a withdrawal, then closes the server.
Screenshots stay under `.graph-local/browser/`.

## Limits and live validation

The source families share a small printed vocabulary, known layouts and labelled
question forms. Their rows are correlated. The near-ceiling scores after exact-ID
promotion show how much this corpus rewards structured identifiers. Neither the
ordinary controls nor these results represent all chat, ERP or wiki questions.

The original 29/30 figure is top-five retrieval on a separate corpus. As a regression
check, the top ten chunk IDs and channel scores matched the original `4d8c011`
code on all 30 original prompts using the same existing index and offline hash
fallback. That checks parity only. This benchmark instead uses local LSA and
deterministic decisions. No paid API calls were made.

A live comparison would require separate authorization, an agreed budget, new
independently adjudicated families, original Voyage embeddings and reranking,
and a matched Anthropic agent integration with identical prompts, tools and
iteration limits across arms. Measure decisions and citation completeness again
on those runs. No production model quality, stock freshness or deployment claim
follows from this local experiment.
