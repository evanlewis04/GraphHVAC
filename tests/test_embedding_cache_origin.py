"""A credentialed refresh must not reuse the offline placeholder vector."""
from src.ingest import embed
from src.ingest.chunking import Chunk


def test_embedding_cache_key_separates_legacy_offline_and_live(monkeypatch, tmp_path):
    p = tmp_path / "cache.sqlite"
    t = Chunk("x", "catalog", 0, "same page")
    legacy = [-1.0] * embed.EMBED_DIM
    offline, live = [0.0] * embed.EMBED_DIM, [1.0] * embed.EMBED_DIM
    with embed._open_cache(p) as conn:
        embed._cache_put(conn, "voyage-3", embed._sha(t.content), legacy)
    monkeypatch.setattr(embed, "_voyage_available", lambda: False)
    monkeypatch.setattr(embed, "_hash_pseudo_vector", lambda text: offline)
    assert embed.embed_chunks([t], model="voyage-3", cache_path=p) == [offline]
    monkeypatch.setattr(embed, "_voyage_available", lambda: True)
    monkeypatch.setattr(embed, "_voyage_embed", lambda text, model: [live])
    assert embed.embed_chunks([t], model="voyage-3", cache_path=p) == [live]
    monkeypatch.setattr(embed, "_voyage_embed", lambda text, model: [])
    assert embed.embed_chunks([t], model="voyage-3", cache_path=p) == [live]
