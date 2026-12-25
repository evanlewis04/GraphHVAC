---
entity_type: manufacturers
entity_id: Lennox
slug: lennox
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:55:24+00:00'
source_chunks:
- bulletin-lennox-tsb-2025-010-a2l-board-diagnostics:0000:1ee4d7f7b1
- bulletin-lennox-tsb-2025-011-line-set-reuse:0000:80ce655dd1
- bulletin-lennox-tsb-2025-012-defrost-board-checks:0000:e7ae67283e
- ticket-warranty-claims-2026-q2#WC-2026Q2-004:0000:e26fcb8368
- bulletin-lennox-tsb-2026-010-transformer-failure:0000:6e6e2b0dcd
- ticket-warranty-claims-2025-q4#WC-2025Q4-029:0000:6d3e01a5b6
- bulletin-lennox-tsb-2025-013-flame-sensor-low-signal:0000:3032b522fb
- bulletin-lennox-tsb-2025-014-pressure-switch-faults:0000:895d7f172c
- ticket-warranty-claims-2026-q2#WC-2026Q2-029:0000:374ae24b18
- ticket-warranty-claims-2026-q3#WC-2026Q3-009:0000:98f1982402
synthesizer: llm
---

# Lennox

## Overview

Lennox is a major residential and light-commercial HVAC manufacturer with a broad equipment portfolio spanning split-system air conditioners, heat pumps, air handlers, and gas furnaces. Active service bulletins from 2025–2026 show ongoing product support across multiple equipment families [bulletin-lennox-tsb-2025-010-a2l-board-diagnostics:0000:1ee4d7f7b1][bulletin-lennox-tsb-2025-013-flame-sensor-low-signal:0000:3032b522fb]. Warranty ticket activity across warehouses (WH-CMH, WH-PHX, WH-DAL, WH-CHI) indicates a distributed install base with national reach [ticket-warranty-claims-2026-q2#WC-2026Q2-004:0000:e26fcb8368][ticket-warranty-claims-2026-q3#WC-2026Q3-009:0000:98f1982402].

Standard warranty claims require model, serial, install date, and failure date; replaced parts must be held 30 days post-payment [bulletin-lennox-tsb-2025-010-a2l-board-diagnostics:0000:1ee4d7f7b1][bulletin-lennox-tsb-2025-012-defrost-board-checks:0000:e7ae67283e]. Line-set reuse and sensor oxidation are classified as maintenance items and are not covered under parts warranty [bulletin-lennox-tsb-2025-011-line-set-reuse:0000:80ce655dd1][bulletin-lennox-tsb-2025-013-flame-sensor-low-signal:0000:3032b522fb]. See [[procedures/warranty-claim-escalation]] for Tier 2 handling of tickets with no matching bulletin.

---

## Product Categories

### Split-System Air Conditioners
Current condenser lines include the ML14KC1 (14.3 SEER2) and ML17XC1/ML18XC1 (16.2–17.2 SEER2) families, all running [[refrigerants/r-454b]] [bulletin-lennox-tsb-2025-011-line-set-reuse:0000:80ce655dd1]. Field tickets show condenser header leak and outdoor fan motor failures as recurring issues on these platforms [ticket-warranty-claims-2026-q2#WC-2026Q2-029:0000:374ae24b18][ticket-warranty-claims-2026-q3#WC-2026Q3-009:0000:98f1982402].

### Heat Pumps
The ML14KP1 (R-454B) and ML14XP1 (currently [[refrigerants/r-410a]]) split heat pump lines are supported by defrost board diagnostics (board P/N 060939-01) and coil sensor replacement procedures [bulletin-lennox-tsb-2025-012-defrost-board-checks:0000:e7ae67283e][ticket-warranty-claims-2025-q4#WC-2025Q4-029:0000:6d3e01a5b6]. Defrost faults—iced coil or excessive defrost cycles—are commonly traced to coil sensor failure or failed board output rather than refrigerant charge [bulletin-lennox-tsb-2025-012-defrost-board-checks:0000:e7ae67283e].

### Air Handlers
The CBK45UHPT family (1.5–5 Ton, R-454B) incorporates an OEM A2L mitigation board (P/N 902142-01) that monitors refrigerant concentration and shuts down the compressor at approximately 12% of the lower flammability limit [bulletin-lennox-tsb-2025-010-a2l-board-diagnostics:0000:1ee4d7f7b1]. The same family has a known pattern of repeated 24 V transformer failures (P/N 24K58); root cause is typically shorted low-voltage wiring or overloaded accessory circuits [bulletin-lennox-tsb-2026-010-transformer-failure:0000:6e6e2b0dcd].

### Gas Furnaces
Lennox supports 80% and 96% AFUE gas furnace lines (EL296UH, ML196UH, ML180UH series). Common service actions include:
- **Flame sensor (P/N 35K60):** E240 lockout caused by rod oxidation; clean with steel wool at every heating tune-up. Cracked porcelain is warranty-covered; oxide buildup is not [bulletin-lennox-tsb-2025-013-flame-sensor-low-signal:0000:3032b522fb].
- **Pressure switch (P/N 09M46):** E223/E224 codes usually indicate blocked venting, water in the hose, or a plugged condensate trap — not a failed switch. Claims require documented manometer readings [bulletin-lennox-tsb-2025-014-pressure-switch-faults:0000:895d7f172c].

---

## Regulatory Posture

Lennox has moved its current split-system and air handler product lines to [[refrigerants/r-454b]], an A2L mildly flammable refrigerant, in direct response to the [[regulations/aim-act]] phasedown of [[refrigerants/r-410a]] [bulletin-lennox-tsb-2025-010-a2l-board-diagnostics:0000:1ee4d7f7b1][bulletin-lennox-tsb-2025-011-line-set-reuse:0000:80ce655dd1]. The CBK45UHPT air handler family includes factory-integrated refrigerant detection boards to meet A2L safety requirements; technicians are explicitly prohibited from jumpering these boards [bulletin-lennox-tsb-2025-010-a2l-board-diagnostics:0000:1ee4d7f7b1].

Field procedures for A2L line-set reuse require nitrogen pressure testing to 500 microns, triple-flushing of old lines, and A2L-rated fittings at all concealed joints — indicating Lennox is enforcing installation standards aligned with A2L handling requirements [bulletin-lennox-tsb-2025-011-line-set-reuse:0000:80ce655dd1]. Some heat pump models (ML14XP1) remain on R-410A, reflecting a transitional product lineup with both refrigerant platforms active simultaneously [bulletin-lennox-tsb-2025-012-defrost-board-checks:0000:e7ae67283e]. Refer to [[procedures/r-410a-retrofit-workflow]] for guidance on mixed-fleet service scenarios.
