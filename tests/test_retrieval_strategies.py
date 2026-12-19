from src.retrieval.strategies import rank_comparison


def test_exact_identifier_and_explicit_graph_join():
    chunks = {
        "a": {"source_id": "M-0001-AMD", "metadata_json": "{}",
              "content": "Signed 2026-05-20\nAmends executed agreement M-0001-AGR. MER-0001-080A"},
        "b": {"source_id": "M-0001-AGR", "metadata_json": '{"doc_date":"2026-04-01"}',
              "content": "Executed supplier agreement."},
        "d": {"source_id": "M-0001-DRF", "metadata_json": "{}",
              "content": "Draft only\nDraft dated 2026-06-10\nMER-0001-080A"},
        "z": {"source_id": "M-0002-AGR", "metadata_json": "{}",
              "content": "MER-0002-080A"},
    }
    scores = {"z": 30.0, "a": 2.0, "d": 1.0}
    def run(strategy, cutoff=None):
        return rank_comparison("MER-0001-080A",chunks,set(chunks),scores,strategy,cutoff,5)
    assert run("lexical")[0] == ["a", "d"]
    ids, _, meta = run("graph")
    assert ids == ["a", "b"]
    assert meta["b"] == {"graph_relation": "AMENDS", "graph_seed_source_id": "M-0001-AMD"}
    assert "a" not in run("graph", "2026-05-01")[0]


def test_published_generation_survives_unpublished_write_and_refreshes(tmp_path):
    from src.ingest.chunking import Chunk
    from src.retrieval.index import index_chunks, publish_bm25
    from src.retrieval.search import comparison_snapshot, retrieve

    db = tmp_path / "lance"
    lexical = tmp_path / "bm25.pkl"
    paths = {"lancedb_path": db, "bm25_path": lexical}
    def write(chunk_id, sku, *, publish):
        index_chunks([Chunk(chunk_id, "source", 0, sku)],
                     [[0.0] * 1024], rebuild_bm25=publish, **paths)
    write("old", "MER-0001-080A", publish=True)
    first = comparison_snapshot(**paths)
    write("new", "MER-0002-080A", publish=False)
    assert comparison_snapshot(**paths).generation == first.generation
    assert "old" in comparison_snapshot(**paths).chunks
    publish_bm25(**paths)
    fresh = comparison_snapshot(**paths)
    assert fresh.generation != first.generation
    assert retrieve("MER-0002-080A", strategy="lexical", **paths)[0].chunk_id == "new"
    assert retrieve("MER-0001-080A", strategy="graph", snapshot=first)[0].chunk_id == "old"
