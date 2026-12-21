"""Conservative text-layer PDF reader for the fictional service-desk workspace."""

from __future__ import annotations

import hashlib
import re
from dataclasses import replace
from datetime import date
from threading import Lock

import pymupdf

from .model import RELATION, Row, Source

MAX_BYTES = 5 * 1024 * 1024
MAX_PAGES = 32
MAX_CHARS = 80_000
_PDF_LOCK = Lock()  # MuPDF is not safe for concurrent use in worker threads.
IDENTIFIER = r"[A-Z0-9]+(?:[./_-][A-Z0-9]+)*"
_REFERENCE = {"Service desk memo", "Supplier cross reference"}
_COLUMNS = {
    "replaces": {"Line", "Original", "Replacement", "Status", "From", "Through"},
    "fits": {"Line", "Part", "Model", "Status", "From", "Through"},
    "approved_for": {"Line", "Part", "Branch", "Supplier", "Status", "From", "Through"},
    "stock": {"Line", "Part", "Branch", "Supplier", "Units", "AsOf"},
}
_REVISION = re.compile(r"Document (\S+) Revision ([1-9]\d{0,5}) Supersedes (NONE|[1-9]\d{0,5})")
_AUTHORITY = re.compile(r"Manufacturer (\S+) Issuer (\S+) Effective (\S+)")
_NOTICE = re.compile(r"(\d+) (\S+) replaces (\S+) from (\S+) through (\S+)\.")


def is_date(value: str) -> bool:
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def valid_id(value: str) -> bool:
    if value in {"TBD", "TBA", "UNKNOWN", "ANY", "ALL", "N/A", "NONE"}:
        return False
    return len(value) <= 48 and bool(re.fullmatch(IDENTIFIER, value, flags=re.ASCII))


def read_pdf(content: bytes) -> list[str]:
    if not content.startswith(b"%PDF-") or len(content) > MAX_BYTES:
        raise ValueError("Upload a PDF up to 5 MiB.")
    with _PDF_LOCK:
        try:
            with pymupdf.open(stream=content, filetype="pdf") as pdf:
                if not pdf.is_pdf or pdf.needs_pass or not 0 < len(pdf) <= MAX_PAGES:
                    raise ValueError("Use an unlocked PDF with 1 to 32 pages.")
                pages = []
                for page in pdf:
                    text = page.get_text("text", sort=True)
                    if len(text) > MAX_CHARS:
                        raise ValueError("Page exceeds the text limit.")
                    pages.append(text)
                return pages
        except (pymupdf.FileDataError, RuntimeError, OverflowError) as exc:
            raise ValueError("The PDF could not be read.") from exc


def _single(pattern: re.Pattern, lines: list[str]):
    found = [match for line in lines if (match := pattern.fullmatch(line))]
    return found[0] if len(found) == 1 else None


def _header(sha: str, page: str) -> tuple[Source, str]:
    lines = [" ".join(s.split()) for s in page.splitlines() if s.strip()]
    revision = _single(_REVISION, lines)
    authority = _single(_AUTHORITY, lines)
    delivery = _single(re.compile(r"Distributed by (\S+)"), lines)
    kinds = [line for line in lines if line in RELATION or line in _REFERENCE]
    kind = kinds[0] if len(kinds) == 1 else ""
    doc_id, version, prior = (
        revision.groups() if revision else ("UNVERIFIED-" + sha[:12], "0", "NONE")
    )
    maker, issuer, effective = authority.groups() if authority else ("", "", "")
    distributor = delivery[1] if delivery else ""
    source = Source(
        sha,
        doc_id,
        int(version),
        kind,
        maker,
        issuer,
        effective,
        None if prior == "NONE" else int(prior),
        distributor,
    )
    if not lines:
        return source, "No text layer. Review the original scan."
    if not any(s.startswith("FICTIONAL / TRAINING ONLY") for s in lines):
        return source, "Only fictional training schedules are supported."
    if not kind or not revision or not authority or not all(map(valid_id, (maker, issuer, doc_id))):
        return source, "Unknown schedule or ambiguous document identity."
    if not is_date(effective):
        return source, "Missing or invalid document effective date."
    if source.supersedes is not None and source.supersedes >= source.revision:
        return source, "Invalid revision sequence."
    if RELATION.get(kind) in {"replaces", "fits"} and issuer != maker:
        return source, "This issuer cannot establish manufacturer support."
    if kind == "Supplier service bulletin" and not valid_id(distributor):
        return source, "Missing distributor on manufacturer release."
    if RELATION.get(kind) == "approved_for" and issuer != "PURCHASING":
        return source, "Only the purchasing office can authorize a supplier."
    return source, ""


