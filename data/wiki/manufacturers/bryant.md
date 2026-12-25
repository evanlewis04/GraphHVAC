---
entity_type: manufacturers
entity_id: Bryant
slug: bryant
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:19+00:00'
source_chunks:
- bulletin-bryant-tsb-2025-010-igniter-handling:0000:f165cb4927
- ticket-warranty-claims-2026-q2#WC-2026Q2-013:0000:0622842cb3
- ticket-warranty-claims-2024-q3#WC-2024Q3-030:0000:289b7379de
- ticket-warranty-claims-2026-q2#WC-2026Q2-008:0000:8dda90c5f2
- ticket-warranty-claims-2025-q3#WC-2025Q3-020:0000:d4233ec62a
- bulletin-bryant-tsb-2025-011-a2l-mitigation-wiring:0000:4cca3201db
- ticket-warranty-claims-2024-q1#WC-2024Q1-006:0000:12d4065950
- ticket-counter-notes-2025-q4#CN-2025Q4-020:0000:542225e680
- ticket-counter-notes-2026-q1#CN-2026Q1-036:0000:a3e56c149a
- ticket-counter-notes-2025-q4#CN-2025Q4-031:0000:055be6b20a
synthesizer: llm
---

# Bryant

## Overview

Bryant is a residential and light-commercial HVAC equipment brand operating as a sister label to [[manufacturers/carrier]] under the same parent organization. The two brands share platform architectures, control boards, and service documentation, which means Bryant parts and bulletins frequently mirror Carrier equivalents in numbering and design logic.

Field tickets spanning 2024–2026 show Bryant equipment installed across multiple distributor warehouses (Atlanta, Charlotte, Columbus, Dallas, Indianapolis, Orlando, Raleigh), indicating broad regional penetration in the Sun Belt and Midwest [ticket-warranty-claims-2024-q3#WC-2024Q3-030:0000:289b7379de][ticket-warranty-claims-2026-q2#WC-2026Q2-013:0000:0622842cb3][ticket-warranty-claims-2024-q1#WC-2024Q1-006:0000:12d4065950].

## Product Categories

Bryant's active portfolio, as evidenced by warranty claims and technical service bulletins on file, spans the following categories:

**Gas Furnaces**
80% and 95% AFUE gas furnaces are well-represented in the field. Models documented include the 810SB (80% AFUE) and 912SB (95% AFUE) families in 80K–120K BTU configurations [bulletin-bryant-tsb-2025-010-igniter-handling:0000:f165cb4927]. Common failure modes include ignition lockout (fault code 14) traced to gas valve failures [ticket-warranty-claims-2024-q1#WC-2024Q1-006:0000:12d4065950] and hot surface igniter breakage from improper handling or voltage mismatch [bulletin-bryant-tsb-2025-010-igniter-handling:0000:f165cb4927]. Replacement igniter SKU on file: GAS-BRY-325264-525.

**Air Handlers / Fan Coils**
The FB4CNF series (018–024 nominal tonnage) appears repeatedly in warranty claims for transformer failures (no 24 V output) and blower motor thermal failures under high-static conditions [ticket-warranty-claims-2026-q2#WC-2026Q2-008:0000:8dda90c5f2][ticket-warranty-claims-2025-q3#WC-2025Q3-020:0000:d4233ec62a][ticket-warranty-claims-2024-q3#WC-2024Q3-030:0000:289b7379de]. Replacement parts on file include transformers (SVC-BRY-325178-452, SVC-BRY-325927-061) and blower motor MTR-BRY-HD24AE438.

**Evaporator Coils (A2L)**
The CAAVP series cased and uncased coils are shipping with integrated [[refrigerants/r-454b]] refrigerant systems, including a factory-installed leak sensor and A2L mitigation board (CEPL139937) [bulletin-bryant-tsb-2025-011-a2l-mitigation-wiring:0000:4cca3201db]. Models documented: 2T, 3.5T, and 5T configurations in 17"–24" cabinet widths.

**Controls and Boards**
OEM control boards (CEPL134024, CEPL134525) are actively stocked and cross-referenced to universal alternatives at the counter [ticket-warranty-claims-2026-q2#WC-2026Q2-013:0000:0622842cb3][ticket-counter-notes-2026-q1#CN-2026Q1-036:0000:a3e56c149a]. Tune-up consumables including ignition components (GAS-BRY-325855-597, GAS-BRY-325452-729) show seasonal stocking activity in Q4 [ticket-counter-notes-2025-q4#CN-2025Q4-020:0000:542225e680][ticket-counter-notes-2025-q4#CN-2025Q4-031:0000:055be6b20a].

## Regulatory Posture

Bryant is actively transitioning its coil and refrigerant system lineup to [[refrigerants/r-454b]] (an A2L mildly flammable refrigerant) in response to [[regulations/aim-act]] GWP reduction mandates. The CAAVP coil series ships with dedicated A2L mitigation hardware — a leak sensor and mitigation board — required to safely operate with [[refrigerants/r-454b]] in occupied spaces [bulletin-bryant-tsb-2025-011-a2l-mitigation-wiring:0000:4cca3201db].

TSB 2025-011 makes the installation requirements explicit: the mitigation board must be wired so it can interrupt the compressor and trigger indoor blower operation on a leak event. Critically, the furnace must be capable of running its blower with the gas section off; furnaces that cannot must be replaced before an A2L coil is installed [bulletin-bryant-tsb-2025-011-a2l-mitigation-wiring:0000:4cca3201db]. This imposes a real retrofit constraint for contractors pairing new Bryant A2L coils with older Bryant or third-party furnaces.

Labor and parts for A2L mitigation board installation are classified as a setup or maintenance item and are **not covered** under Bryant's parts warranty [bulletin-bryant-tsb-2025-011-a2l-mitigation-wiring:0000:4cca3201db]. Similarly, igniters broken during handling are excluded from warranty coverage [bulletin-bryant-tsb-2025-010-igniter-handling:0000:f165cb4927]. Warranty claim processing for equipment under two years old (FB4CNF, FJ5A series) is routed through Tier 2 when no matching bulletin exists [ticket-warranty-claims-2026-q2#WC-2026Q2-013:0000:0622842cb3]. See [[procedures/warranty-claim-escalation]] for escalation procedures.
