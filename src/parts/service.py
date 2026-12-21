"""Parts-mode chat responses with row-level citations and the original audit trail."""

from __future__ import annotations

from dataclasses import asdict

from src.audit.logger import log_step, new_trace_id

from .decision import parse, resolve
from .model import ONTOLOGY, Decision, Step
from .search import select


def answer(question: str, mode: str) -> dict:
    trace = new_trace_id()
    req = parse(question)
    info = {}
    if req:
        rows, disputed, info = select(question, req, graph=mode == "parts_graph")
        decision = resolve(req, rows, disputed, info["overflow"])
    else:
        hint = (
            "Use one manufacturer, part, model, branch and explicit date, for example "
            "“Manufacturer SKYVALE part SV-170 is backordered. What substitute fits model "
            "FAN-72 and can branch CEDAR buy it as of 2026-07-14?” "
            "For a specific vendor include “from supplier NAME”."
        )
        decision = Decision("review", "missing_scope", [Step("Scope", "review", hint)])

    if decision.status == "supported":
        headline = (
            f"**Supported route** · {decision.part} via {decision.supplier} "
            f"for {req.branch} on {req.day}."
        )
    else:
        headline = {
            "review": "**Needs review** · No purchase recommended.",
            "blocked": "**Route blocked** · No purchase recommended.",
            "lookup": "**Record found**",
        }[decision.status]
    citations = []
    steps = []
    for step in decision.steps:
        ids = []
        for row in step.rows:
            cid = f"c{len(citations) + 1}"
            source = row.source
            citations.append(
                {
                    "id": cid,
                    "source_id": source.doc_id,
                    "page_range": [row.page, row.page],
                    "heading_path": [
                        f"Revision {source.revision}",
                        f"Line {row.line or 'unresolved'}",
                    ],
                    "snippet": row.excerpt,
                    "bucket": source.kind,
                    "record": row.public(),
                }
            )
            ids.append(cid)
        steps.append(
            {"name": step.name, "state": step.state, "detail": step.detail, "citations": ids}
        )
    summary = {k: getattr(decision, k) for k in ("status", "reason", "part", "supplier", "units")}
    summary.update(
        mode=mode,
        ontology=ONTOLOGY,
        scope=asdict(req) if req else None,
        steps=steps,
        retrieval=info,
    )
    explanation = "\n".join(
        f"- **{s['name']}** · {s['detail']} " + " ".join(f"[{cid}]" for cid in s["citations"])
        for s in steps
    )
    message = (
        f"{headline}\n\n{explanation}\n\nFictional records only. No live stock check or order."
    )
    log_step(
        trace, 0, "user_question", {"question": question, "model": f"Local BM25 + LSA / {mode}"}
    )
    log_step(trace, 1, "parts_evidence", {"decision": summary, "citations": citations})
    return {
        "trace_id": trace,
        "iterations": 1,
        "answer": message,
        "citations": citations,
        "evidence": summary,
    }
