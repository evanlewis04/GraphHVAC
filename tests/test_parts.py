"""End-to-end local parts checks. Independent PDFs, identifiers and evidence assertions."""

from __future__ import annotations

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pymupdf
import pytest
from fastapi.testclient import TestClient


DAY = "2026-04-18"
ASK = (
    "Manufacturer TENFROST part R-1O0 is backordered. Which official substitute fits "
    "model AT-4 and can branch CLIFF buy it from an approved supplier as of 2026-04-18?"
)
PDF = {"Content-Type": "application/pdf"}


def printed(*pages: str) -> bytes:
    """Use another renderer and plain typewritten lines, not the benchmark templates."""
    with pymupdf.open() as pdf:
        for text in pages:
            page = pdf.new_page()
            page.insert_text((32, 40), text, fontname="cour", fontsize=9)
        return pdf.tobytes()


def notice(
    key,
    kind,
    rows,
    *,
    issuer="TENFROST",
    effective="2026-03-01",
    prior="NONE",
    revision=1,
    maker="TENFROST",
    note="",
):
    header = (
        f"FICTIONAL / TRAINING ONLY\n{kind}\n"
        f"Document {key} Revision {revision} Supersedes {prior}\n"
        f"Manufacturer {maker} Issuer {issuer} Effective {effective}\n{note}\n"
    )
    return printed(*(header + sheet + "\nEND OF SCHEDULE" for sheet in rows))


def bulletin(
    original="R-1O0",
    substitute="B-04",
    *,
    key="OEM-93",
    status="YES",
    start="2026-03-01",
    end="OPEN",
    **kw,
):
    first = "Line Replacement Original Status From Through\n01 B-05 R-100 YES 2026-04-10 OPEN"
    second = f"Line Original Replacement Status From Through\n02 {original} {substitute} {status} {start} {end}"
    return notice(key, "Manufacturer service bulletin", [first, second], **kw)


def fit(status="YES", key="MX", part="B-04", **kw):
    return notice(
        key,
        "Equipment compatibility",
        [f"Line Model Part Status From Through\n01 AT-4 {part} {status} 2026-04-01 OPEN"],
        **kw,
    )


def policy(status="YES", key="AUTH", branch="CLIFF", part="B-04", issuer="PURCHASING", **kw):
    return notice(
        key,
        "Branch purchasing policy",
        [
            f"Line Branch Part Supplier Status From Through\n01 {branch} {part} JUNO {status} 2026-04-01 OPEN"
        ],
        issuer=issuer,
        **kw,
    )


def stock(units=6, key="STK", part="B-04", day=DAY):
    return notice(
        key,
        "Availability snapshot",
        [f"Line Supplier Branch Part AsOf Units\n01 JUNO CLIFF {part} {day} {units}"],
        issuer="JUNO",
        effective=day,
    )


@pytest.fixture
def desk(monkeypatch, tmp_path):
    monkeypatch.setenv("GRAPH_PARTS_DIR", str(tmp_path / "desk"))
    monkeypatch.setenv("GRAPH_AUDIT_DB_PATH", str(tmp_path / "trace.sqlite"))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    monkeypatch.setenv("VOYAGE_API_KEY", "")
    from src import config
    from src.api.main import create_app
    from src.ingest import embed
    from src.retrieval import search

    config.load_settings.cache_clear()

    def no_service(*args, **kwargs):
        pytest.fail("Parts mode must never call Voyage or the agent.")

    monkeypatch.setattr(search, "embed_query", no_service)
    monkeypatch.setattr(search, "_rerank_via_voyage", no_service)
    monkeypatch.setattr(embed, "_voyage_embed", no_service)
    monkeypatch.setattr("src.api.chat.run_agent", no_service)
    monkeypatch.setattr("src.api.chat.stream_agent", no_service)
    with TestClient(create_app()) as client:
        yield client
    config.load_settings.cache_clear()


def upload(client, data):
    response = client.post("/parts/uploads", headers=PDF, content=data)
    assert response.status_code == 200, response.text
    return response.json()


def check(client, question=ASK, mode="parts_graph", stream=False):
    result = client.post(
        "/chat/stream" if stream else "/chat", json={"question": question, "mode": mode}
    )
    assert result.status_code == 200
    if stream:
        event = json.loads(result.text.split("data: ")[1])
        assert event["kind"] == "final"
        return event
    return result.json()


def ready(client):
    for data in (bulletin(), fit(), policy(), stock()):
        upload(client, data)


