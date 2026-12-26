"""Generate the synthetic source corpus for Phase 2.

Produces manufacturer TSBs, supplier, customer and internal emails, SOPs,
service tickets and price lists on top of the hand-authored showcase
fixtures already under data/sources/. Models, parts, customers and prices
come from the same tables as the ERP data (src/ingest/synthetic.py), and
the text is in src/ingest/corpus_text.py and corpus_emails.py.

Deterministic — seeded via ``--seed`` (default 7).

Final step builds ``data/sources/manifest.yaml`` by:
  1. Scanning every file under data/sources/ (excluding manifest.yaml
     and README.md).
  2. For markdown files, harvesting frontmatter as the manifest entry.
  3. For files without frontmatter (csv, jsonl), reading a sidecar
     ``<filename>.meta.yaml`` if present, otherwise inferring metadata
     from the bucket directory and file name.
  4. Appending entries for real anchors declared in REAL_ANCHORS (these
     are reference-only; files may not exist on disk until
     ``fetch_anchors.py`` is run).

Usage:
    python scripts/generate_corpus.py
    python scripts/generate_corpus.py --seed 42 --quiet
    python scripts/generate_corpus.py --manifest-only   # skip generation
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
import textwrap
from datetime import date, timedelta
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ingest.catalog import BRAND_SHARE, EQUIPMENT, SUPPLIERS, build_suppliers
from src.ingest.corpus_emails import (
    CUSTOMER_EMAILS,
    DISCONTINUED,
    DISCONTINUED_FOLLOW_UPS,
    DISCONTINUED_REPLIES,
    INTERNAL_EMAILS,
    PRICE_FOLLOW_UPS,
    PRICE_OPENERS,
    PRICE_REPLIES,
    PRICE_TERMS,
    REFRIGERANT_EMAILS,
    SUPPLIER_EMAILS,
)
from src.ingest.corpus_text import (
    CODE_LABEL,
    COUNTER,
    FAULT_CODES,
    FAULT_NAMES,
    OPENERS,
    SOPS,
    SPEC_PARTS,
    TSBS,
    WARRANTY,
    WARRANTY_OUTCOMES,
)
from src.ingest.synthetic import (
    _GAS_DATES,
    _MANUFACTURER_CHANGES,
    _TIERS,
    END_DATE,
    N_DAYS,
    WAREHOUSES,
    _day,
    _price_index,
    reference_tables,
)

SOURCES_DIR = Path(__file__).resolve().parents[1] / "data" / "sources"

# ---------------------------------------------------------------------------
# Real public anchors. Listed in the manifest with license: reference-only;
# copies are in the repo, and scripts/fetch_anchors.py can restore them.
# ---------------------------------------------------------------------------

HAND_AUTHORED: dict[str, set[str]] = {
    "bulletins": {
        "epa-aim-act-summary.md",
        "r-410a-phase-out-timeline.md",
        "r-32-transition-overview.md",
        "r-454b-overview.md",
        "mfr-lennox-tsb-2024-001-icomfort.md",
        "mfr-carrier-tsb-2024-007-fan-motor.md",
        "mfr-trane-tsb-2024-002-r-32-launch.md",
    },
    "sops": {
        "tariff-response-playbook.md",
        "r-410a-retrofit-customer-outreach.md",
        "warranty-claim-escalation.md",
        "supplier-consolidation-post-mna.md",
        "refrigerant-pre-buy-guidance.md",
        "supplier-bulletin-triage.md",
    },
    "emails": {
        "lennox-2025-q1-allocations.md",
        "carrier-tariff-passthrough-2025-03.md",
    },
    "manuals": {
        "synth-install-residential-condenser.md",
    },
    "tickets": set(),
    "specs": set(),
}


def _wipe_generated(bucket_dir: Path, keep: set[str]) -> int:
    """Delete every file in bucket_dir that isn't in keep (or .gitkeep)."""
    if not bucket_dir.exists():
        return 0
    n = 0
    for p in bucket_dir.iterdir():
        if not p.is_file():
            continue
        if p.name == ".gitkeep":
            continue
        if p.name in keep:
            continue
        # sidecars follow the file they describe; deleted-with-data
        p.unlink()
        n += 1
    return n


REAL_ANCHORS: list[dict[str, Any]] = [
    {
        "source_id": "anchor-epa-aim-act-final-rule",
        "path": "bulletins/anchor-epa-aim-act-final-rule.pdf",
        "type": "pdf",
        "bucket": "bulletins",
        "title": "EPA AIM Act Technology Transitions Final Rule — Fact Sheet (2023)",
        "issuer": "EPA",
        "refrigerants": ["R-410A", "R-22", "R-32", "R-454B"],
        "regulations": ["AIM-Act"],
        "license": "reference-only",
        "fetch": "https://www.epa.gov/system/files/documents/2023-10/technology-transitions-final-rule-fact-sheet-2023.pdf",
    },
    {
        "source_id": "anchor-epa-snap-rule-23-summary",
        "path": "bulletins/anchor-epa-snap-rule-23-summary.pdf",
        "type": "pdf",
        "bucket": "bulletins",
        "title": "EPA SNAP Rule 23 (Refrigerant Alternatives) — Fact Sheet",
        "issuer": "EPA",
        "refrigerants": ["R-410A", "R-32", "R-454B"],
        "regulations": ["EPA-SNAP"],
        "license": "reference-only",
        "fetch": "https://www.epa.gov/sites/default/files/2021-04/documents/fact_sheet_snap_final_rule_23_final_4-23-21_508.pdf",
    },
    {
        "source_id": "anchor-doe-residential-cac-rule",
        "path": "bulletins/anchor-doe-residential-cac-rule.pdf",
        "type": "pdf",
        "bucket": "bulletins",
        "title": "DOE Energy Conservation Standards — Residential Central AC (Federal Register, 2017)",
        "issuer": "DOE",
        "license": "reference-only",
        "fetch": "https://www.govinfo.gov/content/pkg/FR-2017-01-06/pdf/2016-29992.pdf",
    },
]


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------


