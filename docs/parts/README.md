# Can this branch order the substitute?

A counter rep has a backorder. A catalog mentions another part, but a sale needs four
independent checks. Who supports the replacement? Does it fit the exact equipment model?
Can this branch buy that part from this supplier? Did the supplier report any stock on
the requested date?

The original Graph chat remains the default. The two optional **Parts** modes use the same
local PDFs and evidence rules. Everything in this exercise is fictional. No model keys,
live inventory, customer records or ordering integrations are involved.

## Try the example in the regular app

Start the normal app from the repository root with
`python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000`.
On this Windows checkout, use the two environment lines below and replace
`python` with `py -3.13`. The regular app reads the ignored local .env.
Its original standard chat can use the configured providers. The parts checks
run locally without provider calls.

Select **Parts / Graph + hybrid**. On an empty workspace, **Load example PDFs**
imports the five fictional records including the release. With existing documents,
**Use example** only fills the question. Send it, expand **View relationships**
and follow the first citation to page 2, line 02. The password-protected Fly
showcase preloads the same five records and disables uploads. It requires both
server-side sign-in settings before startup. For the before/after upload story,
use the isolated launcher below.

## Run the 90-second demo

Run this from the repository root with the project and its dev dependencies installed.

```sh
python -m bench.parts.demo
```

