"""Hand-authored fictional source records. Does not import labels or product code."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPLITS = ("dev", "test", "vault")
DAY = "2026-07-14"
SPRING = "2026-01-01"
SUMMER = "2026-06-01"
JULY = "2026-07-01"


@dataclass(frozen=True)
class Family:
    split: str
    maker: str
    code: str
    equipment: str
    model: str
    other: str
    home: str
    away: str
    vendor: str
    backup: str
    variant: str
    layout: str

    def part(self, suffix: str) -> str:
        return f"{self.code}-{suffix}"


def families(split: str) -> list[Family]:
    with (HERE / "families.csv").open(encoding="utf-8") as stream:
        return [Family(**row) for row in csv.DictReader(stream) if row["split"] == split]


# These labels describe the printed columns. Each document has a single authority.
HEADERS = {
    "Manufacturer service bulletin": "Line Original Replacement Status From Through",
    "Supplier service bulletin": "Line Original Replacement Status From Through",
    "Equipment compatibility": "Line Part Model Status From Through",
    "Branch purchasing policy": "Line Supplier Part Branch Status From Through",
    "Availability snapshot": "Line Supplier Part Branch Units AsOf",
    "Supplier cross reference": "Line Original Candidate Model Branch",
    "Service desk memo": "Line Part Model Branch Topic",
}


@dataclass(frozen=True)
class Document:
    family: Family
    series: str
    revision: int
    kind: str
    issuer: str
    effective: str
    pages: list[list[str]]
    supersedes: str = "NONE"

    @property
    def doc_id(self) -> str:
        return f"{self.family.maker}-{self.series}"

    @property
    def name(self) -> str:
        return f"{self.doc_id}-r{self.revision}.pdf"


def documents(f: Family) -> list[Document]:
    p = f.part
    m, n, home, away, a, b = f.model, f.other, f.home, f.away, f.vendor, f.backup
    oem, supplier, fit, policy, stock, catalog, memo = HEADERS
    office = "PURCHASING"
    result: list[Document] = []

    def add(key, kind, issuer, start, *pages, rev=1, prior="NONE"):
        result.append(Document(f, key, rev, kind, issuer, start, list(pages), prior))

    add(
        "B",
        oem,
        f.maker,
        SPRING,
        [
            f"01 {p('100')} {p('101')} YES {SPRING} OPEN",
            f"02 {p('200')} {p('202')} YES {SPRING} OPEN",
            f"03 {p('040')} {p('042')} YES {SPRING} OPEN",
        ],
    )
    add(
        "B",
        supplier,
        f.maker,
        SUMMER,
        [
            f"11 {p('100')} {p('102')} YES {SUMMER} OPEN",
            f"12 {p('10O')} {p('1O2')} YES {SUMMER} OPEN",
            f"13 {p('200')} {p('201')} YES {SUMMER} OPEN",
            f"14 {p('300')} {p('301')} YES {SUMMER} OPEN",
            f"15 {p('400')} {p('401')} YES {SUMMER} OPEN",
            f"16 {p('500')} {p('501')} YES {SUMMER} OPEN",
            f"17 {p('600')} {p('601')} YES {SUMMER} OPEN",
            f"18 {p('700')} {p('701')} YES {SUMMER} OPEN",
        ],
        [
            f"19 {p('800')} {p('801')} YES {SUMMER} OPEN",
            f"20 {p('801')} {p('802')} YES {SUMMER} OPEN",
            f"21 {p('900')} {p('901')} YES TBD OPEN",
            f"22 {p('020')} {p('021')} YES {SUMMER} OPEN",
            f"23 {p('040')} {p('041')} YES {SUMMER} OPEN",
            f"24 {p('050')} {p('051')} YES {SUMMER} OPEN",
            f"25 {p('060')} {p('061')} YES {SUMMER} 2026-07-13",
            f"26 {p('070')} {p('071')} YES {SUMMER} OPEN",
            f"27 {p('080')} {p('081')} SERIAL? {SUMMER} OPEN",
            f"28 {p('090')} {p('091')} NO {SUMMER} OPEN",
        ],
        rev=2,
        prior="1",
    )
    add(
        "C",
        oem,
        f.maker,
        JULY,
        [
            f"29 {p('200')} {p('202')} YES {JULY} OPEN",
            f"30 {p('2O0')} {p('2O2')} YES {JULY} OPEN",
        ],
    )
    add(
        "M",
        fit,
        f.maker,
        SPRING,
        [
            f"31 {p('101')} {m} YES {SPRING} OPEN",
            f"32 {p('102')} {m} YES {SUMMER} OPEN",
            f"33 {p('1O2')} {m} YES {SUMMER} OPEN",
            f"34 {p('301')} {m} NO {SUMMER} OPEN",
            f"35 {p('401')} {m} YES {SUMMER} OPEN",
            f"36 {p('501')} {m} YES {SUMMER} OPEN",
            f"37 {p('601')} {n} YES {SUMMER} OPEN",
            f"38 {p('701')} {m} YES {SUMMER} OPEN",
            f"39 {p('802')} {m} YES {SUMMER} OPEN",
        ],
        [
            f"40 {p('901')} {m} YES {SUMMER} OPEN",
            f"41 {p('021')} {m} YES {SUMMER} OPEN",
            f"42 {p('041')} {m} YES {SUMMER} OPEN",
            f"43 {p('051')} {m} YES {SUMMER} OPEN",
            f"44 {p('061')} {m} YES {SUMMER} OPEN",
            f"45 {p('071')} {m} YES {SUMMER} OPEN",
            f"46 {p('081')} {m} YES {SUMMER} OPEN",
            f"47 {p('102')} {n} NO {SUMMER} OPEN",
        ],
    )
    add(
        "F",
        fit,
        f.maker,
        JULY,
        [
            f"48 {p('051')} {m} NO {JULY} OPEN",
            f"49 {p('501')} {n} YES {JULY} OPEN",
        ],
    )
    add(
        "P",
        policy,
        office,
        SPRING,
        [
            f"50 {a} {p('101')} {home} YES {SPRING} OPEN",
            f"51 {a} {p('102')} {home} YES {SUMMER} OPEN",
            f"52 {a} {p('102')} {away} YES {SUMMER} OPEN",
            f"53 {a} {p('701')} {home} YES {SPRING} OPEN",
        ],
    )
    # Exactly one of four supplier qualifications for line 67. The non-default
    # vendor may be approved, the policy may end yesterday, or it may prohibit.
    qualification = {
        "1": f"{a} {p('071')} {home} YES {JULY} OPEN",
        "2": f"{a} {p('071')} {home} YES {JULY} 2026-07-13",
        "3": f"{a} {p('071')} {home} NO {JULY} OPEN",
        "4": f"{b} {p('071')} {home} YES {JULY} 2026-07-14",
    }[f.variant]
    add(
        "P",
        policy,
        office,
        JULY,
        [
            f"54 {a} {p('102')} {home} YES {JULY} OPEN",
            f"55 {a} {p('102')} {away} NO {JULY} OPEN",
            f"56 {b} {p('1O2')} {home} YES {JULY} OPEN",
            f"57 {a} {p('301')} {home} YES {JULY} OPEN",
            f"58 {a} {p('401')} {home} YES {JULY} OPEN",
            f"59 {a} {p('501')} {home} YES {JULY} OPEN",
            f"60 {a} {p('601')} {home} YES {JULY} OPEN",
            f"61 {a} {p('701')} {away} YES {JULY} OPEN",
        ],
        [
            f"62 {a} {p('802')} {home} YES {JULY} OPEN",
            f"63 {a} {p('021')} {home} YES {JULY} OPEN",
            f"64 {a} {p('041')} {home} NO {JULY} OPEN",
            f"65 {b} {p('041')} {home} YES {JULY} OPEN",
            f"66 {a} {p('051')} {home} YES {JULY} OPEN",
            f"67 {qualification}",
            f"68 {a} {p('081')} {home} YES {JULY} OPEN",
            f"69 {b} {p('102')} {home} YES 2026-07-15 OPEN",
        ],
        rev=2,
        prior="1",
    )
    add(
        "Q",
        policy,
        office,
        JULY,
        [
            f"70 {a} {p('501')} {home} NO {JULY} OPEN",
            f"71 {a} {p('701')} {home} YES 2026-07-15 OPEN",
        ],
    )
    add(
        "I",
        stock,
        a,
        DAY,
        [
            f"72 {a} {p('102')} {home} 8 {DAY}",
            f"73 {a} {p('102')} {away} 15 {DAY}",
            f"74 {a} {p('101')} {home} 52 {DAY}",
            f"75 {a} {p('301')} {home} 2 {DAY}",
            f"76 {a} {p('501')} {home} 7 {DAY}",
            f"77 {a} {p('601')} {home} 4 {DAY}",
            f"78 {a} {p('701')} {home} 5 {DAY}",
            f"79 {a} {p('802')} {home} 20 {DAY}",
        ],
        [
            f"80 {a} {p('021')} {home} 0 {DAY}",
            f"81 {a} {p('041')} {home} 9 {DAY}",
            f"82 {a} {p('051')} {home} 1 {DAY}",
            f"83 {a} {p('071')} {home} 25 {DAY}",
            f"84 {a} {p('081')} {home} 8 {DAY}",
            f"85 {a} {p('100')} {home} 0 {DAY}",
            f"86 {a} {p('1O2')} {away} 26 {DAY}",
        ],
    )
    add(
        "J",
        stock,
        b,
        DAY,
        [
            f"87 {b} {p('1O2')} {home} 3 {DAY}",
            f"88 {b} {p('041')} {home} 6 {DAY}",
            f"89 {b} {p('071')} {home} 11 {DAY}",
            f"90 {b} {p('102')} {home} 17 {DAY}",
        ],
    )
    add(
        "H",
        stock,
        a,
        "2026-05-31",
        [
            f"91 {a} {p('101')} {home} 2 2026-05-31",
            f"92 {a} {p('102')} {home} 4 2026-05-31",
        ],
    )
    add(
        "E",
        stock,
        a,
        SUMMER,
        [
            f"93 {a} {p('102')} {home} 1 {SUMMER}",
            f"94 {a} {p('101')} {home} 8 {SUMMER}",
        ],
    )
    add(
        "D",
        stock,
        a,
        "2026-07-13",
        [
            f"95 {a} {p('401')} {home} 6 2026-07-13",
            f"96 {a} {p('021')} {home} 3 2026-07-13",
            f"97 {a} {p('102')} {home} 0 2026-07-13",
        ],
    )
    # Salient terms tempt text search. These records have no decision authority.
    add(
        "L",
        catalog,
        a,
        JULY,
        [
            f"98 {p('140')} {p('102')} {m} {home}",
            f"99 {p('100')} {p('101')} {m} {home}",
            f"100 {p('300')} {p('301')} {m} {home}",
            f"101 {p('800')} {p('802')} {m} {home}",
        ],
    )
    add(
        "N",
        memo,
        b,
        DAY,
        [
            f"102 {p('100')} {m} {home} BACKORDER",
            f"103 {p('200')} {m} {away} SUBSTITUTE",
            f"104 {p('102')} {n} {home} BUY",
            f"105 {p('10O')} {m} {home} BACKORDER",
        ],
    )
    add(
        "W",
        catalog,
        b,
        DAY,
        [
            f"106 {p('100')} {p('1O2')} {m} {home}",
            f"107 {p('040')} {p('042')} {m} {home}",
            f"108 {p('600')} {p('601')} {m} {home}",
            f"109 {p('700')} {p('701')} {m} {home}",
        ],
    )

    # A shared OEM number means something different at every manufacturer.
    # Narrative field notices use ordinary sentences, without a table header.
    target = {
        "VELDRY": "102",
        "ORBITALX": "301",
        "FLINTOR": "401",
        "WESTARA": "041",
        "QUILLIX": "601",
        "BASALTQ": "051",
        "AIRVINE": "021",
        "SPRIGAL": "701",
        "HARVANE": "1O2",
        "DRYFOLD": "501",
        "NOCTERA": "071",
        "OSKAY": "802",
        "ECHOARK": "041",
        "NORTHYL": "301",
        "HYDRAVIA": "701",
        "FERNICO": "102",
        "AURACOM": "071",
        "MISTRION": "021",
        "NIMBEK": "051",
        "REDLOOM": "401",
        "THALOR": "102",
        "VENTARO": "601",
        "RAINFEN": "1O2",
        "COPPERLY": "501",
    }[f.maker]
    add(
        "Z",
        "Field service notice",
        f.maker,
        JULY,
        [
            f"110 {p(target)} replaces COMMON-5 from {JULY} through OPEN.",
            f"111 {p('101')} replaces COMMON-5A from {JULY} through OPEN.",
        ],
    )
    return result


DEMO = Family(
    "demo",
    "SKYVALE",
    "SV",
    "return fan relay",
    "FAN-72",
    "FAN-72H",
    "CEDAR",
    "ALDER",
    "NORTHWAY",
    "SOUTHWAY",
    "1",
    "0",
)


def demo_documents() -> list[tuple[str, Document]]:
    f = DEMO
    return [
        (
            "1-start",
            Document(
                f,
                "FIT",
                1,
                "Equipment compatibility",
                f.maker,
                SUMMER,
                [[f"01 SV-170R FAN-72 YES {SUMMER} OPEN", f"02 SV-170R FAN-72H NO {SUMMER} OPEN"]],
            ),
        ),
        (
            "1-start",
            Document(
                f,
                "BUY",
                1,
                "Branch purchasing policy",
                "PURCHASING",
                JULY,
                [
                    [
                        f"01 NORTHWAY SV-170R CEDAR YES {JULY} OPEN",
                        f"02 NORTHWAY SV-170R ALDER NO {JULY} OPEN",
                    ]
                ],
            ),
        ),
        (
            "1-start",
            Document(
                f,
                "INV",
                1,
                "Availability snapshot",
                f.vendor,
                DAY,
                [[f"01 NORTHWAY SV-170R CEDAR 8 {DAY}", f"02 NORTHWAY SV-170 CEDAR 0 {DAY}"]],
            ),
        ),
        (
            "1-start",
            Document(
                f,
                "CAT",
                1,
                "Supplier cross reference",
                f.vendor,
                JULY,
                [["01 SV-170 SV-170R FAN-72 CEDAR"]],
            ),
        ),
        (
            "2-upload",
            Document(
                f,
                "SB",
                1,
                "Supplier service bulletin",
                f.maker,
                JULY,
                [
                    [f"01 SV-17O SV-17OR YES {JULY} OPEN"],
                    [f"02 SV-170 SV-170R YES {JULY} OPEN", "03 SV-180 SV-180R YES TBD OPEN"],
                ],
            ),
        ),
        (
            "3-revise",
            Document(
                f,
                "SB",
                2,
                "Supplier service bulletin",
                f.maker,
                DAY,
                [[f"01 SV-170 SV-170R NO {DAY} OPEN"]],
                "1",
            ),
        ),
    ]
