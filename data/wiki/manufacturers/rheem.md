---
entity_type: manufacturers
entity_id: Rheem
slug: rheem
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:55:28+00:00'
source_chunks:
- bulletin-rheem-tsb-2024-011-blower-wheel-balance:0000:0fa04c2935
- bulletin-rheem-tsb-2024-012-igniter-handling:0000:afcd2021e6
- bulletin-rheem-tsb-2026-011-inducer-motor-noise:0000:6d98b767d4
- ticket-warranty-claims-2025-q3#WC-2025Q3-028:0000:d133e2f678
- bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1
- ticket-warranty-claims-2024-q1#WC-2024Q1-014:0000:588632cb3e
- bulletin-rheem-tsb-2026-010-ecm-blower-static:0000:9b31ad9468
- ticket-warranty-claims-2024-q1#WC-2024Q1-018:0000:77bd2aecaf
- ticket-warranty-claims-2026-q3#WC-2026Q3-007:0000:943b835606
- ticket-warranty-claims-2024-q1#WC-2024Q1-008:0000:31f354eb2d
synthesizer: llm
---

# Rheem

## Overview

Rheem is an HVAC equipment manufacturer producing gas furnaces, heat pumps, air handlers, and condensing units for residential and light commercial applications. Field service activity in this vault spans furnace families in the 80% and 95% AFUE range, split-system heat pump condensers, and air handlers — covering both [[refrigerants/r-410a]]- and [[refrigerants/r-454b]]-charged equipment [bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1][bulletin-rheem-tsb-2026-010-ecm-blower-static:0000:9b31ad9468]. Warranty claims and technical service bulletins from 2024–2026 show active fleet presence across multiple distribution warehouses including Dallas, Houston, San Antonio, Orlando, and Birmingham [ticket-warranty-claims-2025-q3#WC-2025Q3-028:0000:d133e2f678][ticket-warranty-claims-2024-q1#WC-2024Q1-008:0000:31f354eb2d].

## Product Categories

**Gas Furnaces**
Rheem's furnace lineup includes 80% AFUE (R801T series) and 95% AFUE (R951T series) gas furnaces ranging from 40K to 120K BTU. Known service issues across these families include blower wheel balance after service [bulletin-rheem-tsb-2024-011-blower-wheel-balance:0000:0fa04c2935], hot surface igniter failures from handling and voltage mismatch [bulletin-rheem-tsb-2024-012-igniter-handling:0000:afcd2021e6], inducer motor noise and cold-weather slow starts [bulletin-rheem-tsb-2026-011-inducer-motor-noise:0000:6d98b767d4], and control board relay failures [ticket-warranty-claims-2024-q1#WC-2024Q1-014:0000:588632cb3e].

Key OEM parts stocked for this category:
- Blower wheel AS-04631-16 [bulletin-rheem-tsb-2024-011-blower-wheel-balance:0000:0fa04c2935]
- Hot surface igniter AS-16697-20 [bulletin-rheem-tsb-2024-012-igniter-handling:0000:afcd2021e6]
- Inducer motor with gasket 70-24157-03 [bulletin-rheem-tsb-2026-011-inducer-motor-noise:0000:6d98b767d4]
- Control board 62-31566-87 [ticket-warranty-claims-2024-q1#WC-2024Q1-014:0000:588632cb3e]

**Heat Pump Condensers**
Split heat pump condensers span both [[refrigerants/r-410a]] (RP14AZ series, 14.3 SEER2) and [[refrigerants/r-454b]] (RP15AY series, 15.2 SEER2) platforms [bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1]. Field issues include defrost board failures and condenser header leaks. The defrost board 62-68438-57 covers icing and over-defrost complaints [bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1]. A condenser header leak on model RA14AY30AJ1NA (part AS-76760-74) was escalated to Tier 2 without a matching bulletin [ticket-warranty-claims-2025-q3#WC-2025Q3-028:0000:d133e2f678]. Fan motor bearing failures have also been documented on condenser model RA16AZ48AJ1NA [ticket-warranty-claims-2024-q1#WC-2024Q1-008:0000:31f354eb2d].

**Air Handlers**
The RH2TY series air handlers run [[refrigerants/r-454b]] and are available in 2.5–4 ton configurations [bulletin-rheem-tsb-2026-010-ecm-blower-static:0000:9b31ad9468]. These units use ECM blower motors and are sensitive to high-static duct systems — total external static above 0.5 in. w.c. causes noise, elevated power draw, and motor thermal shutdown. Replacement motor is 51-18346-62 [bulletin-rheem-tsb-2026-010-ecm-blower-static:0000:9b31ad9468]. A separate blower module failure (no-start condition, windings intact) on the 4-ton RH2TY4817STANNJ required motor 51-75546-56 [ticket-warranty-claims-2026-q3#WC-2026Q3-007:0000:943b835606].

## Regulatory Posture

Rheem's current product portfolio reflects active transition away from [[refrigerants/r-410a]] toward lower-GWP alternatives. The RP15AY heat pump condenser and RH2TY air handler series are already shipping with [[refrigerants/r-454b]], while the RP14AZ series continues on [[refrigerants/r-410a]] [bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1][bulletin-rheem-tsb-2026-010-ecm-blower-static:0000:9b31ad9468]. This dual-refrigerant field presence is consistent with the phasedown schedule under the [[regulations/aim-act]]. The 15.2 SEER2 rating on R-454B heat pump models indicates compliance with [[regulations/ahri-210-240]] minimum efficiency standards [bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1].

From a parts and warranty standpoint, Rheem distinguishes between setup/maintenance items (not covered — blower wheel balance, igniter handling damage) and standard parts warranty claims (covered — defrost boards, inducer motors, ECM blower motors), with the latter requiring model, serial, install date, and failure date, plus a 30-day part hold after claim payment [bulletin-rheem-tsb-2026-011-inducer-motor-noise:0000:6d98b767d4][bulletin-rheem-tsb-2024-013-defrost-board-checks:0000:44a561b5c1]. Motor warranty claims on ECM units may be returned for additional information if static pressure readings are not documented on the work order [bulletin-rheem-tsb-2026-010-ecm-blower-static:0000:9b31ad9468]. See [[procedures/warranty-claim-escalation]] for Tier 2 handling of claims without a matching bulletin.