def _slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _frontmatter(meta: dict[str, Any]) -> str:
    """Render a YAML frontmatter block from a dict."""
    return f"---\n{yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000)}---\n"


# ---------------------------------------------------------------------------
# ERP data. Documents name the same models, parts, customers and prices.
# ---------------------------------------------------------------------------

A2L = ("R-32", "R-454B")
MAJOR_MAKERS = {m for change in _MANUFACTURER_CHANGES for m in change[1]}
BRANCHES = {w[0]: w[2] for w in WAREHOUSES}


class _Erp:
    """The ERP rows the documents refer to, with price history and lookups."""

    def __init__(self) -> None:
        _, skus, customers, self.changes = reference_tables()
        group, self._index = _price_index(skus, self.changes)
        self.skus = skus.assign(group=group).to_dict("records")
        for s in self.skus:
            for key in ("launch", "refrigerant"):
                s[key] = None if pd.isna(s[key]) else s[key]
        self.customers = customers.to_dict("records")
        self.suppliers = {s["id"]: s for s in build_suppliers().to_dict("records")}
        # Some SKUs have a second source, so go by the supplier that carries the brand.
        by_name = {s["name"]: s for s in self.suppliers.values()}
        sold = {s["manufacturer"] for s in self.skus}
        self.supplier_of = {brand: by_name[s[0]] for s in SUPPLIERS for brand in s[5] if brand in sold}
        self._groups: dict[tuple, list[dict]] = {}
        for s in self.skus:
            for key in [(s["category"], s["sub_type"], s["manufacturer"]), (s["category"], s["sub_type"], None),
                        (s["category"], None, s["manufacturer"]), (s["category"], None, None)]:
                self._groups.setdefault(key, []).append(s)

    def price(self, sku: dict, on: date) -> float:
        """List price on a date."""
        day = min(max(_day(on), 0), N_DAYS - 1)
        return round(float(sku["list_price"] * self._index[sku["group"], day]), 2)

    def find(self, category: str, sub_type: str | None = None, mfr: str | None = None,
             gas: str | tuple | None = None, on: date | None = None) -> list[dict]:
        """SKUs on sale at a date. New equipment is A2L once it has launched."""
        gases = (gas,) if isinstance(gas, str) else gas
        return [
            s for s in self._groups.get((category, sub_type, mfr), [])
            if (gases is None or s["refrigerant"] in gases) and (on is None or s["launch"] is None or s["launch"] <= on)
            and not (on and gases is None and category in EQUIPMENT and on.year > 2025 and s["status"] == "Discontinued")
        ]


@lru_cache(maxsize=1)
def _erp() -> _Erp:
    return _Erp()


def _choose(rng: random.Random, skus: list[dict]) -> dict:
    return rng.choices(skus, [s["pop"] for s in skus])[0]


def _write_markdown(path: Path, meta: dict[str, Any], body: str) -> Path:
    path.write_text(_frontmatter(meta) + "\n" + body, encoding="utf-8")
    return path


def _write_sidecar(path: Path, meta: dict[str, Any]) -> None:
    path.with_name(path.name + ".meta.yaml").write_text(yaml.safe_dump(meta, sort_keys=False), encoding="utf-8")


# ----- Manufacturer bulletins ----------------------------------------------

def _fault_text(mfr: str, fault: str) -> str:
    return FAULT_CODES[mfr][fault] if mfr in FAULT_CODES else CODE_LABEL.format(fault=FAULT_NAMES[fault])


