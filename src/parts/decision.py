"""Deterministic, fail-closed reasoning over the evidence pages selected by either mode."""

from __future__ import annotations

import re
from collections import defaultdict

from .extract import is_date, valid_id
from .model import Decision, Request, Row, Step


def parse(question: str) -> Request | None:
    """Parse labelled identifiers only. Never infer dates, equate lookalikes or guess a model."""
    text = question.upper()
    # "an approved supplier" leaves the choice open. "supplier ACME" restricts it.
    text = re.sub(r"\b(?:AN? |ANY )?APPROVED SUPPLIER(?=\s*(?:AS OF\b|[?.!,;]|$))", "", text)
    if re.search(r"\b\d+\s+(UNITS?|PIECES?)\b", text):
        return None
    if re.search(r"\b(SERIAL|EXCEPT|UNLESS|EXCLUDING|QUANTITY|ALTERNATIVELY|OR)\b", text):
        return None

    def field(label: str) -> str:
        values = re.findall(rf"\b{label}\s*[:#]?\s+([^\s,;?!]+)", text)
        values = [v.removesuffix(".") for v in values]
        if len(set(values)) != 1 or not valid_id(values[0]):
            return ""
        return values[0]

    task = "buy"
    if re.search(r"\b(STOCK|UNITS)\b", text) and not re.search(
        r"\b(REPLACE\w*|SUBSTITUTE\w*|BUY|BACKORDER\w*)\b", text
    ):
        task = "stock"
    elif re.search(r"\bFIT[S]?\b", text) and not re.search(
        r"\b(REPLACE\w*|SUBSTITUTE\w*|BUY|BACKORDER\w*)\b", text
    ):
        task = "fit"
    req = Request(
        task,
        field("MANUFACTURER"),
        field("PART"),
        field("MODEL"),
        field("BRANCH"),
        field("SUPPLIER"),
        field("AS OF"),
    )
    if not req.manufacturer or not req.part or not is_date(req.day):
        return None
    if (task != "stock" and not req.model) or (task != "fit" and not req.branch):
        return None
    if (task == "stock" or re.search(r"\bSUPPLIER\b", text)) and not req.supplier:
        return None
    extra_ids = set(re.findall(r"\b[A-Z0-9]+(?:[-/][A-Z0-9]+)+\b", text))
    if extra_ids - {req.manufacturer, req.part, req.model, req.branch, req.supplier, req.day}:
        return None
    return req


def _active(rows: list[Row], day: str) -> list[Row]:
    return [r for r in rows if r.applies(day)]


