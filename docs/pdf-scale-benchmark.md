# Synthetic PDF throughput baseline

The ingest CLI groups complete sources (128 by default), batches embeddings, and rebuilds BM25 once after LanceDB writes. An update uses a single scoped merge per LanceDB batch: update existing chunk IDs, insert new ones, and delete obsolete IDs for the affected sources while retaining unrelated sources. BM25 reads only IDs and text, and a same-directory file replacement keeps readers from opening a half-written pickle. The payload includes the Lance table version for diagnostics.

**Publication boundary:** LanceDB and BM25 are separate artifacts; this is a single-writer path, not a concurrent dual-store transaction. Build in a staged directory or take readers offline, then start/restart readers on the completed pair. A process killed between stages requires rebuilding the BM25 side before serving. An exception after earlier batches triggers a final lexical rebuild of the committed Lance rows and still fails the ingest. This does not guarantee publication of a complete intended corpus on errors; verify source counts before serving. An empty/unreadable replacement is still skipped rather than inferred to authorize deletion.

## Measured on synthetic lab PDFs

One cloud run, LanceDB 0.42.1, batch size 128. The timed parse stage uses the real loader and page-local chunker. Lance writes use 1,024-dimension placeholder vectors. Scoring is BM25 only, one fixed query and top-1 selection. “Cold” includes pickle deserialization; it does not flush the OS disk cache. No network calls, model inference, vector retrieval, HTTP, or production latency were included. Short clean PDFs with repeated layouts are not representative of a scanned/manual corpus.

| PDFs | Chunks | Parse + chunk | Lance write | BM25 publish | 10-source Lance update | BM25 republish | Warm top-1 p95 (30) | Cold load + top-1 p95 (5) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 120 | 140 | 0.873s | 0.022s | 0.009s | 0.013s | 0.007s | 0.205ms | 0.962ms |
| 1,200 | 1,400 | 1.938s | 0.208s | 0.045s | 0.025s | 0.044s | 1.768ms | 9.038ms |
| 12,000 | 14,000 | 21.223s | 2.694s | 0.718s | 0.150s | 0.817s | 67.147ms | 207.696ms |

The cold p95 is effectively the maximum of five observations; use this to find the next bottleneck, not as an SLO. Lexical rebuild is still corpus-wide; it is now once per ingestion batch sequence rather than once per PDF. Query-time BM25 still scores across the whole corpus. Reasonable next tests include an inverted full-text index, cache warm-up, realistic PDF lengths, and p95 across a query distribution under concurrency.

```sh
python experiments/pdf_lab/generate.py --output /tmp/graphhvac-scale-corpus --scenarios 2000
python -m scripts.benchmark_pdf_scale /tmp/graphhvac-scale-corpus/pdfs
```
