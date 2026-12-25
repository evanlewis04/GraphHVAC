---
entity_type: manufacturers
entity_id: Fujitsu
slug: fujitsu
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:51+00:00'
source_chunks:
- bulletin-fujitsu-tsb-2026-010-minisplit-flare-connections:0000:9d6629a3ec
- ticket-counter-notes-2025-q2#CN-2025Q2-032:0000:d4101d8a2d
- ticket-counter-notes-2026-q1#CN-2026Q1-016:0000:4cfd97f786
- ticket-counter-notes-2024-q3#CN-2024Q3-004:0000:87779e8aca
- email-fujitsu-general-america-2026-01-21-price-increase-fujitsu:0000:f28f7bb5be
synthesizer: llm
---

# Fujitsu

## Overview

Fujitsu (marketed in North America as Fujitsu General America) is a ductless mini-split heat pump manufacturer with a significant presence in the residential and light-commercial HVAC market. The product line is distributed through wholesale channels; a 2.5% across-the-board list price increase took effect **2026-03-01**, with open orders grandfathered and quotes older than 30 days requiring a refresh [email-fujitsu-general-america-2026-01-21-price-increase-fujitsu:0000:f28f7bb5be].

Fujitsu competes directly with other ductless specialists including [[manufacturers/mitsubishi]], [[manufacturers/daikin]], [[manufacturers/lg]], [[manufacturers/gree]], and [[manufacturers/mrcool]] in the mini-split segment.

## Product Categories

Fujitsu's current stocked line centers on **18 SEER2 mini-split heat pump systems** running [[refrigerants/r-32]], available in the following capacities [email-fujitsu-general-america-2026-01-21-price-increase-fujitsu:0000:f28f7bb5be]:

| Capacity | Model | 2026 List |
|---|---|---|
| 9K BTU | AOUH09KWAS1 | $1,480.04 |
| 12K BTU | AOUH12KWAS1 | $1,601.70 |
| 18K BTU | AOUH18KWAS1 | $2,314.32 |
| 24K BTU | AOUH24KWAS1 | $2,911.05 |
| 30K BTU | AOUH30KWAS1 | $3,518.82 |
| 36K BTU | AOUH36KWAS1 | $4,064.44 |

All models in the AOUH\*KWAS1 family share common installation and service patterns. Field tickets confirm the AOUH12KWAS1 and AOUH24KWAS1 require a dedicated disconnect at the unit; sell a whip with the system [ticket-counter-notes-2024-q3#CN-2024Q3-004:0000:87779e8aca].

**Recurring field issue — communication errors at startup:** Terminals 1 and 2 swapped at the control wiring is the confirmed root cause on both AOUH12KWAS1 and AOUH24KWAS1; swapping them resolves the fault immediately [ticket-counter-notes-2025-q2#CN-2025Q2-032:0000:d4101d8a2d][ticket-counter-notes-2026-q1#CN-2026Q1-016:0000:4cfd97f786].

**Flare connection advisory (TSB 2026-010):** Leaking flares are the leading cause of low charge on new installations. Required technique: cut square, deburr with tube pointing down, use a high-pressure-rated flaring tool, apply refrigerant oil to the back of the flare only, torque to spec, and pressure-test with nitrogen for a minimum of one hour before pulling vacuum. Insulate both lines fully, including flare nuts, to prevent condensation inside the wall. Affected models: AOUH09/12/18/24KWAS1 and similar family members [bulletin-fujitsu-tsb-2026-010-minisplit-flare-connections:0000:9d6629a3ec].

> **Warranty note:** Flare leaks resulting from improper setup or maintenance are not covered under the parts warranty — labor and parts claims will be denied [bulletin-fujitsu-tsb-2026-010-minisplit-flare-connections:0000:9d6629a3ec].

## Regulatory Posture

The current AOUH\*KWAS1 product family runs [[refrigerants/r-32]], a lower-GWP refrigerant consistent with the transition direction mandated by the [[regulations/aim-act]] and aligned with [[regulations/epa-snap]] approved alternatives. By adopting R-32 across the 18 SEER2 lineup, Fujitsu has moved away from [[refrigerants/r-410a]] ahead of the broader industry phase-down timeline [bulletin-fujitsu-tsb-2026-010-minisplit-flare-connections:0000:9d6629a3ec][email-fujitsu-general-america-2026-01-21-price-increase-fujitsu:0000:f28f7bb5be].

The 18 SEER2 efficiency rating indicates compliance with the 2023+ regional minimum efficiency standards under [[regulations/ahri-210-240]].

No additional regulatory correspondence or compliance documentation is present in current source coverage beyond what the product specifications indicate.
