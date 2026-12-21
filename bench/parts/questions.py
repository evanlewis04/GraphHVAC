"""Independent desk decisions, manually keyed to printed lines, never inferred from edges."""

from __future__ import annotations

import csv
from pathlib import Path

from .corpus import Family

CASES = Path(__file__).with_name("cases.csv")


def questions(family: Family):
    f = family
    with CASES.open(encoding="utf-8") as stream:
        cases = list(csv.DictReader(stream))
    with CASES.with_name("shared.csv").open(encoding="utf-8") as stream:
        extra = next(row for row in csv.DictReader(stream) if row["maker"] == f.maker)
    cases.append(
        {
            **extra,
            "scenario": "shared_number",
            "variants": "*",
            "task": "buy",
            "part": "COMMON-5",
            "model": "model",
            "branch": "home",
            "via": "",
            "day": "2026-07-14",
            "required": "Z1.1.110 " + extra["required"],
        }
    )
    for row in cases:
        if row["variants"] != "*" and f.variant not in row["variants"]:
            continue
        part = row["part"] if "-" in row["part"] else f"{f.code}-{row['part']}"
        model = getattr(f, row["model"], "")
        branch = getattr(f, row["branch"], "")
        vendor = getattr(f, row["via"], "")
        when = " as of " + row["day"] if row["day"] else ""
        via = f" from supplier {vendor}" if vendor else ""
        if row["task"] == "stock":
            prompt = (
                f"How many units of part {part} from manufacturer {f.maker} were in "
                f"stock at branch {branch}{via}{when}?"
            )
        elif row["task"] == "fit":
            prompt = f"Does manufacturer {f.maker} part {part} fit model {model}{when}?"
        else:
            prompt = {
                "1": (
                    f"Manufacturer {f.maker} part {part} is backordered. Which official "
                    f"substitute fits model {model} and can branch {branch} buy it{via}{when}?"
                ),
                "2": (
                    f"Branch {branch} needs a replacement{via} for backordered part {part} "
                    f"from manufacturer {f.maker}. What fits model {model}{when}?"
                ),
                "3": (
                    f"For model {model}, can branch {branch} order an approved substitute{via} "
                    f"for part {part} by manufacturer {f.maker}{when}?"
                ),
                "4": (
                    f"Backorder at branch {branch}. Manufacturer {f.maker}, model {model}, "
                    f"part {part}. What replacement can we buy{via}{when}?"
                ),
            }[f.variant]
        required = []
        for token in row["required"].split():
            key, page, line = token.split(".")
            required.append((f"{f.maker}-{key[0]}", int(key[1:]), int(page), line))
        yield {
            "id": f"{f.maker}/{row['scenario']}",
            "family": f.maker,
            "question": prompt,
            "task": row["task"],
            "scenario": row["scenario"],
            "status": row["status"],
            "reason": row["reason"],
            "part": f"{f.code}-{row['candidate']}" if row["candidate"] else None,
            "supplier": getattr(f, row["seller"], None),
            "units": int(row["units"]) if row["units"] else None,
            "required": required,
        }
