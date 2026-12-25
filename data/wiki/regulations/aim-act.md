---
entity_type: regulations
entity_id: AIM-Act
slug: aim-act
template_version: 2
template_name: regulation.md.j2
last_built: '2026-12-25T18:55:24+00:00'
source_chunks:
- bulletin-epa-aim-act-summary:0000:2219085edc
- bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973
- anchor-epa-aim-act-final-rule:0000:18ad7cac93
- anchor-epa-aim-act-final-rule:0002:04894e7d5f
- anchor-epa-aim-act-final-rule:0003:42a22460b1
- anchor-doe-residential-cac-rule:0076:4071c20474
- bulletin-r-454b-overview:0000:5abf4e6fa7
- anchor-doe-residential-cac-rule:0026:c5f265027a
- anchor-doe-residential-cac-rule:0024:4660750284
- anchor-doe-residential-cac-rule:0131:d372566277
synthesizer: llm
---

# AIM-Act

## Summary

The American Innovation and Manufacturing (AIM) Act was enacted on **December 27, 2020**, authorizing the EPA to address hydrofluorocarbons (HFCs) in three ways: (1) phasing down HFC production and consumption, (2) promulgating regulations to maximize reclamation and minimize releases, and (3) facilitating transition to next-generation technologies through sector-based restrictions [anchor-epa-aim-act-final-rule:0000:18ad7cac93].

The phase-down is measured against a 2011–2013 average consumption baseline. Allowances are auctioned and traded annually; manufacturers must hold allowances to produce or import bulk HFCs [bulletin-epa-aim-act-summary:0000:2219085edc].

| Period    | Allowance vs. Baseline |
|-----------|------------------------|
| 2022–2023 | 90%                    |
| 2024–2028 | 60%                    |
| 2029–2033 | 30%                    |
| 2034–2035 | 20%                    |
| 2036+     | 15%                    |

[bulletin-epa-aim-act-summary:0000:2219085edc]

Separate from the bulk phase-down, the **Technology Transitions Rule** (the final rule published October 2023, updated December 2023) imposes GWP-based restrictions on refrigerants used in *new* equipment by sector [anchor-epa-aim-act-final-rule:0000:18ad7cac93]. The practical effect for distributors: [[refrigerants/r-410a]] (GWP ~2088) is no longer permitted in new residential equipment manufactured from 2025 onward, driving adoption of [[refrigerants/r-454b]] (GWP ~466) and [[refrigerants/r-32]] (GWP ~675) [bulletin-epa-aim-act-summary:0000:2219085edc].

The [[regulations/epa-snap]] program operates in parallel, governing refrigerant approval for specific end uses, but the AIM Act Technology Transitions Rule is the operative restriction on new equipment manufacture [anchor-doe-residential-cac-rule:0024:4660750284].

---

## Effective Dates

**Bulk refrigerant phase-down** began in 2022 and steps down on a fixed schedule through 2036+ [bulletin-epa-aim-act-summary:0000:2219085edc].

**Technology Transitions Rule — manufacture/import restrictions by subsector:**

- **January 1, 2025** — Earliest restrictions take effect. Residential and light-commercial AC and heat pumps: new manufacture restricted to refrigerants with GWP < 700. [[refrigerants/r-410a]] residential/light-commercial equipment manufacture and import prohibited from this date [bulletin-epa-aim-act-summary:0000:2219085edc][bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973].
- **January 1, 2026** — VRF (variable refrigerant flow) GWP < 700 cutoff phases in [bulletin-epa-aim-act-summary:0000:2219085edc].
- **January 1, 2028** — Latest restrictions across all covered sectors take effect [anchor-epa-aim-act-final-rule:0002:04894e7d5f].

**Sales/distribution restrictions** on products containing higher-GWP HFCs take effect **three years after** the applicable manufacture/import restriction date [anchor-epa-aim-act-final-rule:0002:04894e7d5f].

**Reporting** — Annual reporting from manufacturers and importers is required beginning with calendar year 2025 data; first reports due **March 31, 2026** [anchor-epa-aim-act-final-rule:0003:42a22460b1].

**Labeling** — All new RACHP products, components, and systems continuing to use HFCs must be labeled on the same date as the applicable manufacture/import restriction (2025–2028). Replacement components using higher-GWP HFCs must be labeled "for servicing existing equipment only" [anchor-epa-aim-act-final-rule:0003:42a22460b1].

Key operational note: **R-410A inventory in distributor possession at December 31, 2024 may continue to be sold and installed.** Service refills of existing equipment remain legal after the manufacture cutoff [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973].

---

## Affected Equipment

The Technology Transitions Rule covers **products** (factory-charged units, e.g., window ACs, refrigerators, stand-alone ice machines) and **systems** (field-assembled and charged, e.g., mini-splits, supermarket refrigeration). Components used to repair existing RACHP systems are **not** subject to manufacture, import, sale, or distribution restrictions [anchor-epa-aim-act-final-rule:0002:04894e7d5f].

**Primary categories and GWP cutoff dates:**

| Equipment Category | GWP Cutoff | Manufacture/Import Cutoff |
|--------------------|-----------|--------------------------|
| Residential & light-commercial AC/heat pumps | < 700 | January 1, 2025 |
| Variable refrigerant flow (VRF) | < 700 | January 1, 2026 |
| Chillers, industrial process refrigeration | Category-specific | 2025–2027 |

[bulletin-epa-aim-act-summary:0000:2219085edc][anchor-epa-aim-act-final-rule:0002:04894e7d5f]

[[refrigerants/r-410a]] does not qualify under the GWP < 700 threshold. Primary compliant replacements are [[refrigerants/r-454b]] and [[refrigerants/r-32]] [bulletin-epa-aim-act-summary:0000:2219085edc]. OEM transition: [[manufacturers/carrier]], [[manufacturers/trane]], and [[manufacturers/lennox]] have standardized on [[refrigerants/r-454b]] for 2025+ residential lines; [[manufacturers/goodman]] and [[manufacturers/amana]] are primarily on [[refrigerants/r-32]] [bulletin-r-454b-overview:0000:5abf4e6fa7].

For retrofit and service workflow guidance, see [[procedures/r-410a-retrofit-workflow]].
