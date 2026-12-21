"""Export a compact, inspectable record from the detailed local parts runs."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ARMS = ("parts_hybrid", "parts_graph")


def locator(ref):
    doc, version, page, line = ref
    return f"{doc}/r{version}/p{page}/L{line}"


def export(source: Path, target: Path):
    target.mkdir(exist_ok=True, parents=True)
    reports = {}
    pairs = []
    groups = []
    for split in ("dev", "test", "vault"):
        stats = json.loads((source / f"{split}.json").read_text(encoding="utf-8"))
        raw = (source / f"{split}.jsonl").read_text(encoding="utf-8")
        rows = [json.loads(line) for line in raw.splitlines()]
        if stats["split"] != split or len({r["expected"]["id"] for r in rows}) != len(rows):
            raise ValueError(f"Wrong split or duplicate case in {split}")
        for mode in ARMS:
            expected = stats["all"][mode]["matched"]
            if [sum(pair[mode]["correct"] for pair in rows), len(rows)] != expected:
                raise ValueError(f"Summary mismatch for {split}/{mode}")
        reports[split] = {k: v for k, v in stats.items() if not k.startswith("by_")}
        for group in ("by_family", "by_status", "by_scenario"):
            for name, result in stats[group].items():
                line = {"split": split, "group": group[3:], "name": name}
                for arm in ARMS:
                    for metric in ("matched", "all_required", "correct_review", "unsupported"):
                        n, d = result[arm][metric]
                        line[arm[6:] + "_" + metric] = n
                        line[arm[6:] + "_" + metric + "_total"] = d
                line.update(result["paired"])
                groups.append(line)
        for pair in rows:
            case = pair["expected"]
            line = {
                "split": split,
                "case": case["id"],
                "task": case["task"],
                "expected": case["reason"],
                "required": " ".join(map(locator, case["required"])),
            }
            for mode in ARMS:
                arm = mode[6:]
                r = pair[mode]
                line[arm + "_reason"] = r["reason"]
                line[arm + "_matched"] = int(r["correct"])
                line[arm + "_unsupported"] = int(r["unsupported"])
                line[arm + "_proof"] = int(r["complete"]) if case["required"] else ""
                line[arm + "_missing"] = " ".join(map(locator, r["missing"]))
                line[arm + "_invalid"] = " ".join(map(locator, r["invalid"]))
                line[arm + "_ms"] = r["latency_ms"]
            pairs.append(line)
    if len({r["code_sha256"] for r in reports.values()}) != 1:
        raise ValueError("Do not combine different candidate hashes.")
    for name, table in (("pairs", pairs), ("breakouts", groups)):
        with (target / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    (target / "summary.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(pairs)} paired cases and {len(groups)} breakouts to {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(".graph-local/results"))
    parser.add_argument("--output", type=Path, default=Path(".graph-local/review"))
    args = parser.parse_args()
    export(args.input, args.output)
