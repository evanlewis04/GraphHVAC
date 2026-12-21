"""Part evidence v1. Part and equipment keys always include the manufacturer."""

from __future__ import annotations

from dataclasses import asdict, dataclass

ONTOLOGY = "parts/v1"
EXTRACTOR = "printed-schedule/v1"
PAGE_BUDGET = 8
RELATION = {
    "Manufacturer service bulletin": "replaces",
    "Supplier service bulletin": "replaces",
    "Field service notice": "replaces",
    "Equipment compatibility": "fits",
    "Branch purchasing policy": "approved_for",
    "Availability snapshot": "stock",
}


@dataclass(frozen=True)
class Source:
    sha256: str
    doc_id: str
    revision: int
    kind: str
    manufacturer: str
    issuer: str
    effective: str
    supersedes: int | None = None
    distributor: str = ""
    ontology: str = ONTOLOGY
    extractor: str = EXTRACTOR

    @property
    def series(self):
        # A catalog, supplier, or unrelated document kind cannot retire an OEM release.
        return self.manufacturer, self.doc_id, self.issuer, RELATION.get(self.kind, self.kind)


@dataclass(frozen=True)
class Row:
    """A printed assertion or a quarantined line. A review row never supplies an edge."""

    source: Source
    page: int
    line: str
    excerpt: str
    cells: dict[str, str]
    relation: str = ""
    part: str = ""
    original: str = ""
    model: str = ""
    supplier: str = ""
    branch: str = ""
    start: str = ""
    end: str = ""
    value: str = ""
    issue: str = ""

    @property
    def page_id(self) -> str:
        return f"{self.source.sha256}:{self.page}"

    @property
    def accepted(self) -> bool:
        return bool(self.relation and not self.issue)

    def applies(self, day: str) -> bool:
        return self.accepted and self.start <= day and (self.end == "OPEN" or day <= self.end)

    def summary(self) -> str:
        if self.issue:
            return self.issue
        if not self.relation:
            return f"Catalog lead only. {self.original} is listed beside {self.part}."
        return {
            "replaces": f"{self.part} replaces {self.original}",
            "fits": f"{self.part} fits {self.model}",
            "approved_for": f"{self.supplier} approved for {self.branch} / {self.part}",
            "stock": f"{self.supplier} reports {self.value} units of {self.part} at {self.branch}",
        }[self.relation] + (" (denied)" if self.value == "NO" else "")

    def public(self) -> dict:
        result = asdict(self)
        result.update(summary=self.summary(), accepted=self.accepted)
        if self.accepted:
            # Identity is typed. A model with the same spelling as a part is a different node.
            def node(kind, value):
                key = {"kind": kind, "id": value}
                if kind in {"part", "model"}:
                    key["manufacturer"] = self.source.manufacturer
                return key

            left, right = {
                "replaces": (("part", self.part), ("part", self.original)),
                "fits": (("part", self.part), ("model", self.model)),
                "approved_for": (("supplier", self.supplier), ("branch", self.branch)),
                "stock": (("supplier", self.supplier), ("part", self.part)),
            }[self.relation]
            result["edge"] = {"from": node(*left), "to": node(*right), "type": self.relation}
        return result


@dataclass(frozen=True)
class Request:
    task: str
    manufacturer: str
    part: str
    model: str
    branch: str
    supplier: str
    day: str


@dataclass(frozen=True)
class Step:
    name: str
    state: str
    detail: str
    rows: tuple[Row, ...] = ()


@dataclass(frozen=True)
class Decision:
    status: str
    reason: str
    steps: list[Step]
    part: str | None = None
    supplier: str | None = None
    units: int | None = None
