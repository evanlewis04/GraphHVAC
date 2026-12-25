---
entity_type: manufacturers
entity_id: Goodman
slug: goodman
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:49+00:00'
source_chunks:
- bulletin-goodman-tsb-2025-012-package-unit-model-change:0000:be859db3f4
- bulletin-goodman-tsb-2024-012-run-capacitor-tolerance:0000:9128b2264b
- ticket-warranty-claims-2026-q4#WC-2026Q4-016:0000:ea8d06c0dc
- ticket-warranty-claims-2025-q4#WC-2025Q4-019:0000:6b1a3cc5d1
- bulletin-goodman-tsb-2026-010-inducer-motor-noise:0000:7310154fc9
- bulletin-goodman-tsb-2025-011-a2l-mitigation-wiring:0000:cc68755407
- ticket-warranty-claims-2024-q3#WC-2024Q3-036:0000:0ead5da832
- ticket-warranty-claims-2024-q3#WC-2024Q3-013:0000:05389fdf8c
- ticket-warranty-claims-2024-q4#WC-2024Q4-001:0000:449fd26d6e
- bulletin-goodman-tsb-2026-011-line-set-reuse:0000:3684102070
synthesizer: llm
---

# Goodman

## Overview

Goodman is a mass-market HVAC equipment manufacturer operating under the [[manufacturers/daikin]] corporate umbrella, producing residential and light-commercial heating, cooling, and air-handling equipment sold primarily through wholesale distribution. Field evidence in this vault spans gas furnaces, split-system condensers, evaporator coils, package units, and air handlers across multiple warehouses (WH-DAL, WH-RAL, WH-SAT, WH-PHX), indicating broad geographic distribution coverage [ticket-warranty-claims-2026-q4#WC-2026Q4-016:0000:ea8d06c0dc][ticket-warranty-claims-2024-q3#WC-2024Q3-036:0000:0ead5da832][ticket-warranty-claims-2024-q4#WC-2024Q4-001:0000:449fd26d6e].

Warranty claims consistently require the installing contractor to supply an install date and startup sheet before processing [ticket-warranty-claims-2025-q4#WC-2025Q4-019:0000:6b1a3cc5d1][ticket-warranty-claims-2024-q3#WC-2024Q3-013:0000:05389fdf8c]. Setup and commissioning labor is explicitly excluded from parts warranty coverage [bulletin-goodman-tsb-2025-011-a2l-mitigation-wiring:0000:cc68755407][bulletin-goodman-tsb-2026-011-line-set-reuse:0000:3684102070].

---

## Product Categories

### Gas Furnaces
Goodman offers 80% AFUE (GR9S family) and 96% AFUE (GM9C/GM9S families) gas furnaces. Known field failure modes include inducer motor bearing wear causing cold-weather slow starts and pressure-switch faults (2- and 3-flash codes), addressed by replacing assembly 0131M74153S with a new gasket [bulletin-goodman-tsb-2026-010-inducer-motor-noise:0000:7310154fc9]. Control board failures (PCBBF132S, PCBBF663S) with 1-flash lockout codes are also active warranty drivers [ticket-warranty-claims-2026-q4#WC-2026Q4-016:0000:ea8d06c0dc][ticket-warranty-claims-2025-q4#WC-2025Q4-019:0000:6b1a3cc5d1].

### Split-System Condensers
Current condenser lineup includes both legacy [[refrigerants/r-410a]] models (GSXN3N family, 13.4 SEER2) and active [[refrigerants/r-32]] models (GLXS3BN and GLXS4BA families, 13.4–14.3 SEER2) [bulletin-goodman-tsb-2024-012-run-capacitor-tolerance:0000:9128b2264b][bulletin-goodman-tsb-2026-011-line-set-reuse:0000:3684102070]. Run capacitor B3306923S is the OEM replacement for these families; replace when reading is >6% below rated value or case is swollen [bulletin-goodman-tsb-2024-012-run-capacitor-tolerance:0000:9128b2264b].

### Evaporator Coils and Air Handlers
Cased coils (CAPTA, CHPTA families) now ship with leak sensors for [[refrigerants/r-32]] service and require an A2L mitigation board (PCBBF091S) wired between the thermostat and furnace control [bulletin-goodman-tsb-2025-011-a2l-mitigation-wiring:0000:cc68755407]. Air handler AMST series warranty tickets include drain pan cracking as a documented failure mode [ticket-warranty-claims-2024-q3#WC-2024Q3-036:0000:0ead5da832]. Evaporator coil leaks at return bends (CAPTA series) are a recurring warranty issue [ticket-warranty-claims-2024-q3#WC-2024Q3-013:0000:05389fdf8c].

### Package Units
Residential package units (GPCH, GPGM, GPHH families) have transitioned from [[refrigerants/r-410a]] to [[refrigerants/r-32]]. The model number digit changes from 4 to 3 to indicate refrigerant type; footprint, duct openings, curbs, and pads are unchanged between generations. Units ship factory-charged with integrated leak sensor and mitigation control — no additional board is required [bulletin-goodman-tsb-2025-012-package-unit-model-change:0000:be859db3f4].

---

## Regulatory Posture

Goodman is actively executing the transition away from [[refrigerants/r-410a]] (GWP ~2,088) to [[refrigerants/r-32]] (A2L, lower-GWP) across its split-system condenser, evaporator coil, and package unit product lines, consistent with [[regulations/aim-act]] phasedown obligations [bulletin-goodman-tsb-2025-012-package-unit-model-change:0000:be859db3f4][bulletin-goodman-tsb-2026-011-line-set-reuse:0000:3684102070][bulletin-goodman-tsb-2025-011-a2l-mitigation-wiring:0000:cc68755407].

Key compliance implementation details:

- **A2L tooling mandate:** Technicians must use A2L-rated recovery and leak detection equipment before opening any R-32 refrigerant circuit [bulletin-goodman-tsb-2025-012-package-unit-model-change:0000:be859db3f4].
- **Mitigation controls:** R-32 coils ship with integrated leak sensors; the A2L mitigation board must be correctly wired to stop the compressor and start the indoor blower on a detected leak. A test button verification is required at commissioning [bulletin-goodman-tsb-2025-011-a2l-mitigation-wiring:0000:cc68755407].
- **Line-set reuse rules:** Existing copper line sets are acceptable for R-32 retrofits only when sized correctly, clean (triple-flushed, no burnout history), pressure-tested to 500 microns, and fitted with A2L-listed fittings at any in-wall joints. A new filter drier is mandatory on every changeout [bulletin-goodman-tsb-2026-011-line-set-reuse:0000:3684102070].
- **Model numbering:** The refrigerant-type digit in model numbers (4 = R-410A, 3 = R-32) provides a quick field identifier for compliance and parts sourcing purposes [bulletin-goodman-tsb-2025-012-package-unit-model-change:0000:be859db3f4].

Setup and A2L commissioning tasks are explicitly excluded from warranty reimbursement, placing compliance labor cost on the installing contractor [bulletin-goodman-tsb-2025-011-a2l-mitigation-wiring:0000:cc68755407][bulletin-goodman-tsb-2025-012-package-unit-model-change:0000:be859db3f4].
