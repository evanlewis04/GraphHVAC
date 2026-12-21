"""One SQLite transaction per immutable PDF. Relations are indexed by exact typed keys."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from src.config import load_settings

from .extract import extract, is_date, read_pdf
from .model import ONTOLOGY, Row, Source

_SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    hash TEXT PRIMARY KEY, meta TEXT NOT NULL, pdf BLOB NOT NULL, warning TEXT NOT NULL,
    received TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pages (
    hash TEXT NOT NULL REFERENCES documents(hash), page INTEGER NOT NULL,
    content TEXT NOT NULL, PRIMARY KEY(hash, page)
);
CREATE TABLE IF NOT EXISTS assertions (
    hash TEXT NOT NULL, page INTEGER NOT NULL, maker TEXT NOT NULL,
    relation TEXT NOT NULL, original TEXT NOT NULL, part TEXT NOT NULL,
    model TEXT NOT NULL, supplier TEXT NOT NULL, branch TEXT NOT NULL,
    issue TEXT NOT NULL, body TEXT NOT NULL,
    FOREIGN KEY(hash,page) REFERENCES pages(hash,page)
);
CREATE INDEX IF NOT EXISTS old_part ON assertions(maker,original,relation);
CREATE INDEX IF NOT EXISTS new_part ON assertions(maker,part,relation);
CREATE INDEX IF NOT EXISTS evidence ON assertions(hash,page);
CREATE INDEX IF NOT EXISTS uncertain ON assertions(maker,issue) WHERE issue <> '';
PRAGMA user_version=1;
"""


def path() -> Path:
    return (
        Path(os.environ.get("GRAPH_PARTS_DIR", load_settings().data_dir / "part-evidence"))
        / "desk.sqlite"
    )