def test_import_rerun_citations_immutable_and_default_isolation(desk, tmp_path):
    assert desk.get("/parts/uploads").json()["documents"] == []
    assert desk.post("/chat/stream", json={"question": ASK}).status_code == 500
    assert desk.post("/chat", json={"mode": "graph_typo", "question": ASK}).status_code == 422
    for data in (fit(), policy(), stock()):
        upload(desk, data)
    catalog = notice(
        "CAT",
        "Supplier cross reference",
        ["Line Original Candidate Model Branch\n01 R-1O0 B-04 AT-4 CLIFF"],
        issuer="JUNO",
    )
    assert upload(desk, catalog)["added"] == 0
    before = check(desk, stream=True)
    assert before["evidence"]["reason"] == "missing_replacement"
    assert before["citations"][0]["record"]["accepted"] is False
    assert before["citations"][0]["source_id"] == "CAT"
    data = bulletin()
    digest = hashlib.sha256(data).hexdigest()
    change = upload(desk, data)
    assert change["added"] == 2 and change["source"]["sha256"] == digest
    assert change["rows"][1]["cells"]["Original"] == "R-1O0"
    assert change["rows"][1]["part"] == "B-04"
    assert upload(desk, data)["state"] == "unchanged"
    assert len(desk.get("/parts/uploads").json()["documents"]) == 5
    out = check(desk, stream=True)
    result = out["evidence"]
    assert (result["status"], result["part"], result["supplier"], result["units"]) == (
        "supported",
        "B-04",
        "JUNO",
        6,
    )
    assert [c["record"]["relation"] for c in out["citations"]] == [
        "replaces",
        "fits",
        "approved_for",
        "stock",
    ]
    assert out["citations"][0]["page_range"] == [2, 2]
    link = out["citations"][0]["record"]["edge"]
    assert link["from"] == {"kind": "part", "manufacturer": "TENFROST", "id": "B-04"}
    assert link["type"] == "replaces" and link["to"]["id"] == "R-1O0"
    for c in out["citations"]:
        rec = c["record"]
        doc = rec["source"]
        page = desk.get(f"/parts/uploads/{doc['sha256']}?page={rec['page']}").json()
        assert rec["excerpt"] in page["content"]
        assert f"[{c['id']}]" in out["answer"]
        assert doc["ontology"] == "parts/v1" and doc["revision"] == 1
    assert (
        desk.get("/audit/" + out["trace_id"]).json()[-1]["payload"]["citations"] == out["citations"]
    )
    assert check(desk, mode="parts_hybrid")["evidence"]["status"] == "supported"
    assert not (tmp_path / "desk" / "retrieval.lancedb").exists()
    # Prove a new document isn't an ID routed to a canned response.
    target = "X-" + uuid4().hex[:7].upper()
    for content in (
        bulletin("NEW-4", target, key="FRESH"),
        fit(key="F-M", part=target),
        policy(key="F-P", part=target),
        stock(13, key="F-S", part=target),
    ):
        upload(desk, content)
    answer = check(desk, ASK.replace("R-1O0", "NEW-4"))["evidence"]
    assert (answer["part"], answer["units"]) == (target, 13)


def test_stale_late_upload_and_as_of_boundary(desk):
    # Newer negative revision first. No resurrection by a later upload of old bytes.
    replacement = bulletin(status="NO", start=DAY, effective=DAY, prior="1", revision=2)
    assert "Supersedes" in upload(desk, replacement)["changes"][0]
    older = bulletin()
    assert "Superseded" in upload(desk, older)["changes"][0]
    for d in (fit(), policy(), stock(day="2026-04-17")):
        upload(desk, d)
    assert check(desk)["evidence"]["reason"] == "replacement_denied"
    prior = check(desk, ASK.replace(DAY, "2026-04-17"))
    assert prior["evidence"]["status"] == "supported"
    assert prior["citations"][0]["record"]["source"]["sha256"] == hashlib.sha256(older).hexdigest()


def test_catalog_cannot_revoke_manufacturer_release(desk):
    ready(desk)
    upload(
        desk,
        notice(
            "OEM-93",
            "Supplier cross reference",
            ["Line Original Candidate Model Branch\n01 R-1O0 B-99 AT-4 CLIFF"],
            issuer="JUNO",
            revision=2,
            prior="1",
            effective=DAY,
        ),
    )
    assert check(desk)["evidence"]["status"] == "supported"


@pytest.mark.parametrize(
    ("extra", "reason"),
    [
        (lambda: bulletin(substitute="B-06", key="CORR"), "replacement_conflict"),
        (lambda: fit("NO", key="OTHER-MX"), "fit_conflict"),
        (lambda: policy("NO", key="OTHER-P"), "policy_conflict"),
        (lambda: stock(0, key="OTHER-I"), "stock_conflict"),
        (lambda: bulletin(status="NO"), "uncertain"),
    ],
)
def test_conflict_cannot_be_resolved_by_document_order(desk, extra, reason):
    ready(desk)
    receipt = upload(desk, extra())
    assert receipt["conflicts"] or receipt["changes"]
    out = check(desk)
    assert out["evidence"]["reason"] == reason
    assert out["evidence"]["status"] == "review"
    assert out["evidence"]["part"] is None
    assert len(out["evidence"]["steps"][-1]["citations"]) >= 2