On the original Windows checkout, the old virtual environment points at a missing
Anaconda interpreter. Its packages still work with the installed Python 3.13 and
system ReportLab. Run the following lines in a new PowerShell session from the project root.

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "$PWD;$PWD\.venv\Lib\site-packages"
py -3.13 -m bench.parts.demo
```

For a clean installation, use Python 3.11+ and `python -m pip install -e ".[dev]"`
in a new virtual environment. Do not overwrite an existing environment.
The demo binds to [localhost](http://127.0.0.1:8017). Use `--port 8020` if needed.
It creates a temporary workspace, sends four prerequisite PDFs through the normal
upload API and leaves the bulletin outside the index. The temporary records disappear
when the launcher exits. Standard chat remains selected on load. The demo launcher
disables live model calls, so switch to a Parts mode before sending. The generated
PDF files remain under `.graph-local/pdfs/demo/`.

1. **Start with the gap.** Select **Parts / Graph + hybrid**, click **Use example**
   and send. The CEDAR branch needs a replacement for SKYVALE SV-170 on a FAN-72
   as of July 14, 2026. Open the first citation. A supplier catalog lists SV-170R,
   but the manufacturer's release is missing. The desk refuses to recommend a purchase.
2. **Add one document.** Click **Upload PDFs** and choose
   `2-upload/SKYVALE-SB-r1.pdf`. Inspect the two new assertions and the undated row.
   Line 01 is for SV-17O with a letter O. The requested SV-170 ends with zero.
   Page 2, line 02 is the relevant release. The distributor is NORTHWAY and the
   stated issuer is SKYVALE.
3. **Run the same check.** The change panel identifies the new source.
   Expand **View relationships**. SV-170R replaces the old part and fits FAN-72.
   The purchasing sheet authorizes NORTHWAY for CEDAR and the snapshot reports
   eight units. Click a citation, then **Open source** and **Provenance** to
   verify the page text, interval, issuer and original PDF hash.
4. **Test the boundary.** Upload the same PDF again. No new relationships appear.
   Upload `3-revise/SKYVALE-SB-r2.pdf` and rerun. The explicit withdrawal is
   effective on July 14 and blocks the route, despite stock and purchasing approval.

![The original chat with the change explanation and directed evidence links](graph.png)

**Interview framing.** “A catalog hit gave the rep a lead. The new bulletin provides one
missing fact, and three other documents determine whether a purchase is supported.
Here is the exact row that changed the answer. Now watch the decision reverse when
I add a withdrawal.” Both modes can answer this tiny complete pack. The
[matched comparison](EVALUATION.md) shows where the two modes differ on larger packs.
**Parts / Compare hybrid** is an experimental benchmark control. It can miss a
conflicting page and show a false approval, even when every displayed citation is valid.

## Architecture and limits

* **Boundary.** Normal chat still uses the existing agent, original index and optional
  live reranking. The opt-in parts check uses the same `/chat` and `/chat/stream` endpoints,
  citation cards and audit drawer. Pass `mode=parts_graph` or `mode=parts_hybrid` in
  the JSON request. Omitting mode preserves standard chat. No automatic promotion.
* **Intake.** The Ingest tab in Admin posts PDF bytes as `application/pdf` to
  `POST /parts/uploads`. The first-class identity is SHA-256 of the bytes. SQLite
  stores those bytes, page text, source metadata, assertions and review rows together.
  A repeat hash is a no-op even under concurrent uploads. Multiple byte sequences
  for a live revision require review. `GET /parts/uploads/{hash}?page=2` opens the
  immutable page behind an old citation. Uploaded files are never executed or served.
* **Storage.** The ordinary app uses `data/part-evidence/desk.sqlite`, overridable
  with `GRAPH_PARTS_DIR`. It does not add uploads to the old manifest, BM25 file,
  LanceDB, wiki, or ERP tables. Indexed adjacency in SQLite is sufficient for this
  small workload. The in-memory page index rebuilds lazily after a new hash. This
  approach trades simplicity for cold-start latency and dense-matrix memory use.
* **Scope.** `parts/v1` keys parts and equipment by manufacturer and full ID.
  The query parser uses labelled fields, plus an explicit ISO date. Identifiers
  use uppercase letters, digits and internal separators. No fuzzy merging or inferred
  dates. A specific seller can be requested with `from supplier NORTHWAY`.
  Direct fit and stock lookups skip traversal. Ambiguous requests need clarification.
* **Decision.** Only an active direct replacement can start a route. The same
  part must pass every subsequent check. Dates are inclusive and the literal
  `OPEN` denotes an unbounded end. A stock snapshot applies for exactly one day.
  Disagreement, gaps and unclear extraction trigger review. Explicit prohibitions
  or zero units block the recorded route. No inventory reservation is made.

| Relationship | Directed endpoints | Required scope and declared authority |
| --- | --- | --- |
| `replaces` | New part → original part | Manufacturer release, optionally distributed by a supplier |
| `fits` | Part → equipment model | Same manufacturer, exact model |
| `approved_for` | Supplier → branch | Exact part, purchasing office |
| `stock` | Supplier → part | Branch, unit count, matching supplier issuer, snapshot day |

An explicit superseding edition retires a full prior edition from its effective date.
The lineage includes manufacturer, document ID, issuing organization and relationship
type. Upload order never defines precedence. Old versions remain available for historical
questions. A negative row is preserved as a denial. The engine does not infer that
A replaces C because A replaces B and B replaces C.

## Supported input contract

This is a controlled, local demonstration for trusted **fictional** records.
The reader relies on the printed issuer and cannot authenticate signatures. Do not use it for actual
equipment or procurement decisions. Do not upload employer or customer materials.
The normal app has no authentication. Keep it on loopback.

The reader accepts text-layer PDF schedules up to 5 MiB, 32 pages and 80,000 extracted
characters per page. Use one unambiguous header per page with the same metadata on
every page. Here is an independent example of the printed text for a new release.

```text
FICTIONAL / TRAINING ONLY
Supplier service bulletin
Document HARBOR-S7    Revision 1    Supersedes NONE
Manufacturer HARBOR    Issuer HARBOR    Effective 2026-10-01
Distributed by LAKE
Line Original Replacement Status From Through
01 XR-101 XR-101A YES 2026-10-01 OPEN
END OF SCHEDULE
```

Columns are matched by name and may be reordered. Use unique printed line numbers
within each page. Table cells cannot wrap or contain embedded spaces. The controlled
notice form uses a complete sentence instead.

| Printed heading | Printed columns or example |
| --- | --- |
| Manufacturer service bulletin / Supplier service bulletin | Line Original Replacement Status From Through |
| Field service notice | Line Notice, e.g. `01 XR-101A replaces XR-101 from 2026-10-01 through OPEN.` |
| Equipment compatibility | Line Part Model Status From Through |
| Branch purchasing policy | Line Supplier Part Branch Status From Through |
| Availability snapshot | Line Supplier Part Branch Units AsOf |
| Supplier cross reference | Line Original Candidate Model Branch, reference only |

Only explicit YES and NO decisions are accepted. Unsupported formats, scans, serial
conditions and missing dates are review cases. Password-protected, oversized and
invalid PDF uploads are rejected. This version has no OCR, general natural-language fact extraction,
issuer authentication, operator override, multi-tenant access control or automated purchasing. Inspect flagged entries in the Ingest drawer.

## Design references

The fictional documents borrow the distinction between cross-references and application
checks from [Resideo's cross-reference guide, page 2](https://customer.resideo.com/resources/Techlit/TechLitDocuments/67-0000s/67-7518.pdf#page=2).
The separate model, substitution, availability and ordering checks reflect the categories
on [Daikin's parts resource page](https://daikincomfort.com/resource-center/parts-supplies).
Printed literature numbers, supersession and parts tables are common patterns in
[Trane's service guide, page 8](https://support.trane.com/hc/en-us/article_attachments/17960290164365#page=8).
All identifiers, records, wording and purchasing rules here are invented. No manufacturer
documents are bundled or ingested.
