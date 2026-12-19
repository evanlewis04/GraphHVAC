# GraphHVAC synthetic PDF lab

All documents, companies, and commercial terms are fictional. No employer documents, vendor exports, or private data were used. PDFs are the only corpus files; gold.json is evaluation metadata and must stay out of retrieval.

```sh
python -m pip install -r requirements.txt
python generate.py --output my-fixtures --seed 42 --scenarios 2
python verify.py my-fixtures
```

The verifier uses Poppler's pdftotext, available separately from Python dependencies. Python 3.9+ is recommended. Every scenario emits six PDFs: a multipage exact-SKU catalog with a near-identical distractor and inventory table, warehouse snapshot, executed agreement, prospective amendment, later unexecuted draft, and SOP with an abstention rule. Each manifest contains page-addressable evidence, gold answers, stable document IDs, file digests, and six typed cases. Scenarios vary amounts and quantities but share structure: splitting seeds alone does not make an independent blind benchmark. Test customer-style queries and separately authored layouts before making production claims. Use 200 scenarios for a 1,200-PDF ingestion smoke run, not a quality benchmark.

The sample catalog is text-native and uses adjacent tables and page-specific facts. This first version does not test scanned/OCR, column-order, rotated pages, or malformed PDFs. Do not mistake coherent fixture values or retrieval success for evidence of regulatory accuracy.

## Ingest the lab into GraphHVAC without touching the normal index

From the GraphHVAC root, using a dedicated sandbox directory and a checkout
without a production .env (dotenv can override shell variables):

```sh
python experiments/pdf_lab/generate.py --output /tmp/hvac-fixtures --seed 42 --scenarios 2
python scripts/make_pdf_lab_manifest.py /tmp/hvac-fixtures/pdfs > /tmp/hvac-fixtures/manifest.json
GRAPH_DATA_DIR=/tmp/hvac-index python scripts/ingest.py \
  --manifest /tmp/hvac-fixtures/manifest.json --sources-root /tmp/hvac-fixtures/pdfs
```

The adapter derives source IDs from filenames, never from gold answers, and
lists only regular PDFs. Rebuild existing PDF indexes in a new data directory
to compare citation behavior; this change does not rewrite any existing data.

## Run Compare and score it

For a fresh disposable clone and generated fixture only, with the same index
directory as ingestion:

```sh
GRAPH_DATA_DIR=/tmp/hvac-index GRAPH_COMPARE_PDF_ROOT=/tmp/hvac-fixtures/pdfs \
  python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and select **Compare**. On Windows PowerShell,
set `$env:GRAPH_DATA_DIR` and `$env:GRAPH_COMPARE_PDF_ROOT` to your lab
directories before invoking Python, and make a fresh process when switching
corpora. Do not point the PDF preview root at private or operational files.
Only exact matching PDF bytes from the declared synthetic directory are served;
the preview refuses a file changed since ingestion. Existing indexes must be
rebuilt once to supply the new PDF fingerprints and publication metadata.

```sh
python -m experiments.pdf_lab.evaluate /tmp/hvac-fixtures/gold.json \
  --index-dir /tmp/hvac-index --output /tmp/hvac-generated
python -m experiments.pdf_lab.evaluate /tmp/hvac-fixtures/gold.json \
  --index-dir /tmp/hvac-index --stress-fold experiments/pdf_lab/stress_questions_seed42.json \
  --output /tmp/hvac-stress
```

The stress questions match the seed-42 two-scenario fixture. Each run writes
reproducible scoring details as JSON and CSV; runtime timings vary. Compare
shows the checked-in stress results as a labeled reference, not a score for
whichever corpus happens to be active.