@pytest.mark.parametrize(
    ("missing", "reason"),
    [
        ("fit", "missing_fit"),
        ("policy", "missing_policy"),
        ("stock", "missing_stock"),
        ("denied", "policy_denied"),
        ("zero", "out_of_stock"),
        ("expired", "missing_replacement"),
    ],
)
def test_partial_sets_and_explicit_denials(desk, missing, reason):
    upload(desk, bulletin(end="2026-04-17" if missing == "expired" else "OPEN"))
    if missing != "fit":
        upload(desk, fit())
    upload(
        desk,
        policy(
            "NO" if missing == "denied" else "YES",
            branch="ELSE" if missing == "policy" else "CLIFF",
        ),
    )
    upload(
        desk, stock(0 if missing == "zero" else 6, day="2026-04-17" if missing == "stock" else DAY)
    )
    out = check(desk)["evidence"]
    assert out["reason"] == reason and out["part"] is None


@pytest.mark.parametrize(
    "data",
    [
        lambda: bulletin(start="TBD"),
        lambda: bulletin(status="MAYBE"),
        lambda: bulletin(note="Applies only if serial starts with Q."),
        lambda: bulletin(original="B-04"),
        lambda: bulletin(start="2026-02-31"),
        lambda: notice(
            "BAD",
            "Manufacturer service bulletin",
            [
                "Line Original Replacement Status From Through\n01 R-1O0 B-04 YES 2026-04-01 OPEN\n"
                "01 R-1O0 B-06 YES 2026-04-01 OPEN"
            ],
        ),
    ],
)
def test_uncertain_extraction_never_authorizes(desk, data):
    receipt = upload(desk, data())
    assert receipt["issues"]
    assert all(not r["accepted"] for r in receipt["issues"])
    assert check(desk)["evidence"]["status"] == "review"


def test_identity_issuer_and_nontransitive_replacement(desk):
    upload(desk, bulletin())
    upload(desk, bulletin("B-04", "Z9", key="NEXT"))
    for d in (fit(part="Z9"), policy(part="Z9"), stock(part="Z9")):
        upload(desk, d)
    assert check(desk)["evidence"]["reason"] == "missing_fit"
    assert check(desk, ASK.replace("R-1O0", "R-100"))["evidence"]["reason"] == "missing_fit"
    assert check(desk, ASK.replace("R-1O0", "B-04"))["evidence"]["part"] == "Z9"
    upload(desk, fit(key="TWIN", issuer="ELSE", maker="ELSE"))
    assert upload(desk, fit(key="FALSE", issuer="JUNO"))["added"] == 0
    assert upload(desk, policy(issuer="JUNO"))["added"] == 0
    assert check(desk)["evidence"]["reason"] == "missing_fit"


@pytest.mark.parametrize(
    "query",
    [
        ASK.replace(" as of " + DAY, ""),
        ASK.replace(DAY, "2026-02-30"),
        ASK.replace("model AT-4", "model AT-4 or model AT-5"),
        ASK.replace("part R-1O0", "part R-1O0 and R-100"),
        ASK.replace("buy it", "buy 100 units"),
        ASK.replace("AT-4", "AT-4 serial 43"),
        ASK.replace("branch CLIFF", "branch TBD"),
    ],
)
def test_no_guessing_on_ambiguous_scope(desk, query):
    assert check(desk, query)["evidence"]["reason"] == "missing_scope"


def test_invalid_pdf_boundaries_and_quarantine(desk):
    assert desk.post("/parts/uploads", content=b"hello").status_code == 415
    for data in (b"bad", b"%PDF-1.7 invalid"):
        assert desk.post("/parts/uploads", headers=PDF, content=data).status_code == 422
    assert (
        desk.post("/parts/uploads", headers=PDF, content=b"x" * (5 * 1024 * 1024 + 1)).status_code
        == 413
    )
    assert upload(desk, printed(""))["issues"][0]["issue"].startswith("No text layer")
    assert desk.get("/parts/uploads/nonexistent?page=1").status_code == 404
    assert desk.get("/parts/uploads/nonexistent?page=0").status_code == 422


def test_concurrent_repeats_are_atomic(desk):
    content = bulletin()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: upload(desk, content), range(4)))
    assert sum(r["added"] for r in results) == 2
    assert len(desk.get("/parts/uploads").json()["documents"]) == 1