def resolve(req: Request, rows: list[Row], disputed: set[str], overflow: bool) -> Decision:
    steps: list[Step] = []

    def check(name, state, detail, records=()):
        steps.append(Step(name, state, detail, tuple(records)))

    def review(reason, name, detail, records=()):
        check(name, "review", detail, records)
        return Decision("review", reason, steps)

    def blocked(reason, name, detail, records):
        check(name, "blocked", detail, records)
        return Decision("blocked", reason, steps)

    def issue(records, name, part):
        failures = [r for r in records if r.issue or r.source.sha256 in disputed]
        failures.extend(r for r in rows if r.issue and not r.relation and part in r.excerpt.split())
        if failures:
            reason = (
                "Conflicting document versions."
                if any(r.source.sha256 in disputed for r in failures)
                else "An entry needs manual verification."
            )
            return review("uncertain", name, reason, failures)
        return None

    if overflow:
        return review(
            "budget",
            "Evidence",
            "Too many relevant pages to check safely. Narrow the supplier or date.",
        )

    candidate = req.part
    if req.task == "buy":
        rel = [r for r in rows if r.relation == "replaces" and r.original == req.part]
        if problem := issue(rel, "Replacement", req.part):
            return problem
        active = _active(rel, req.day)
        if not active:
            # Cite a matching lead as an explicit exclusion, never as an accepted edge.
            leads = [
                r
                for r in rows
                if not r.relation
                and not r.issue
                and r.original == req.part
                and r.model == req.model
                and r.branch == req.branch
            ]
            return review(
                "missing_replacement",
                "Replacement",
                f"No dated manufacturer release establishes a direct substitute for {req.part}. "
                "A catalog cross-reference is insufficient.",
                rel or leads,
            )
        positive = {r.part for r in active if r.value == "YES"}
        negative = {r.part for r in active if r.value == "NO"}
        if len(positive) > 1 or positive & negative:
            return review(
                "replacement_conflict",
                "Replacement",
                "Active releases disagree on the replacement.",
                active,
            )
        if not positive:
            return blocked(
                "replacement_denied",
                "Replacement",
                "The manufacturer rejects the listed route.",
                active,
            )
        candidate = next(iter(positive))
        check(
            "Replacement",
            "verified",
            f"{candidate} directly replaces {req.part}.",
            [r for r in active if r.part == candidate],
        )

    if req.task != "stock":
        fits = [
            r for r in rows if r.relation == "fits" and r.part == candidate and r.model == req.model
        ]
        if problem := issue(fits, "Fit", candidate):
            return problem
        active = _active(fits, req.day)
        if not active:
            return review(
                "missing_fit",
                "Fit",
                f"No applicable fit record for {candidate} on {req.model}.",
                fits,
            )
        if len({r.value for r in active}) > 1:
            return review("fit_conflict", "Fit", "The equipment records disagree.", active)
        yes = active[0].value == "YES"
        detail = f"{candidate} {'fits' if yes else 'is excluded for'} {req.model}."
        if req.task == "fit":
            check("Fit", "verified" if yes else "blocked", detail, active)
            return Decision("lookup", "compatible" if yes else "incompatible", steps)
        if not yes:
            return blocked("fit_denied", "Fit", detail, active)
        check("Fit", "verified", detail, active)

    scoped = [
        r
        for r in rows
        if r.part == candidate
        and r.branch == req.branch
        and (not req.supplier or r.supplier == req.supplier)
    ]
    stock = [r for r in scoped if r.relation == "stock"]
    approvals = defaultdict(list)
    if req.task == "buy":
        policy = [r for r in scoped if r.relation == "approved_for"]
        if problem := issue(policy, "Purchasing", candidate):
            return problem
        active = _active(policy, req.day)
        if not active:
            return review(
                "missing_policy",
                "Purchasing",
                f"No current approval covers {candidate} at {req.branch} for the requested route.",
                policy,
            )
        for row in active:
            approvals[row.supplier].append(row)
        for seller, terms in approvals.items():
            if len({r.value for r in terms}) > 1:
                return review(
                    "policy_conflict",
                    "Purchasing",
                    f"Purchasing records disagree for {seller} at {req.branch}.",
                    terms,
                )
        sellers = sorted(s for s, terms in approvals.items() if terms[0].value == "YES")
        if not sellers:
            return blocked(
                "policy_denied",
                "Purchasing",
                f"Purchasing prohibits the listed route at {req.branch}.",
                active,
            )
    else:
        sellers = [req.supplier]

    stock = [r for r in stock if r.supplier in sellers]
    if problem := issue(stock, "Availability", candidate):
        return problem
    incomplete = []
    empty = []
    for seller in sellers:
        counts = [r for r in _active(stock, req.day) if r.supplier == seller]
        if len({r.value for r in counts}) > 1:
            return review(
                "stock_conflict", "Availability", f"Stock counts disagree for {seller}.", counts
            )
        if not counts:
            incomplete.append(seller)
            continue
        units = int(counts[0].value)
        if req.task == "stock":
            check("Availability", "verified", counts[0].summary() + ".", counts)
            return Decision("lookup", "stock", steps, units=units)
        if not units:
            empty.extend(counts)
            continue
        check(
            "Purchasing",
            "verified",
            f"{req.branch} may buy {candidate} from {seller}.",
            approvals[seller],
        )
        check("Availability", "verified", f"{seller} reported {units} units on {req.day}.", counts)
        return Decision("supported", "complete", steps, candidate, seller, units)
    if req.task == "buy":
        check(
            "Purchasing",
            "verified",
            f"Approved at {req.branch} via {', '.join(sellers)}.",
            [r for s in sellers for r in approvals[s]],
        )
    if incomplete:
        return review(
            "missing_stock",
            "Availability",
            f"No same-day count confirms stock for {', '.join(incomplete)}.",
            stock,
        )
    return blocked(
        "out_of_stock", "Availability", "The approved route has zero reported units.", empty
    )
