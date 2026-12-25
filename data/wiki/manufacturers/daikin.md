---
entity_type: manufacturers
entity_id: Daikin
slug: daikin
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:17+00:00'
source_chunks:
- bulletin-daikin-tsb-2026-010-drain-pan-overflow:0000:b0b0c1ff58
- ticket-warranty-claims-2026-q3#WC-2026Q3-003:0000:b4553eac72
- ticket-warranty-claims-2025-q1#WC-2025Q1-017:0000:dedb0dadc8
- ticket-warranty-claims-2026-q4#WC-2026Q4-009:0000:062b064bb9
- ticket-warranty-claims-2026-q3#WC-2026Q3-029:0000:33cde144c0
- bulletin-daikin-tsb-2025-010-ecm-blower-static:0000:147302ab21
- bulletin-daikin-tsb-2025-011-rooftop-economizer-startup:0000:c74053a0b0
- ticket-warranty-claims-2026-q1#WC-2026Q1-020:0000:43ff40ce3b
- bulletin-daikin-tsb-2026-011-reversing-valve-test:0000:b8eedfaab4
- bulletin-daikin-tsb-2025-012-coil-matching:0000:ce00749258
synthesizer: llm
---

# Daikin

## overview

Daikin is a global HVAC manufacturer with a broad product portfolio spanning residential split systems, air handlers, rooftop units, and heat pumps. Active service bulletins and warranty tickets in this vault cover units installed from 2019 onward, with current-generation equipment split across [[refrigerants/r-410a]] and [[refrigerants/r-32]] platforms [bulletin-daikin-tsb-2025-010-ecm-blower-static:0000:147302ab21][bulletin-daikin-tsb-2025-012-coil-matching:0000:ce00749258]. Daikin OEM parts carry a standard parts warranty requiring the model, serial, install date, and failure date at claim time; replaced parts must be held 30 days after claim payment [bulletin-daikin-tsb-2026-010-drain-pan-overflow:0000:b0b0c1ff58][bulletin-daikin-tsb-2026-011-reversing-valve-test:0000:b8eedfaab4]. Compressor claims on commercial rooftop units additionally require startup sheets on file [bulletin-daikin-tsb-2025-011-rooftop-economizer-startup:0000:c74053a0b0].

## product_categories

**Residential Split Heat Pumps** — Current R-32 condenser models include the DH4SEA and DH5SEA lines (14.3–15.2 SEER2). Common field failures involve reversing valves and coil sensors [bulletin-daikin-tsb-2026-011-reversing-valve-test:0000:b8eedfaab4][ticket-warranty-claims-2026-q4#WC-2026Q4-009:0000:062b064bb9].

**Air Handlers** — The DFVE-CP13xx series runs on [[refrigerants/r-32]]; the DFVE-CP14xx series runs on [[refrigerants/r-410a]]. Both are present in active field inventory [bulletin-daikin-tsb-2025-010-ecm-blower-static:0000:147302ab21]. Known issues include ECM blower shutdown on high-static duct systems above 0.5 in. w.c. [bulletin-daikin-tsb-2025-010-ecm-blower-static:0000:147302ab21] and drain pan overflow in humid conditions [bulletin-daikin-tsb-2026-010-drain-pan-overflow:0000:b0b0c1ff58]. R-32 and R-410A coils share a near-identical appearance; the refrigerant designation in the model number is a single trailing character (3 vs. 4) and must be verified before shipping [bulletin-daikin-tsb-2025-012-coil-matching:0000:ce00749258].

**Gas Furnaces** — The DM96SE series is a residential gas furnace appearing in multiple warranty tickets for inducer and high-limit failures [ticket-warranty-claims-2025-q1#WC-2025Q1-017:0000:dedb0dadc8][ticket-warranty-claims-2026-q1#WC-2026Q1-020:0000:43ff40ce3b].

**Commercial Rooftop Units** — The DFG and DSC/DSG lines cover 6–25 ton gas/electric and cooling-only configurations in both R-410A and R-32 variants. Phase rotation must be confirmed at the disconnect before first start to avoid reverse-running scroll compressors [bulletin-daikin-tsb-2025-011-rooftop-economizer-startup:0000:c74053a0b0].

**Evaporator Coils** — The CAPDA series covers 1.5–4+ ton cased coils. R-32 coils include a refrigerant-specific leak sensor and metering device; mixing R-32 and R-410A coils voids both rating and warranty, and claims on mismatched systems will be declined [bulletin-daikin-tsb-2025-012-coil-matching:0000:ce00749258][ticket-warranty-claims-2026-q3#WC-2026Q3-003:0000:b4553eac72].

## regulatory_posture

Daikin's current residential product split between [[refrigerants/r-410a]] and [[refrigerants/r-32]] lines reflects active transition toward lower-GWP refrigerants consistent with the trajectory set by the [[regulations/aim-act]]. The R-32 platform is present across air handlers (DFVE-CP13xx), heat pump condensers (DH4SEA/DH5SEA), and commercial rooftop units (DSC/DSG), indicating a broad internal commitment to [[refrigerants/r-32]] as the near-term successor to R-410A [bulletin-daikin-tsb-2025-010-ecm-blower-static:0000:147302ab21][bulletin-daikin-tsb-2025-011-rooftop-economizer-startup:0000:c74053a0b0][bulletin-daikin-tsb-2025-012-coil-matching:0000:ce00749258]. The R-32 coil bulletin explicitly requires leak sensors on indoor units, suggesting compliance with refrigerant containment expectations under evolving regulations [bulletin-daikin-tsb-2025-012-coil-matching:0000:ce00749258]. The reversing valve bulletin instructs technicians to recover charge rather than vent it, reinforcing [[regulations/epa-snap]] venting prohibition requirements in field procedure language [bulletin-daikin-tsb-2026-011-reversing-valve-test:0000:b8eedfaab4]. No source coverage exists for Daikin's specific SEER2 compliance positioning under [[regulations/ahri-210-240]] beyond the SEER2 ratings noted on current heat pump condenser model numbers [bulletin-daikin-tsb-2026-011-reversing-valve-test:0000:b8eedfaab4].