def test_budget_overflow_never_hides_a_conflict(desk):
    ready(desk)
    for i in range(6):
        upload(desk, fit(key=f"M-{i}"))
    upload(desk, fit("NO", key="ZZ"))
    decision = check(desk)["evidence"]
    assert decision["reason"] == "budget" and decision["part"] is None
    assert len(decision["retrieval"]["selected_pages"]) == 8


def test_ordinary_lookup_is_identical_and_skips_traversal(desk):
    ready(desk)
    query = "How many units of part B-04 from manufacturer TENFROST were in stock at branch CLIFF from supplier JUNO as of 2026-04-18?"
    baseline = check(desk, query, "parts_hybrid")
    assisted = check(desk, query, "parts_graph")
    assert assisted["evidence"]["units"] == 6
    assert not assisted["evidence"]["retrieval"]["traversed"]
    assert baseline["citations"] == assisted["citations"]
    assert baseline["answer"] == assisted["answer"]


def test_invalid_revision_requires_review_and_cannot_retire_prior(desk):
    ready(desk)
    ambiguous = upload(desk, bulletin(prior="1", revision=2, effective="TBD", status="NO"))
    assert ambiguous["added"] == 0 and ambiguous["issues"]
    assert check(desk)["evidence"]["reason"] == "uncertain"


def test_independent_scorer_rejects_forged_and_incomplete_proof(desk):
    from copy import deepcopy
    from bench.parts.score import independent_lines, score

    pack = {"b": bulletin(), "m": fit(), "p": policy(), "s": stock()}
    for raw in pack.values():
        upload(desk, raw)
    actual = check(desk)
    gold = {
        "status": "supported",
        "reason": "complete",
        "part": "B-04",
        "supplier": "JUNO",
        "units": 6,
        "required": [
            ("OEM-93", 1, 2, "02"),
            ("MX", 1, 1, "01"),
            ("AUTH", 1, 1, "01"),
            ("STK", 1, 1, "01"),
        ],
    }
    truth = independent_lines(pack)
    assert score(gold, actual, truth, 1)["complete"]
    for field in ("sha256", "issuer", "effective", "revision"):
        tampered = deepcopy(actual)
        tampered["citations"][0]["record"]["source"][field] = "altered"
        assert not score(gold, tampered, truth, 1)["complete"]
    incomplete = deepcopy(actual)
    incomplete["citations"].pop()
    assert not score(gold, incomplete, truth, 1)["complete"]
    actual["citations"][1]["record"]["cells"]["Status"] = "NO"
    assert not score(gold, actual, truth, 1)["complete"]
    assert score({**gold, "status": "review"}, actual, truth, 1)["unsupported"]
    assert score({**gold, "supplier": "OTHER"}, actual, truth, 1)["unsupported"]


def test_local_example_only_seeds_an_empty_desk(desk):
    assert desk.post("/parts/example").status_code == 403
    for _ in range(2):
        response = desk.post("/parts/example", headers={"X-Graph-Example": "skyvale"})
        assert len(response.json()["documents"]) == 5


def test_protected_showcase(desk, monkeypatch):
    from secrets import token_hex
    from src.api.main import create_app

    monkeypatch.setenv("GRAPH_PARTS_SHOWCASE", "1")
    monkeypatch.delenv("DEMO_BASIC_AUTH_PASS", raising=False)
    with pytest.raises(RuntimeError, match="authentication"):
        create_app()
    credentials = (token_hex(8), token_hex(16))
    for key, value in zip(("USER", "PASS"), credentials):
        monkeypatch.setenv("DEMO_BASIC_AUTH_" + key, value)
    with TestClient(create_app()) as client:
        for path in ("/", "/parts/uploads", "/parts.js", "/admin/sources"):
            assert client.get(path).status_code == 401
        client.auth = credentials
        assert client.get("/").status_code == 200
        result = client.get("/parts/uploads").json()
        assert result["showcase"] and len(result["documents"]) == 5
        assert client.post("/parts/uploads", content=b"x", headers=PDF).status_code == 403
        assert client.post("/parts/example").status_code == 403
        question = (
            "Manufacturer SKYVALE part SV-170 is backordered. What official substitute "
            "fits model FAN-72 and can branch CEDAR buy it as of 2026-07-14?"
        )
        payload = {"mode": "parts_graph", "question": question}
        answer = client.post("/chat", json=payload).json()
        assert answer["evidence"]["part"] == "SV-170R"
        assert len(answer["citations"]) == 4
        release = answer["citations"][0]["record"]
        assert release["page"] == 2 and release["line"] == "02"
        sha = release["source"]["sha256"]
        assert "SV-170R" in client.get(f"/parts/uploads/{sha}?page=2").json()["content"]