@contextmanager
def connect(*, write=False):
    target = path()
    target.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(target, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if not version:
            db.executescript(_SCHEMA)
        elif version != 1:
            raise RuntimeError("Unrecognized evidence schema. Use a fresh parts workspace.")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db
        db.commit()
    finally:
        db.close()


def documents(db) -> dict[str, Source]:
    return {
        r["hash"]: Source(**json.loads(r["meta"]))
        for r in db.execute("SELECT hash,meta FROM documents ORDER BY hash")
    }


def current(db, sources: dict[str, Source], day: str) -> tuple[set[str], set[str]]:
    """Shared metadata filter. An explicit full revision retires the old one permanently.

    Different bytes with the same declared version, competing live revisions and
    backwards dates are ambiguous. Keep their pages for review, never pick by upload time.
    """
    excluded = {r[0] for r in db.execute("SELECT hash FROM documents WHERE warning <> ''")}
    uncertain = [
        sources[h]
        for h in excluded
        if not is_date(sources[h].effective) or sources[h].effective <= day
    ]
    groups = {}
    for sha, source in sources.items():
        if sha not in excluded and source.effective <= day:
            groups.setdefault(source.series, []).append(source)
    live, disputed = set(), set()
    for editions in groups.values():
        retired = {s.supersedes for s in editions}
        active = [s for s in editions if s.revision not in retired]
        bad_order = any(
            s.supersedes == old.revision and s.effective < old.effective
            for s in editions
            for old in editions
        )
        if len(active) > 1 or bad_order:
            disputed.update(s.sha256 for s in editions)
            active = editions
        for s in active:
            if any(
                u.series == s.series and s.revision in {u.revision, u.supersedes} for u in uncertain
            ):
                disputed.add(s.sha256)
            live.add(s.sha256)
    return live, disputed


def load_rows(db, sources, where: str, params=()) -> list[Row]:
    # All clauses come from the two internal query builders. Values are always parameters.
    rows = db.execute("SELECT hash,body FROM assertions WHERE " + where + " ORDER BY rowid", params)
    return [Row(sources[r["hash"]], **json.loads(r["body"])) for r in rows]


def _conflicts(db, sources, new_rows):
    """Find overlapping assertions for display. Decisions recheck scoped evidence as of the query."""
    conflicts = []
    for row in new_rows:
        if not row.accepted:
            continue
        matches = load_rows(
            db,
            sources,
            "maker=? AND relation=? AND original=? AND (part=? OR relation='replaces') "
            "AND model=? AND supplier=? AND branch=? AND issue=''",
            (
                row.source.manufacturer,
                row.relation,
                row.original,
                row.part,
                row.model,
                row.supplier,
                row.branch,
            ),
        )
        for other in matches:
            if (
                other.source.series == row.source.series
                and other.source.revision != row.source.revision
            ):
                continue
            if max(row.start, other.start) > min(row.end, other.end):
                continue
            if (row.part, row.value) != (other.part, other.value):
                conflicts.append(
                    {
                        "line": row.line,
                        "page": row.page,
                        "other": other.source.doc_id,
                        "revision": other.source.revision,
                        "other_line": other.line,
                        "other_page": other.page,
                    }
                )
    return conflicts


def ingest(content: bytes) -> dict:
    sha = hashlib.sha256(content).hexdigest()
    started = perf_counter()
    pages = read_pdf(content)
    read_ms = (perf_counter() - started) * 1000
    with connect(write=True) as db:
        sources = documents(db)
        if sha in sources:
            return {
                "state": "unchanged",
                "source": asdict(sources[sha]),
                "added": 0,
                "rows": [],
                "issues": [],
                "conflicts": [],
                "changes": [],
                "pages": len(pages),
            }
        started = perf_counter()
        source, rows, warning = extract(content, pages)
        parse_ms = (perf_counter() - started) * 1000
        db.execute(
            "INSERT INTO documents(hash,meta,pdf,warning) VALUES (?,?,?,?)",
            (sha, json.dumps(asdict(source)), content, warning),
        )
        db.executemany(
            "INSERT INTO pages VALUES(?,?,?)", ((sha, i, page) for i, page in enumerate(pages, 1))
        )
        started = perf_counter()
        for row in rows:
            body = asdict(row)
            del body["source"]
            db.execute(
                "INSERT INTO assertions VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    sha,
                    row.page,
                    source.manufacturer,
                    row.relation,
                    row.original,
                    row.part,
                    row.model,
                    row.supplier,
                    row.branch,
                    row.issue,
                    json.dumps(body),
                ),
            )
        previous = [s for s in sources.values() if s.series == source.series]
        sources[sha] = source
        conflicts = _conflicts(db, sources, rows)
        changes = []
        if warning:
            changes.append(warning)
        elif not rows or source.kind == "Supplier cross reference":
            changes.append("Reference only. This source cannot authorize a substitution.")
        else:
            if source.supersedes:
                changes.append(f"Supersedes revision {source.supersedes} from {source.effective}.")
            for other in previous:
                if source.revision == other.revision:
                    changes.append("Different bytes for this revision. Review both copies.")
                elif other.supersedes == source.revision:
                    changes.append(
                        f"Superseded by revision {other.revision} from {other.effective}."
                    )
                elif source.supersedes != other.revision:
                    changes.append(f"Check precedence against revision {other.revision}.")
        write_ms = (perf_counter() - started) * 1000
    return {
        "state": "imported",
        "source": asdict(source),
        "added": sum(r.accepted for r in rows),
        "rows": [r.public() for r in rows if r.accepted],
        "issues": [r.public() for r in rows if r.issue],
        "references": [r.public() for r in rows if not r.issue and not r.relation],
        "conflicts": conflicts,
        "changes": changes,
        "pages": len(pages),
        "timing_ms": {"read_pdf": read_ms, "extract_rows": parse_ms, "graph_write": write_ms},
    }


def inventory() -> dict:
    if not path().exists():
        return {"ontology": ONTOLOGY, "documents": []}
    with connect() as db:
        docs = documents(db)
        items = []
        for row in db.execute("""
            SELECT d.hash,d.received,d.warning,
                   count(CASE WHEN a.issue='' AND a.relation<>'' THEN 1 END) AS edges,
                   count(CASE WHEN a.issue<>'' THEN 1 END) AS issues
            FROM documents d LEFT JOIN assertions a ON d.hash=a.hash
            GROUP BY d.hash ORDER BY d.rowid DESC
        """):
            items.append({**asdict(docs[row["hash"]]), **dict(row)})
        return {"ontology": ONTOLOGY, "documents": items}


def inspect_source(sha: str, page: int | None = None) -> dict | None:
    if not path().exists():
        return None
    with connect() as db:
        sources = documents(db)
        if sha not in sources:
            return None
        if page is not None:
            result = db.execute(
                "SELECT content FROM pages WHERE hash=? AND page=?", (sha, page)
            ).fetchone()
            return (
                {"source": asdict(sources[sha]), "page": page, "content": result[0]}
                if result
                else None
            )
        rows = load_rows(db, sources, "hash=?", (sha,))
        return {
            "source": asdict(sources[sha]),
            "rows": [r.public() for r in rows],
            "conflicts": _conflicts(db, sources, rows),
        }
