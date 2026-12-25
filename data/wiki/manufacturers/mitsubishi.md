---
entity_type: manufacturers
entity_id: Mitsubishi
slug: mitsubishi
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:55:04+00:00'
source_chunks:
- bulletin-mitsubishi-tsb-2024-010-minisplit-communication-fault:0000:86d14ec438
- bulletin-mitsubishi-tsb-2025-010-minisplit-flare-connections:0000:5ed0a0a81e
- ticket-counter-notes-2026-q4#CN-2026Q4-031:0000:1a394ca967
- email-mitsubishi-electric-trane-hvac-2026-01-23-price-increase-mitsubishi:0000:7f5a9049ca
- ticket-counter-notes-2025-q2#CN-2025Q2-030:0000:0a5ab3b502
- ticket-counter-notes-2025-q1#CN-2025Q1-005:0000:3adaa233a0
- ticket-counter-notes-2026-q1#CN-2026Q1-025:0000:87636e42d7
- ticket-counter-notes-2026-q1#CN-2026Q1-007:0000:51cecb692f
- ticket-counter-notes-2024-q4#CN-2024Q4-033:0000:af0cd76556
- ticket-counter-notes-2025-q1#CN-2025Q1-006:0000:63fb9fd37a
synthesizer: llm
---

# Mitsubishi

## Overview

Mitsubishi Electric is a major ductless HVAC manufacturer distributed through Mitsubishi Electric Trane HVAC (a joint channel with [[manufacturers/trane]]). The product line is dominated by mini-split heat pump systems sold across multiple SEER2 efficiency tiers. Pricing is managed through the METAHVAC channel; a 2.5% list price increase took effect 2026-03-01 across the mini-split lineup [email-mitsubishi-electric-trane-hvac-2026-01-23-price-increase-mitsubishi:0000:7f5a9049ca].

The most common field issue across warehouses (ATL, CHA, NSH, LAS, RAL) is a communication fault at first startup caused by swapped terminals 1 and 2 on the indoor-to-outdoor control cable — a wiring error, not a board failure [bulletin-mitsubishi-tsb-2024-010-minisplit-communication-fault:0000:86d14ec438][ticket-counter-notes-2024-q4#CN-2024Q4-033:0000:af0cd76556][ticket-counter-notes-2025-q1#CN-2025Q1-005:0000:3adaa233a0][ticket-counter-notes-2025-q2#CN-2025Q2-030:0000:0a5ab3b502][ticket-counter-notes-2026-q1#CN-2026Q1-025:0000:87636e42d7][ticket-counter-notes-2026-q4#CN-2026Q4-031:0000:1a394ca967]. A local disconnect is required at the outdoor unit on all models; counter staff should sell a disconnect with a whip on every mini-split order [ticket-counter-notes-2026-q1#CN-2026Q1-007:0000:51cecb692f][ticket-counter-notes-2025-q1#CN-2025Q1-006:0000:63fb9fd37a].

## Product Categories

Mitsubishi's distributed line consists entirely of ductless mini-split heat pump systems. Two active platform families are stocked:

**FS / GS series (R-410A)** — Legacy high-efficiency units rated 26.3 SEER2 (FS) and 25.6 SEER2 (GS), available in 9K–36K BTU. Models include MUZ-FS09NA, MUZ-FS18NA, MUZ-FS36NA, MUZ-GS18NA, MUZ-GS30NA, MUZ-GS36NA [bulletin-mitsubishi-tsb-2024-010-minisplit-communication-fault:0000:86d14ec438][bulletin-mitsubishi-tsb-2025-010-minisplit-flare-connections:0000:5ed0a0a81e]. These use [[refrigerants/r-410a]].

**GX / WX series (R-454B)** — Current-generation units rated 25.6 SEER2 (GX) and 18 SEER2 (WX), available 9K–36K BTU. Models include MUZ-GX09NL, MUZ-GX12NL, MUZ-GX18NL, MUZ-GX24NL, MUZ-WX09NL, MUZ-WX30NL, MUZ-WX36NL [email-mitsubishi-electric-trane-hvac-2026-01-23-price-increase-mitsubishi:0000:7f5a9049ca][bulletin-mitsubishi-tsb-2025-010-minisplit-flare-connections:0000:5ed0a0a81e]. These use [[refrigerants/r-454b]].

**Key installation consumables to attach at point of sale:** 14/4 stranded control cable (unspliced run), torque wrench rated for high-pressure refrigerant flares, nitrogen for pressure testing, and a disconnect with whip [bulletin-mitsubishi-tsb-2024-010-minisplit-communication-fault:0000:86d14ec438][bulletin-mitsubishi-tsb-2025-010-minisplit-flare-connections:0000:5ed0a0a81e][ticket-counter-notes-2026-q1#CN-2026Q1-007:0000:51cecb692f].

## Regulatory Posture

Mitsubishi's active new-platform rollout (GX/WX NL series) has migrated from [[refrigerants/r-410a]] to [[refrigerants/r-454b]], consistent with [[regulations/aim-act]] GWP reduction requirements. The 2025 TSB covering flare procedures explicitly lists both R-410A and R-454B models, confirming parallel inventory of both refrigerant platforms during the transition period [bulletin-mitsubishi-tsb-2025-010-minisplit-flare-connections:0000:5ed0a0a81e].

Warranty posture is restrictive on installation errors: communication faults from miswired control cables and refrigerant leaks from improper flare technique are explicitly classified as setup or maintenance items — labor and parts are not covered under the parts warranty [bulletin-mitsubishi-tsb-2024-010-minisplit-communication-fault:0000:86d14ec438][bulletin-mitsubishi-tsb-2025-010-minisplit-flare-connections:0000:5ed0a0a81e]. Escalate accordingly via [[procedures/warranty-claim-escalation]] before submitting claims on these failure modes.
