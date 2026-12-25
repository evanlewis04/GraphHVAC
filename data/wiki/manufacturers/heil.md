---
entity_type: manufacturers
entity_id: Heil
slug: heil
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:55:01+00:00'
source_chunks:
- bulletin-heil-tsb-2025-010-drain-pan-overflow:0000:a491b29f6d
- ticket-warranty-claims-2026-q3#WC-2026Q3-038:0000:4de74e3338
- ticket-warranty-claims-2025-q3#WC-2025Q3-014:0000:e7658e4c71
- ticket-warranty-claims-2025-q3#WC-2025Q3-010:0000:9d530d9730
- ticket-warranty-claims-2024-q4#WC-2024Q4-027:0000:195b67197e
- ticket-counter-notes-2024-q4#CN-2024Q4-010:0000:d1b6014f90
- ticket-warranty-claims-2024-q3#WC-2024Q3-018:0000:7bf82945be
- ticket-counter-notes-2026-q1#CN-2026Q1-014:0000:0f70be72d6
- ticket-warranty-claims-2026-q4#WC-2026Q4-022:0000:1215e5143e
- bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912
synthesizer: llm
---

# Heil

## Overview

Heil is a residential and light-commercial HVAC manufacturer whose equipment appears across distributor warehouses in the Southeast, Midwest, and Southwest regions [ticket-warranty-claims-2025-q3#WC-2025Q3-014:0000:e7658e4c71][ticket-warranty-claims-2024-q4#WC-2024Q4-027:0000:195b67197e][ticket-warranty-claims-2026-q4#WC-2026Q4-022:0000:1215e5143e]. Heil produces gas furnaces, air handlers, and outdoor condensing units supported by an OEM parts and warranty program that requires model number, serial number, install date, and startup documentation for claims [bulletin-heil-tsb-2025-010-drain-pan-overflow:0000:a491b29f6d][bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912]. Replaced parts must be held for 30 days after claim payment [bulletin-heil-tsb-2025-010-drain-pan-overflow:0000:a491b29f6d][bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912].

## Product Categories

**Gas Furnaces**
Heil's furnace line spans 80% and 96% AFUE tiers. Active models include the N80ESN and N96MSN families, covering 80K–100K BTU outputs [bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912]. Common failure modes documented in field tickets include limit circuit trips (fault code 33) on N96MSN units [ticket-warranty-claims-2024-q4#WC-2024Q4-027:0000:195b67197e], inducer motor bearing wear and slow cold-start behavior (fault code 31) [bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912], and blower wheel hub cracking at high speed on N96MSN units [ticket-warranty-claims-2026-q4#WC-2026Q4-022:0000:1215e5143e]. Key furnace OEM parts stocked include gas valves (1014389A, 1347637, 1348369) and an inducer motor assembly (1019446, SKU MTR-HEI-1019446) [ticket-warranty-claims-2024-q4#WC-2024Q4-027:0000:195b67197e][ticket-counter-notes-2024-q4#CN-2024Q4-010:0000:d1b6014f90][bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912].

**Outdoor Condensing Units**
The N4A4S family (42K–48K BTU range) is well represented in warranty tickets [ticket-warranty-claims-2024-q3#WC-2024Q3-018:0000:7bf82945be][ticket-warranty-claims-2026-q3#WC-2026Q3-038:0000:4de74e3338]. Recurring issues include welded contactor contacts and contactor coil opens, addressed with OEM contactors (1015041A, 1010938A) [ticket-warranty-claims-2024-q3#WC-2024Q3-018:0000:7bf82945be][ticket-warranty-claims-2026-q3#WC-2026Q3-038:0000:4de74e3338]. Outdoor fan motor shaft play and thermal cutout under load has also been documented (motor 1015225) [ticket-warranty-claims-2025-q3#WC-2025Q3-014:0000:e7658e4c71].

**Air Handlers**
Heil's FEM4X and FEM5X air handler families cover 1.5–3.5 ton capacity. The FEM4X series is charged with [[refrigerants/r-410a]]; the newer FEM5X series uses [[refrigerants/r-454b]] [bulletin-heil-tsb-2025-010-drain-pan-overflow:0000:a491b29f6d]. A known field issue is drain pan overflow during the first high-humidity period of the season, caused by blocked drains, missing traps, or unlevel cabinets. OEM drain pan replacement part is 1345188 (SKU SVC-HEI-1345188); field action is to install a float switch on all attic units [bulletin-heil-tsb-2025-010-drain-pan-overflow:0000:a491b29f6d]. Evaporator coil failure (rapid refrigerant loss) has been documented on the END4X family, with coil replacement under warranty claim [ticket-warranty-claims-2025-q3#WC-2025Q3-010:0000:9d530d9730].

## Regulatory Posture

Heil's current product lineup straddles the refrigerant transition mandated by the [[regulations/aim-act]]. The legacy FEM4X air handler family operates on [[refrigerants/r-410a]], while the newer FEM5X air handler family has already been introduced using [[refrigerants/r-454b]], indicating active product-line migration toward lower-GWP refrigerants [bulletin-heil-tsb-2025-010-drain-pan-overflow:0000:a491b29f6d]. No additional regulatory documentation (e.g., [[regulations/ahri-210-240]] ratings or [[regulations/epa-snap]] listings) is present in the available source chunks.