def gen_tsbs(rng: random.Random, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    erp = _erp()
    planned = []
    for topic in TSBS:
        for i, mfr in enumerate(topic[2]):
            doc_date = date(min(topic[3] + i % 2, 2026), 1, 8) + timedelta(days=rng.randint(0, 330))
            planned.append((doc_date, mfr, topic))

    paths: list[Path] = []
    issued: dict[tuple, int] = {}
    for doc_date, mfr, topic in sorted(planned, key=lambda p: (p[0], p[1])):
        slug, title, _, _, part_kind, model_kind, situation, solution, action, claiming = topic
        issued[mfr, doc_date.year] = issued.get((mfr, doc_date.year), 9) + 1  # lower numbers are hand-authored
        number = f"{doc_date.year}-{issued[mfr, doc_date.year]:03d}"

        models: list[dict] = []
        if model_kind:
            gas = A2L if model_kind[1] == "A2L" else model_kind[1]
            pool = erp.find(model_kind[0], "Evaporator" if model_kind[0] == "Coil" else None, mfr, gas, doc_date)
            models = sorted(rng.sample(pool, min(4, len(pool))), key=lambda s: s["mfr_part_number"])
        gases = sorted({m["refrigerant"] for m in models if m["refrigerant"]})
        part = None
        if part_kind:
            pool = erp.find(*part_kind, mfr, None, doc_date)
            part = _choose(rng, [p for p in pool if not p["refrigerant"] or not gases or p["refrigerant"] in gases])

        fields = {f"code_{fault}": _fault_text(mfr, fault) for fault in FAULT_NAMES}
        fields |= {"pn": part["mfr_part_number"] if part else "", "gas": gases[0] if gases else ""}
        lines = [f"# {mfr} Technical Service Bulletin {number}", "", f"**Subject:** {title}  ", f"**Date:** {doc_date}  ",
                 "**To:** Service and parts managers", ""]
        if models:
            lines += ["## Models affected", ""]
            lines += [f"- {m['mfr_part_number']} ({m['name'].removeprefix(mfr + ' ')})" for m in models] + ["", "Similar models in the same families are included.", ""]
        for heading, text in [("Situation", situation), ("Solution", solution), ("Field action", action)]:
            lines += [f"## {heading}", "", text.format(**fields), ""]
        if part:
            lines += ["## Parts", "", f"- {part['mfr_part_number']}: {part['name']} (our SKU {part['id']})", ""]
        lines += ["## Claiming", "", claiming, "", f"*Synthetic example for this demo. Not issued by {mfr}.*", ""]
        meta = {
            "source_id": f"bulletin-{_slugify(mfr)}-tsb-{number}-{slug}", "type": "markdown", "bucket": "bulletins",
            "title": f"{mfr} TSB {number} — {title}", "issuer": f"{mfr} (synthetic)", "manufacturer": mfr,
            **({"refrigerants": gases} if gases else {}), "doc_date": doc_date, "license": "synthetic-internal",
        }
        paths.append(_write_markdown(out_dir / f"mfr-{_slugify(mfr)}-tsb-{number}-{slug}.md", meta, "\n".join(lines)))
    return paths


# ----- Generated SOPs ------------------------------------------------------

SOP_DATES = {"r-410a-equipment-sell-through": date(2026, 8, 3), "ai-assistant-use": date(2025, 11, 17), "a2l-storage-and-handling": date(2024, 10, 7)}


def gen_sops(rng: random.Random, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for slug, title, owner, sections in SOPS:
        doc_date = SOP_DATES.get(slug, date(2024, 1, 15) + timedelta(days=rng.randint(0, 850)))
        meta = {
            "source_id": f"sop-{slug}", "type": "markdown", "bucket": "sops", "title": title, "issuer": "Internal Ops",
            "doc_date": doc_date, "license": "synthetic-internal",
        }
        body = f"# {title}\n\nOwner: {owner}. Internal SOP. Last reviewed {doc_date}.\n\n"
        body += "\n".join(f"## {heading}\n\n{text}\n" for heading, text in sections)
        paths.append(_write_markdown(out_dir / f"{slug}.md", meta, body))
    return paths


# ----- Generated emails ----------------------------------------------------

BUYERS = ["Jenna Reed", "Jenna Reed", "Tom Brennan", "Rita Velasquez"]
KNOWN_REPS = {
    "Lennox PartsPlus": ("Marcus Hale", "mhale@lennoxpros.example"), "Carrier Enterprise": ("Diane Yu", "dyu@carrierenterprise.example"),
    "Trane Supply": ("Sarah Patel", "spatel@tranesupply.example"), "Goodman Distribution": ("Carlos Romero", "cromero@goodmandistribution.example"),
}
FIRST_NAMES = [
    "Beth", "Greg", "Jamie", "Pat", "Anders", "Lin", "Olivia", "Marcus", "Priya", "Dana", "Hector", "Joanne", "Kevin", "Leila",
    "Sam", "Nadia", "Owen", "Rosa", "Terrence", "Wendy", "Victor", "Alicia", "Brian", "Celeste",
]
LAST_NAMES = [
    "Nguyen", "Ostrowski", "Carrillo", "Reyes", "Kim", "Park", "Whitfield", "Dawson", "Mehta", "Lindqvist", "Fuentes", "Abrams",
    "Tran", "Haddad", "Boyle", "Petrov", "Gallagher", "Medina", "Oduya", "Sorenson", "Castellano",
]
PLURALS = {
    "AirConditioner": "air conditioners", "HeatPump": "heat pumps", "AirHandler": "air handlers", "Coil": "coils", "Furnace": "furnaces",
    "PackageUnit": "package units", "MiniSplit": "mini-splits", "Capacitor": "capacitors", "Contactor": "contactors", "Motor": "motors",
    "ControlBoard": "control boards", "Thermostat": "thermostats", "GasIgnition": "gas and ignition parts", "ServicePart": "service parts",
    "Compressor": "compressors", "Refrigeration": "refrigeration parts", "Copper": "copper tube and fittings", "Electrical": "electrical supplies",
    "Ductwork": "ductwork", "Grille": "grilles and registers", "Filter": "filters", "IAQ": "air quality products", "Chemical": "chemicals",
    "Tool": "tools", "Supply": "installation supplies", "Refrigerant": "refrigerant",
}
# R-410A line -> the A2L line that replaced it
REPLACED_LINES = {
    "Goodman": [("GSXN3N", "GLXS3BN"), ("GSZB40", "GLZS4BA")], "Amana": [("ASXN3N", "ALXS4BA"), ("ASZB40", "ALZS4BA")],
    "Daikin": [("DX4SEA", "DC4SEA"), ("DZ4SEA", "DH4SEA")], "Carrier": [("24SCA5", "26SCA5"), ("25SCA5", "27SCA5")],
    "Bryant": [("115SAN", "135SAN"), ("215SAN", "235SAN")], "Heil": [("N4A4S", "N5A4S"), ("N4H4S", "N5H4S")],
    "Trane": [("4TTR4", "5TTR4"), ("4TWR4", "5TWR4")], "American Standard": [("4A7A4", "5A7A4"), ("4A6H4", "5A6H4")],
    "Rheem": [("RA14AZ", "RA14AY"), ("RP14AZ", "RP14AY")], "Lennox": [("ML14XC1", "ML14KC1"), ("ML14XP1", "ML14KP1")],
    "York": [("YCE", "YC4"), ("YHE", "YH4")],
}


def _supplier_rep(name: str) -> tuple[str, str]:
    if name in KNOWN_REPS:
        return KNOWN_REPS[name]
    n = int(next(i for i, s in _erp().suppliers.items() if s["name"] == name)[-3:])
    rep = f"{FIRST_NAMES[n % len(FIRST_NAMES)]} {LAST_NAMES[n % len(LAST_NAMES)]}"
    return rep, f"{rep.lower().replace(' ', '.')}@{_slugify(name).replace('-', '')}.example"


def _internal(name: str) -> tuple[str, str]:
    return name, f"{name.lower().replace(' ', '.')}@graph-distributor.example"


def _workday(day: date) -> date:
    """The day itself, or the Monday after a weekend."""
    return day + timedelta(days=7 - day.weekday() if day.weekday() > 4 else 0)


def _write_thread(rng: random.Random, out_dir: Path, sender: tuple[str, str], receiver: tuple[str, str], company: str, on: date, slug: str,
                  subject: str, messages: list[str], extra: dict[str, Any]) -> Path:
    """Write an email thread. The two sides take turns, one to three days apart."""
    on = _workday(on)
    name = f"{_slugify(company)}-{on}-{slug}"
    parts = [f"# {subject}\n"]
    sent = on
    for i, text in enumerate(messages):
        (a, a_mail), (b, b_mail) = (sender, receiver) if i % 2 == 0 else (receiver, sender)
        parts.append(
            f"**From:** {a} <{a_mail}>\n**To:** {b} <{b_mail}>\n**Date:** {sent} {rng.randint(7, 17):02d}:{rng.randint(0, 59):02d} EST\n"
            f"**Subject:** {'Re: ' if i else ''}{subject}\n\n{text}\n\n{a}{f', {company}' if (a, a_mail) == sender else ''}\n"
        )
        sent = _workday(sent + timedelta(days=rng.randint(1, 3)))
    meta = {"source_id": f"email-{name}", "type": "email", "bucket": "emails", "title": f"{company}: {subject}", "issuer": company,
            **extra, "doc_date": on, "license": "synthetic-internal"}
    return _write_markdown(out_dir / f"{name}.md", meta, "\n---\n\n".join(parts))


def _price_letters(rng: random.Random, out_dir: Path) -> list[Path]:
    """One letter per supplier and effective date, from the ERP's price changes."""
    erp = _erp()
    hand_authored = {(date(2025, 2, 1), "Lennox"), (date(2025, 3, 17), "Carrier")}
    letters: dict[tuple, list] = {}
    for c in erp.changes.itertuples():
        if (c.effective_date, c.manufacturer) not in hand_authored:
            letters.setdefault((c.effective_date, erp.supplier_of[c.manufacturer]["name"], c.note), []).append(c)
    major = {k: v for k, v in letters.items() if v[0].manufacturer in MAJOR_MAKERS}
    others = [k for k in letters if k not in major]
    chosen = major | {k: letters[k] for k in rng.sample(others, 26)}

    paths = []
    for (effective, supplier, note), changes in sorted(chosen.items(), key=lambda kv: kv[0]):
        makers = sorted({c.manufacturer for c in changes})
        before = effective - timedelta(days=1)
        rows = []
        for c in changes:
            on_sale = [s for s in erp.find(c.category, None, c.manufacturer, None, effective) if erp.price(s, before) != erp.price(s, effective)]
            rows += [(c, s) for s in rng.sample(on_sale, min(len(on_sale), max(1, 6 // len(changes))))]
        rng.shuffle(rows)
        rows = rows[:7]
        names = makers[0] if len(makers) == 1 else ", ".join(makers[:-1]) + " and " + makers[-1]
        kinds = sorted({PLURALS[c.category] for c in changes})
        scope = f"{names} {' and '.join(kinds)}" if len(kinds) <= 2 else f"{names} products"
        table = f"| Model | Item | List before | List from {effective} | Change |\n|---|---|---|---|---|\n"
        table += "\n".join(f"| {s['mfr_part_number']} | {s['name']} | ${erp.price(s, before):,.2f} | ${erp.price(s, effective):,.2f} | {c.pct_change:g}% |" for c, s in rows)
        percents = sorted({c.pct_change for c in changes})
        size = f"The increase is **{percents[0]:g}%**" if len(percents) == 1 else f"Increases are between **{percents[0]:g}%** and **{percents[-1]:g}%**"
        n = rng.randrange(len(PRICE_REPLIES))
        messages = [
            f"{rng.choice(PRICE_OPENERS).format(scope=scope, effective=effective)}\n\n{size}. Reason: {note.lower()}. Sample items:\n\n{table}\n\n{rng.choice(PRICE_TERMS)}",
            PRICE_REPLIES[n].format(effective=effective), PRICE_FOLLOW_UPS[n],
        ][: rng.choice([1, 1, 2, 3])]
        paths.append(_write_thread(
            rng, out_dir, _supplier_rep(supplier), _internal("Jenna Reed"), supplier, max(date(2023, 12, 18), effective - timedelta(days=rng.randint(28, 45))),
            f"price-increase-{_slugify(makers[0])}", f"{names} price change effective {effective}", messages, {"manufacturer": makers[0]},
        ))
    return paths


def _discontinuations(rng: random.Random, out_dir: Path) -> list[Path]:
    erp = _erp()
    paths = []
    for mfr, lines in REPLACED_LINES.items():
        on = date(2024, 9, 9) + timedelta(days=rng.randint(0, 90))
        rows, gas = [], ""
        for (old_line, new_line), category in zip(lines, ["AirConditioner", "HeatPump"], strict=True):
            models = erp.find(category, None, mfr)
            new = {s["capacity_tons"]: s for s in models if s["mfr_part_number"].startswith(new_line)}
            for old in models:
                if old["mfr_part_number"].startswith(old_line) and old["capacity_tons"] in new:
                    s = new[old["capacity_tons"]]
                    gas = s["refrigerant"]
                    rows.append(f"| {old['capacity_tons']:g} | {old['mfr_part_number']} | ${erp.price(old, on):,.2f} | {s['mfr_part_number']} | ${erp.price(s, on):,.2f} |")
        n = rng.randrange(len(DISCONTINUED_REPLIES))
        table = f"| Tons | R-410A model | List | {gas} model | List |\n|---|---|---|---|---|\n" + "\n".join(rows)
        messages = [f"{rng.choice(DISCONTINUED).format(mfr=mfr, gas=gas)}\n\n{table}", DISCONTINUED_REPLIES[n].format(gas=gas), DISCONTINUED_FOLLOW_UPS[n]]
        supplier = erp.supplier_of[mfr]["name"]
        paths.append(_write_thread(
            rng, out_dir, _supplier_rep(supplier), _internal("Jenna Reed"), supplier, on, f"{_slugify(mfr)}-r-410a-models-replaced",
            f"{mfr}: R-410A models replaced by {gas}", messages[: rng.choice([1, 3])], {"manufacturer": mfr, "refrigerants": ["R-410A", gas]},
        ))
    return paths


def _routine_supplier_mail(rng: random.Random, out_dir: Path, count: int) -> list[Path]:
    erp = _erp()
    makers = sorted(erp.supplier_of)
    pairs = [(m, c) for m in makers for c in sorted({s["category"] for s in erp.skus if s["manufacturer"] == m}) if c != "Refrigerant"]
    paths = []
    for i, (mfr, category) in enumerate(rng.sample(pairs, count)):
        slug, months, subject, exchanges = SUPPLIER_EMAILS[i % len(SUPPLIER_EMAILS)]
        if slug == "allocation-notice" and category in ("Furnace", "GasIgnition"):
            months = (9, 10, 11)
        on = date(rng.choice([2024, 2025, 2026]), rng.choice(months or range(1, 13)), rng.randint(1, 20))
        if mfr == "Lennox" and on < date(2025, 7, 1):  # the hand-authored thread covers this period
            on = on.replace(year=2026)
        supplier = erp.supplier_of[mfr]
        model = _choose(rng, erp.find(category, None, mfr, None, on))
        low = rng.choice([25_000, 50_000, 75_000, 100_000])
        fields = {
            "category": PLURALS[category], "mfr": mfr, "model": f"{model['mfr_part_number']} ({model['name']})", "price": erp.price(model, on),
            "normal": supplier["lead_time_days"], "weeks": supplier["lead_time_days"] // 7 + rng.randint(3, 8), "later": on + timedelta(days=rng.randint(25, 75)),
            "share": rng.choice([60, 70, 75, 80, 85]), "days": rng.randint(3, 12), "qty": rng.randint(6, 90), "city": rng.choice(list(BRANCHES.values())),
            "half": f"{'first' if on.month < 7 else 'second'} half of {on.year}", "r1": rng.choice([1, 1.5, 2]), "r2": rng.choice([2.5, 3, 4]), "t1": low, "t2": low * 3,
        }
        body, reply = rng.choice(exchanges)
        messages = [f"Hi {'Jenna' if rng.random() < 0.7 else 'team'},\n\n" + body.format(**fields)]
        if rng.random() < 0.45:
            messages.append(reply.format(**fields | {"model": model["mfr_part_number"]}))
        paths.append(_write_thread(
            rng, out_dir, _supplier_rep(supplier["name"]), _internal("Jenna Reed"), supplier["name"], on, f"{_slugify(mfr)}-{slug}",
            subject.format(**fields), messages, {"manufacturer": mfr, "category": category},
        ))
    return paths


def _customer_mail(rng: random.Random, out_dir: Path, count: int) -> list[Path]:
    erp = _erp()
    paths = []
    for i in range(count):
        slug, subject, part_kind, body, reply = CUSTOMER_EMAILS[i % len(CUSTOMER_EMAILS)]
        on = date(2025, 1, 6) + timedelta(days=rng.randint(0, 690))
        if slug == "r-410a-units-remaining":
            on = date(2026, 2, 2) + timedelta(days=rng.randint(0, 90))
        customer = _choose_customer(rng, on)
        part = _choose(rng, erp.find(*part_kind, None, None, on))
        fields = {
            "units": rng.choice([24, 36, 48, 60, 96, 120]), "qty": rng.randint(4, 15), "city": customer["city"], "branch": BRANCHES[customer["primary_warehouse_id"]],
            "pn": f"{part['manufacturer']} {part['mfr_part_number']}", "price": erp.price(part, on), "tier": customer["price_tier"],
            "limit": customer["credit_limit"], "opened": customer["account_opened"].year, "later": on + timedelta(days=rng.randint(30, 60)),
        }
        contact = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        domain = _slugify(customer["name"]).replace("-", "")
        messages = [f"Hello,\n\n{body.format(**fields)}\n\nAccount {customer['id']}, {customer['name']}", reply.format(**fields)]
        paths.append(_write_thread(
            rng, out_dir, (contact, f"{contact.split()[0].lower()}@{domain}.example"), _internal(rng.choice(BUYERS)), customer["name"], on, slug,
            subject.format(**fields), messages, {"category": part["category"]},
        ))
    return paths


def gen_emails(rng: random.Random, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = _price_letters(rng, out_dir) + _discontinuations(rng, out_dir) + _routine_supplier_mail(rng, out_dir, 48) + _customer_mail(rng, out_dir, 24)
    for supplier, on, slug, subject, gas, body, reply in REFRIGERANT_EMAILS:
        messages = [f"Hi Jenna,\n\n{body}"] + ([reply] if reply else [])
        paths.append(_write_thread(rng, out_dir, _supplier_rep(supplier), _internal("Jenna Reed"), supplier, date.fromisoformat(on), slug, subject,
                                   messages, {"refrigerants": [gas], "category": "Refrigerant"}))
    for on, slug, sender, to, subject, body, reply in INTERNAL_EMAILS:
        paths.append(_write_thread(rng, out_dir, _internal(sender), (to, f"{to}@graph-distributor.example"), "Internal", date.fromisoformat(on), slug,
                                   subject, [f"All,\n\n{body}", reply], {}))
    return paths


# ----- Generated service tickets -------------------------------------------

def _choose_customer(rng: random.Random, on: date) -> dict:
    """A customer whose account is open on the date, larger ones more often."""
    customers = _erp().customers
    while True:
        c = rng.choices(customers, cum_weights=_customer_weights())[0]
        if c["first_day"] <= _day(on) <= c["last_day"]:
            return c


@lru_cache(maxsize=1)
def _customer_weights() -> list[float]:
    return list(accumulate(c["size"] ** 0.5 for c in _erp().customers))


def _season_weight(season: str, month: int) -> float:
    in_season = {"cooling": month in (4, 5, 6, 7, 8, 9), "heating": month in (10, 11, 12, 1, 2, 3), "flat": True}[season]
    return 1.0 if in_season else 0.12 if season == "cooling" else 0.02


def _warranty_ticket(rng: random.Random, on: date) -> dict[str, Any]:
    erp = _erp()
    customer = _choose_customer(rng, on)
    brand = list(BRAND_SHARE)[customer["brand"]] if rng.random() < 0.7 else rng.choices(list(BRAND_SHARE), list(BRAND_SHARE.values()))[0]
    scenarios = [w for w in WARRANTY if w[2] != "A2L" or on.year > 2024]
    _, category, gas, fault, part_category, part_type, symptoms, findings = rng.choices(
        scenarios, [_season_weight(w[0], on.month) for w in scenarios])[0]
    # Parts last from days to years. A2L units can only have been installed since late 2024.
    months = min(rng.choice([1, 3, 6, 11, 14, 20, 27, 38, 52, 70]), (on - date(2024, 11, 1)).days // 30 if gas else 99)
    installed = on - timedelta(days=30 * max(months, 1))
    if gas is None and category != "Furnace":
        gas = A2L if installed >= date(2025, 1, 1) and rng.random() < 0.75 else "R-410A"
    else:
        gas = A2L if gas else None
    unit = _choose(rng, erp.find(category, None, brand, gas, installed))
    parts = [p for p in erp.find(part_category, part_type, None if part_category == "Compressor" else brand, None, on)
             if not p["refrigerant"] or p["refrigerant"] == unit["refrigerant"]]
    if part_category == "Compressor":  # names read "Copeland 31K BTU ... 208/230-1": within 3K of the unit, single-phase
        parts = [p for p in parts if "208/230-1" in p["name"] and abs(int(p["name"].split()[1].rstrip("K")) - unit["capacity_tons"] * 12) <= 3]
    if not parts:  # for example, no A2L scroll compressors in the catalog yet
        return _warranty_ticket(rng, on)
    mfd = rng.choice([30, 35, 40, 45, 50])
    fields = {
        "low": f"{mfd * rng.uniform(0.3, 0.85):.1f}", "mfd": mfd, "amps": round(rng.uniform(1.8, 3.9), 1), "suction": rng.randint(68, 94), "superheat": rng.randint(31, 48),
        "months": months, "drop": rng.randint(8, 60), "static": round(rng.uniform(0.4, 0.95), 2), "delta": rng.randint(5, 14), "draft": f"-{rng.uniform(0.3, 1.1):.2f}",
        "ua": round(rng.uniform(0.2, 0.9), 1), "rise": rng.randint(38, 60), "inlet": round(rng.uniform(5.5, 8.5), 1), "lra": rng.randint(70, 160),
    }
    part = unit if part_category == category else _choose(rng, parts)  # a coil is replaced with the same model
    code = rng.choice(FAULT_CODES[brand][fault].split(" or ")) if fault and brand in FAULT_CODES else None
    notes = f"{rng.choice(symptoms)}. Installed {installed:%Y-%m}. {rng.choice(findings).removesuffix('.')}. Replaced with {part['mfr_part_number']}. {rng.choice(WARRANTY_OUTCOMES)}"
    return {"customer_id": customer["id"], "equipment_model": unit["mfr_part_number"], "manufacturer": brand, "warehouse": customer["primary_warehouse_id"],
            "notes": notes.format(**fields), "fault_code": code, "parts_used": part["id"]}


def _counter_ticket(rng: random.Random, on: date) -> dict[str, Any]:
    erp = _erp()
    customer = _choose_customer(rng, on)
    open_scenarios = [c for c in COUNTER if erp.find(c[1], c[2], None, c[3], on)]
    _, category, sub_type, gas, texts = rng.choices(open_scenarios, [_season_weight(c[0], on.month) for c in open_scenarios])[0]
    shortage = date(2025, 5, 1) <= on < date(2025, 10, 1)
    notes = rng.choice([t for t in texts if shortage or "supply is short" not in t])
    brand = list(BRAND_SHARE)[customer["brand"]]
    pool = erp.find(category, sub_type, brand, gas, on) or erp.find(category, sub_type, None, gas, on)
    part = _choose(rng, pool)
    record = {"customer_id": customer["id"], "manufacturer": part["manufacturer"], "warehouse": customer["primary_warehouse_id"],
              "notes": f"{rng.choice(OPENERS)} " + notes.format(part=f"{part['manufacturer']} {part['mfr_part_number']}", qty=rng.choice([2, 2, 3, 4, 5, 6, 10, 12]),
                                                                weeks=rng.randint(2, 6)) + "."}
    return record | ({"equipment_model": part["mfr_part_number"]} if category in EQUIPMENT else {"parts_used": part["id"]})


def gen_tickets(rng: random.Random, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for year in (2024, 2025, 2026):
        for quarter in (1, 2, 3, 4):
            for kind, prefix, make, count in [("warranty-claims", "WC", _warranty_ticket, 38), ("counter-notes", "CN", _counter_ticket, 38)]:
                start = date(year, quarter * 3 - 2, 3)
                days = sorted(rng.randint(0, 80) for _ in range(count + rng.randint(-5, 5)))
                records = []
                for i, offset in enumerate(days, 1):
                    on = start + timedelta(days=offset)
                    record = {"ticket_id": f"{prefix}-{year}Q{quarter}-{i:03d}", "date": on.isoformat()} | make(rng, on)
                    records.append({k: v for k, v in record.items() if v is not None})
                slug = f"{kind}-{year}-q{quarter}"
                path = out_dir / f"{slug}.jsonl"
                path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
                _write_sidecar(path, {
                    "source_id": f"ticket-{slug}", "type": "ticket", "bucket": "tickets", "title": f"{kind.replace('-', ' ').capitalize()}, {year} Q{quarter}",
                    "issuer": "Internal", "doc_date": records[-1]["date"], "record_count": len(records), "license": "synthetic-internal",
                })
                paths.append(path)
    return paths


# ----- Generated spec CSVs -------------------------------------------------

PRICE_BOOK_DATE = END_DATE
MAX_ROWS = 28  # a longer table would not fit in one chunk
MAX_PART_ROWS = 22  # part descriptions are longer


def _tier_prices(sku: dict) -> list[str]:
    kind = 0 if sku["category"] in EQUIPMENT else 2 if sku["category"] == "Refrigerant" else 1
    return [f"{sku['list_price'] * (1 - _TIERS[t][kind]):.2f}" for t in "ABC"]


def gen_specs(rng: random.Random, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    erp = _erp()
    paths: list[Path] = []

    def write(slug: str, title: str, header: list[str], rows: list[list], **extra: Any) -> None:
        path = out_dir / f"{slug}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows([header, *rows])
        _write_sidecar(path, {"source_id": f"spec-{slug}", "type": "csv", "bucket": "specs", "title": title, "issuer": "Distributor", **extra,
                              "doc_date": PRICE_BOOK_DATE.isoformat(), "license": "synthetic-internal"})
        paths.append(path)

    def best(skus: list[dict], count: int = MAX_ROWS) -> list[dict]:
        active = [s for s in skus if s["status"] == "Active"]
        return sorted(sorted(active, key=lambda s: -s["pop"])[:count], key=lambda s: s["mfr_part_number"])

    # Equipment price books, one per brand and type.
    for brand in BRAND_SHARE:
        for category, label in [("AirConditioner", "air conditioners"), ("HeatPump", "heat pumps"), ("Furnace", "furnaces")]:
            rows = [[s["mfr_part_number"], s["refrigerant"] or s["name"].removeprefix(brand + " ").removesuffix(" Gas Furnace"), "" if pd.isna(s["capacity_tons"]) else f"{s['capacity_tons']:g}",
                     f"{s['list_price']:.2f}", *_tier_prices(s)] for s in best(erp.find(category, None, brand))]
            write(f"price-book-{_slugify(brand)}-{_slugify(label)}-2026-12", f"{brand} {label}: price book, December 2026",
                  ["model", "size" if category == "Furnace" else "refrigerant", "tons", "list_price", "tier_a", "tier_b", "tier_c"], rows, manufacturer=brand, category=category)

    # Fast-moving repair parts across makers.
    for category, sub_type, label in SPEC_PARTS:
        rows = [[s["mfr_part_number"], s["name"], f"{s['list_price']:.2f}", _tier_prices(s)[1]] for s in best(erp.find(category, sub_type), MAX_PART_ROWS)]
        write(f"parts-{_slugify(label)}-2026-12", f"{label}: best sellers and prices, December 2026", ["part", "description", "list_price", "tier_b"], rows, category=category)

    # Refrigerant: prices today by brand, and how the standard cylinder has moved.
    gases = [s for s in erp.find("Refrigerant") if s["manufacturer"] == "National"]
    rows = [[s["mfr_part_number"], s["name"], f"{s['list_price']:.2f}", *_tier_prices(s)] for s in gases]
    write("refrigerant-price-sheet-2026-12", "Refrigerant price sheet, December 2026", ["part", "description", "list_price", "tier_a", "tier_b", "tier_c"], rows, category="Refrigerant")
    standard = {}
    for s in gases:  # the first size listed for each gas is the standard cylinder
        standard.setdefault(s["refrigerant"], s)
    rows = [[d.isoformat(), *("" if s["launch"] and s["launch"] > d else f"{erp.price(s, d):.0f}" for s in standard.values())] for d in _GAS_DATES]
    write("refrigerant-price-history-2024-2026", "Refrigerant list price per cylinder, 2024 to 2026",
          ["date", *(s["name"].removeprefix("National ").replace(" Refrigerant", "").removesuffix(" Cylinder") for s in standard.values())], rows, category="Refrigerant")
    return paths


# ---------------------------------------------------------------------------
# Manifest builder
# ---------------------------------------------------------------------------


FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def _parse_frontmatter(text: str) -> dict[str, Any] | None:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None
    return yaml.safe_load(m.group(1))


def build_manifest() -> dict[str, Any]:
    """Walk data/sources/, harvest frontmatter and sidecars, assemble manifest."""
    entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    # Walk every file under data/sources/ except the manifest itself, README,
    # and any sidecar .meta.yaml (those describe other files).
    for path in sorted(SOURCES_DIR.rglob("*")):
        if not path.is_file():
            continue
        if path.name in ("manifest.yaml", "README.md"):
            continue
        if path.name == ".gitkeep":
            continue
        if path.name.endswith(".meta.yaml"):
            continue

        rel = path.relative_to(SOURCES_DIR).as_posix()

        if path.suffix == ".md":
            text = path.read_text(encoding="utf-8")
            fm = _parse_frontmatter(text)
            if fm is None or "source_id" not in fm:
                continue  # skip un-manifested markdown (shouldn't happen)
            entry = {
                "source_id": fm["source_id"],
                "path": rel,
                "type": fm.get("type", "markdown"),
                "bucket": fm.get("bucket", path.parent.name),
                "title": fm.get("title"),
                "issuer": fm.get("issuer"),
                "license": fm.get("license", "synthetic-internal"),
            }
            for opt in (
                "manufacturer", "refrigerants", "regulations", "doc_date",
                "category",
            ):
                if opt in fm:
                    entry[opt] = fm[opt]
        else:
            sidecar = path.parent / f"{path.name}.meta.yaml"
            if not sidecar.exists():
                continue
            fm = yaml.safe_load(sidecar.read_text(encoding="utf-8"))
            entry = {
                "source_id": fm["source_id"],
                "path": rel,
                "type": fm.get("type"),
                "bucket": fm.get("bucket", path.parent.name),
                "title": fm.get("title"),
                "issuer": fm.get("issuer"),
                "license": fm.get("license", "synthetic-internal"),
            }
            for opt in (
                "manufacturer", "refrigerants", "regulations", "doc_date",
                "record_count", "category",
            ):
                if opt in fm:
                    entry[opt] = fm[opt]

        if entry["source_id"] in seen_ids:
            raise ValueError(f"Duplicate source_id: {entry['source_id']} at {rel}")
        seen_ids.add(entry["source_id"])
        entries.append({k: v for k, v in entry.items() if v is not None})

    # Append reference-only real anchors.
    for anchor in REAL_ANCHORS:
        if anchor["source_id"] in seen_ids:
            continue
        entries.append(anchor)

    return {"version": 1, "sources": entries}


def write_manifest(manifest: dict[str, Any]) -> Path:
    path = SOURCES_DIR / "manifest.yaml"
    header = textwrap.dedent("""\
        # Source-corpus manifest.
        #
        # Auto-built by scripts/generate_corpus.py from per-file frontmatter
        # (markdown sources) and per-file .meta.yaml sidecars (jsonl/csv
        # sources). Real public anchors are declared in REAL_ANCHORS within
        # that script and appended with license: reference-only — they are
        # restored by scripts/fetch_anchors.py if missing.
        #
        # To re-build: python scripts/generate_corpus.py --manifest-only

    """)
    body = yaml.safe_dump(manifest, sort_keys=False)
    path.write_text(header + body, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--manifest-only", action="store_true",
                        help="Skip generation; only rebuild manifest from existing files.")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    if not args.manifest_only:
        # Per-generator RNGs derived from the master seed so bumping one
        # generator's count doesn't shift filenames in the others.
        rngs = {name: random.Random(f"{args.seed}:{name}") for name in
                ["tsbs", "sops", "emails", "tickets", "specs"]}

        # Wipe generator-owned files in each bucket before regenerating.
        # Hand-authored files (listed in HAND_AUTHORED) and the real public
        # anchors are preserved.
        anchors = {Path(a["path"]).name for a in REAL_ANCHORS}
        for bucket, keep in HAND_AUTHORED.items():
            wiped = _wipe_generated(SOURCES_DIR / bucket, keep | anchors)
            if not args.quiet and wiped:
                print(f"wiped {wiped} prior-run files from {bucket}/")

        plan = [
            (lambda: gen_tsbs(rngs["tsbs"], SOURCES_DIR / "bulletins"), "TSBs"),
            (lambda: gen_sops(rngs["sops"], SOURCES_DIR / "sops"), "SOPs"),
            (lambda: gen_emails(rngs["emails"], SOURCES_DIR / "emails"), "emails"),
            (lambda: gen_tickets(rngs["tickets"], SOURCES_DIR / "tickets"), "ticket files"),
            (lambda: gen_specs(rngs["specs"], SOURCES_DIR / "specs"), "spec CSVs"),
        ]
        for fn, name in plan:
            paths = fn()
            if not args.quiet:
                print(f"{name}: {len(paths)} files")

    manifest = build_manifest()
    path = write_manifest(manifest)
    if not args.quiet:
        # Bucket breakdown for sanity.
        buckets: dict[str, int] = {}
        for e in manifest["sources"]:
            buckets[e["bucket"]] = buckets.get(e["bucket"], 0) + 1
        print(f"manifest: {len(manifest['sources'])} entries -> {path}")
        for b, n in sorted(buckets.items()):
            print(f"  {b}: {n}")


if __name__ == "__main__":
    main()