def _validate(row: Row) -> str:
    if not re.fullmatch(r"[0-9]{1,6}", row.line):
        return "Unclear row number."
    if not valid_id(row.part) or not all(
        valid_id(v) for v in (row.original, row.model, row.supplier, row.branch) if v
    ):
        return "Uncertain identifier."
    if row.original == row.part:
        return "A part cannot replace itself."
    if not is_date(row.start) or (row.end != "OPEN" and not is_date(row.end)):
        return "An explicit effective interval is required."
    if row.start < row.source.effective or (row.end != "OPEN" and row.end < row.start):
        return "Inconsistent effective interval."
    if row.relation == "stock":
        if row.supplier != row.source.issuer or row.start != row.source.effective:
            return "Snapshot issuer or date mismatch."
        if not re.fullmatch(r"0|[1-9][0-9]{0,7}", row.value):
            return "Invalid unit count."
    elif row.value not in {"YES", "NO"}:
        return "Unresolved status or unsupported scope."
    return ""


def _schedule(doc: Source, page: int, text: str) -> list[Row]:
    relation = RELATION[doc.kind]
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    heads = [i for i, s in enumerate(lines) if s.split()[0] == "Line"]
    if len(heads) != 1 or lines.count("END OF SCHEDULE") != 1:
        return [Row(doc, page, "", text[:300], {}, issue="Ambiguous or missing table boundaries.")]
    head = heads[0]
    columns = lines[head].split()
    prose = doc.kind == "Field service notice"
    expected = {"Line", "Notice"} if prose else _COLUMNS[relation]
    body = lines[head + 1 : lines.index("END OF SCHEDULE")]
    if set(columns) != expected or len(columns) != len(expected) or not body or len(body) > 100:
        return [Row(doc, page, "", lines[head], {}, issue="Unrecognized columns or table size.")]
    records = []
    for line in body:
        values = line.split()
        if prose:
            match = _NOTICE.fullmatch(" ".join(values))
            cells = (
                dict(zip(("Line", "Replacement", "Original", "From", "Through"), match.groups()))
                if match
                else {}
            )
            if cells:
                cells["Status"] = "YES"
        else:
            cells = dict(zip(columns, values)) if len(columns) == len(values) else {}
        if not cells:
            records.append(
                Row(doc, page, values[0], line, {}, issue="Incomplete row or extra qualifiers.")
            )
            continue
        row = Row(
            doc,
            page,
            cells["Line"],
            line,
            {"Line": cells["Line"], "Notice": line.split(maxsplit=1)[1]} if prose else cells,
            relation,
            part=cells.get("Part", cells.get("Replacement", "")),
            original=cells.get("Original", ""),
            model=cells.get("Model", ""),
            supplier=cells.get("Supplier", ""),
            branch=cells.get("Branch", ""),
            start=cells.get("From", cells.get("AsOf", "")),
            end=cells.get("Through", cells.get("AsOf", "")),
            value=cells.get("Status", cells.get("Units", "")),
        )
        records.append(replace(row, issue=_validate(row)))
    # Don't silently attach a footnote to the wrong row, or ignore a qualification
    # printed outside the table. The v1 contract has no serial/range/exception logic.
    ambiguous = any(not r.line.isdecimal() for r in records)
    outside = lines[:head] + lines[lines.index("END OF SCHEDULE") + 1 :]
    restricted = any(
        re.search(
            r"\b(serials?|exceptions?|except|unless|conditional|only if|subject to|restricted to)\b",
            s,
            re.I,
        )
        for s in outside
    )
    if ambiguous or restricted or len({r.line for r in records}) != len(records):
        return [
            replace(r, issue="Ambiguous row number, continuation or scope. Review the page.")
            for r in records
        ]
    return records


def _catalog(doc: Source, page: int, text: str) -> list[Row]:
    """Preserve non-authoritative leads for disclosure. These have no graph predicate."""
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    result = []
    columns = []
    for line in lines:
        if line == "END OF SCHEDULE":
            break
        values = line.split()
        if values[0] == "Line":
            columns = values
            continue
        if (
            len(values) != len(columns)
            or len(values) != 5
            or set(columns) != {"Line", "Original", "Candidate", "Model", "Branch"}
        ):
            continue
        cells = dict(zip(columns, values))
        if cells["Line"].isdecimal() and all(valid_id(v) for v in values):
            result.append(
                Row(
                    doc,
                    page,
                    cells["Line"],
                    line,
                    cells,
                    part=cells["Candidate"],
                    original=cells["Original"],
                    model=cells["Model"],
                    branch=cells["Branch"],
                )
            )
    return result


def extract(content: bytes, pages: list[str]) -> tuple[Source, list[Row], str]:
    sha = hashlib.sha256(content).hexdigest()
    source, error = _header(sha, pages[0])
    records = []
    for number, text in enumerate(pages, 1):
        current, message = _header(sha, text)
        if current != source or message:
            error = message or "Document identity changes across pages."
            break
        if source.kind == "Supplier cross reference":
            records.extend(_catalog(source, number, text))
        elif source.kind not in _REFERENCE:
            records.extend(_schedule(source, number, text))
    if error:
        return source, [Row(source, number, "", text[:300], {}, issue=error)], error
    return source, records, ""
