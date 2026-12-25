---
entity_type: manufacturers
entity_id: Trane
slug: trane
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:55:23+00:00'
source_chunks:
- bulletin-trane-tsb-2026-010-line-set-reuse:0000:a1f046f5d3
- bulletin-trane-tsb-2024-010-txv-sticking:0000:b77e2fe7fc
- bulletin-trane-tsb-2025-011-run-capacitor-tolerance:0000:c7f8f47116
- bulletin-trane-tsb-2025-010-a2l-sensor-setup:0000:733c43a6df
- ticket-warranty-claims-2024-q1#WC-2024Q1-013:0000:bae4d627f3
- ticket-warranty-claims-2024-q3#WC-2024Q3-001:0000:b603eff68e
- bulletin-trane-tsb-2024-002-r-32-launch:0000:d16e4c2761
- ticket-warranty-claims-2026-q2#WC-2026Q2-026:0000:58750e46e0
- ticket-warranty-claims-2025-q3#WC-2025Q3-019:0000:afbf3d1813
- ticket-warranty-claims-2025-q4#WC-2025Q4-026:0000:b5a1fbe58a
synthesizer: llm
---

# Trane

## Overview

Trane is a major North American HVAC equipment manufacturer producing residential and commercial heating, cooling, and refrigeration systems. Active service bulletins and warranty claims in this distributor's corpus span split-system condensers, air handlers, rooftop units, and gas furnaces, confirming Trane as a high-volume line across multiple warehouses (WH-CHI, WH-CHA, WH-DAL) [ticket-warranty-claims-2024-q1#WC-2024Q1-013:0000:bae4d627f3][ticket-warranty-claims-2024-q3#WC-2024Q3-001:0000:b603eff68e][ticket-warranty-claims-2026-q2#WC-2026Q2-026:0000:58750e46e0]. Trane is a close sibling brand to [[manufacturers/american-standard]], and competes directly with [[manufacturers/carrier]], [[manufacturers/lennox]], [[manufacturers/york]], and [[manufacturers/daikin]] in the premium equipment tier.

---

## Product Categories

**Residential Split-System Condensers (AC & Heat Pump)**
The core volume line. The 4TTR4 family runs on [[refrigerants/r-410a]] and covers 1.5–5 ton in 14.3 SEER2 configurations [bulletin-trane-tsb-2024-010-txv-sticking:0000:b77e2fe7fc]. The 5TTR4 and 5TTR5 families are the equivalent A2L platforms charged with [[refrigerants/r-454b]], covering 2–4 ton at 14.3–15.2 SEER2 [bulletin-trane-tsb-2026-010-line-set-reuse:0000:a1f046f5d3][bulletin-trane-tsb-2025-011-run-capacitor-tolerance:0000:c7f8f47116].

**Residential Heat Pumps (4TWR platform)**
The 4TWR7 series uses [[refrigerants/r-410a]] and was run out through 2024-Q4 inventory burn-down. The 4TWR8 series, launching production in 2024-Q3 for the 2025 model year, is Trane's first residential heat-pump line built on [[refrigerants/r-454b]] [bulletin-trane-tsb-2024-002-r-32-launch:0000:d16e4c2761]. The 5TWR4 family (R-454B) is also in active field service [ticket-warranty-claims-2025-q3#WC-2025Q3-019:0000:afbf3d1813].

**Air Handlers**
The TEM4 family (e.g., TEM4B0C60M31SA) is represented in warranty claims for drain pan failures [ticket-warranty-claims-2024-q3#WC-2024Q3-001:0000:b603eff68e].

**Commercial Rooftop Units (TSK / YSK)**
The TSK and YSK platforms cover 3–15+ ton cooling and gas/electric configurations in both 208/230-3 and 460-3 voltages. Current production units in this range are charged with [[refrigerants/r-454b]] and include integrated A2L leak mitigation boards [bulletin-trane-tsb-2025-010-a2l-sensor-setup:0000:733c43a6df].

**Gas Furnaces**
The S8X1B and S9X1B series (80% and 90%+ AFUE, respectively) appear in control board and blower wheel warranty claims [ticket-warranty-claims-2024-q1#WC-2024Q1-013:0000:bae4d627f3][ticket-warranty-claims-2025-q4#WC-2025Q4-026:0000:b5a1fbe58a].

---

## Regulatory Posture

Trane is in active transition away from [[refrigerants/r-410a]] toward [[refrigerants/r-454b]] across both residential and commercial product lines, consistent with [[regulations/aim-act]] GWP reduction requirements [bulletin-trane-tsb-2024-002-r-32-launch:0000:d16e4c2761]. New split-system condensers and rooftop units are already shipping on R-454B, and the 4TWR8 heat-pump platform is specifically cited as the first residential line built on that refrigerant [bulletin-trane-tsb-2024-002-r-32-launch:0000:d16e4c2761].

The A2L transition carries mandatory tooling and field-practice requirements. Contractors servicing R-454B equipment must carry A2L-rated leak detectors (per UL 60335-2-40 §GG.6.2.4), A2L-rated digital manifold gauge sets, A2L-rated recovery machines with blend-preservation rating, and a liquid-line charging hose — vapor-charging from a virgin cylinder is explicitly prohibited to prevent blend fractionation [bulletin-trane-tsb-2024-002-r-32-launch:0000:d16e4c2761].

Trane does not support refrigerant retrofits between platforms: an R-410A 4TWR7 cannot be converted to R-454B; full system replacement (condenser, evaporator, line set flush, new TXV) is required [bulletin-trane-tsb-2024-002-r-32-launch:0000:d16e4c2761]. Line-set reuse on new A2L installs is permitted only after size verification, nitrogen pressure testing, and triple-flushing; prior burnout requires full line-set replacement [bulletin-trane-tsb-2026-010-line-set-reuse:0000:a1f046f5d3]. Joints inside walls must use brazing or A2L-listed fittings, and a new filter drier is required on every changeout — neither labor nor parts for these setup steps are covered under warranty [bulletin-trane-tsb-2026-010-line-set-reuse:0000:a1f046f5d3].

For commercial R-454B rooftop units, the A2L mitigation board must be re-initialized to the correct refrigerant type after any control board replacement; failure to do so causes false leak-sensor faults [bulletin-trane-tsb-2025-010-a2l-sensor-setup:0000:733c43a6df]. This setup step is likewise excluded from warranty coverage [bulletin-trane-tsb-2025-010-a2l-sensor-setup:0000:733c43a6df].
