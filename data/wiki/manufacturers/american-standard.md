---
entity_type: manufacturers
entity_id: American Standard
slug: american-standard
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:19+00:00'
source_chunks:
- bulletin-american-standard-tsb-2025-011-drain-pan-overflow:0000:319255da4c
- ticket-warranty-claims-2026-q2#WC-2026Q2-019:0000:e0afcf8e48
- bulletin-american-standard-tsb-2024-010-igniter-handling:0000:84c450aba6
- ticket-warranty-claims-2025-q2#WC-2025Q2-017:0000:cc55aaf789
- bulletin-american-standard-tsb-2024-011-defrost-board-checks:0000:65a437cc6a
- bulletin-american-standard-tsb-2025-010-contactor-inspection:0000:a051301a46
- ticket-warranty-claims-2026-q3#WC-2026Q3-008:0000:1557b59b47
- ticket-warranty-claims-2025-q3#WC-2025Q3-026:0000:81e130738e
- ticket-warranty-claims-2025-q2#WC-2025Q2-033:0000:38969b1c0e
- ticket-warranty-claims-2025-q1#WC-2025Q1-038:0000:bf31944cef
synthesizer: llm
---

# American Standard

## Overview

American Standard is a residential and light-commercial HVAC equipment manufacturer whose product lines overlap substantially with [[manufacturers/trane]] — both brands share parent-company engineering platforms. Field activity in this vault spans air handlers, split-system condensers, heat pumps, and gas furnaces across a wide tonnage range [bulletin-american-standard-tsb-2025-011-drain-pan-overflow:0000:319255da4c][bulletin-american-standard-tsb-2024-010-igniter-handling:0000:84c450aba6][bulletin-american-standard-tsb-2024-011-defrost-board-checks:0000:65a437cc6a]. Warranty claims in the corpus cover units installed as far back as mid-2019, indicating an active installed base with multi-year support obligations [ticket-warranty-claims-2025-q2#WC-2025Q2-017:0000:cc55aaf789]. Escalated Tier 2 reviews appear frequently on coil and control-board failures where no matching bulletin exists [ticket-warranty-claims-2026-q2#WC-2026Q2-019:0000:e0afcf8e48][ticket-warranty-claims-2025-q2#WC-2025Q2-033:0000:38969b1c0e].

## Product Categories

**Split-System AC Condensers** — Documented in SEER2-rated lines (14.3 and 15.2 SEER2) running [[refrigerants/r-454b]], ranging from 1.5 to 5 ton. Active TSBs cover contactor wear and insect intrusion on the 5A7A4 and 5A7A5 families [bulletin-american-standard-tsb-2025-010-contactor-inspection:0000:a051301a46].

**Split-System Heat Pump Condensers** — 14.3 SEER2 units exist in both [[refrigerants/r-410a]] (4A6H4 family) and [[refrigerants/r-454b]] (5A6H4 family). TSB 2024-011 addresses defrost-board and coil-sensor diagnostics across these lines [bulletin-american-standard-tsb-2024-011-defrost-board-checks:0000:65a437cc6a].

**Air Handlers** — TEM6 and 5TEM6D families cover [[refrigerants/r-410a]] and [[refrigerants/r-454b]] configurations, 2–4 ton. Drain-pan overflow is the leading first-season complaint; float switches in secondary pans are now a required field action on attic installs [bulletin-american-standard-tsb-2025-011-drain-pan-overflow:0000:319255da4c]. Control-board failures (BRD06269, BRD09120) on the 5TEM6D line have generated Tier 2 escalations [ticket-warranty-claims-2025-q3#WC-2025Q3-026:0000:81e130738e][ticket-warranty-claims-2026-q3#WC-2026Q3-008:0000:1557b59b47].

**Gas Furnaces** — 80% AFUE (S8B1B) and 96% AFUE (S9B1B) single-stage upflow/horizontal units, 60K–120K BTU. TSB 2024-010 targets hot-surface igniter handling and voltage matching; handling-induced breakage is explicitly excluded from warranty coverage [bulletin-american-standard-tsb-2024-010-igniter-handling:0000:84c450aba6]. Gas-valve failures (VAL75636) on 96% AFUE units have also appeared in warranty claims [ticket-warranty-claims-2025-q1#WC-2025Q1-038:0000:bf31944cef].

**Condenser Coils** — Replacement coil assemblies (PNL53213, PNL28585, COL-AMS-4MXCB024DS3HCA21) are stocked to support condenser header leak failures, which are recurring Tier 2 items on older R-410A condensers [ticket-warranty-claims-2025-q2#WC-2025Q2-017:0000:cc55aaf789][ticket-warranty-claims-2025-q2#WC-2025Q2-033:0000:38969b1c0e][ticket-warranty-claims-2026-q2#WC-2026Q2-019:0000:e0afcf8e48].

## Regulatory Posture

American Standard's current equipment split reflects active compliance with the [[regulations/aim-act]] refrigerant transition. New condenser and air-handler SKUs are shipping with [[refrigerants/r-454b]], while legacy [[refrigerants/r-410a]] units remain in service and continue to generate warranty activity [bulletin-american-standard-tsb-2024-011-defrost-board-checks:0000:65a437cc6a][bulletin-american-standard-tsb-2025-011-drain-pan-overflow:0000:319255da4c]. The coexistence of R-410A and R-454B within the same product families (e.g., TEM6 air handlers, 4A6H4/5A6H4 heat pumps) means technicians must verify refrigerant type before any service action [bulletin-american-standard-tsb-2024-011-defrost-board-checks:0000:65a437cc6a][bulletin-american-standard-tsb-2025-011-drain-pan-overflow:0000:319255da4c]. No source chunks in this corpus address American Standard's specific [[regulations/epa-snap]] submissions or [[regulations/ahri-210-240]] rating certifications directly; efficiency ratings (14.3 and 15.2 SEER2) on current condensers indicate compliance with post-2023 DOE regional minimums [bulletin-american-standard-tsb-2025-010-contactor-inspection:0000:a051301a46][bulletin-american-standard-tsb-2024-011-defrost-board-checks:0000:65a437cc6a].
