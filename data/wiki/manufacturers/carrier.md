---
entity_type: manufacturers
entity_id: Carrier
slug: carrier
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:27+00:00'
source_chunks:
- bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787
- bulletin-carrier-tsb-2025-012-line-set-reuse:0000:1f6f25c5bd
- bulletin-carrier-tsb-2024-007-fan-motor:0000:e5466c5030
- bulletin-carrier-tsb-2026-010-a2l-mitigation-wiring:0000:faf7b541d6
- ticket-warranty-claims-2024-q2#WC-2024Q2-008:0000:6af78e4f66
- ticket-warranty-claims-2025-q4#WC-2025Q4-027:0000:9e1ee931fd
- ticket-warranty-claims-2024-q1#WC-2024Q1-007:0000:1e7a47a682
- ticket-warranty-claims-2025-q3#WC-2025Q3-018:0000:6b532b41df
- ticket-warranty-claims-2026-q1#WC-2026Q1-015:0000:c9dc6c1d37
- ticket-warranty-claims-2025-q4#WC-2025Q4-025:0000:34d54d4ab7
synthesizer: llm
---

# Carrier

## Overview

Carrier is a major OEM in the residential and light-commercial HVAC market, producing split-system air conditioners, heat pumps, and gas furnaces. Field warranty data and technical service bulletins in this vault span model years 2018 through 2026, covering equipment from the 24ABC6 condenser family through current A2L-refrigerant platforms [bulletin-carrier-tsb-2024-007-fan-motor:0000:e5466c5030][bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787]. Carrier is closely related to [[manufacturers/bryant]], which shares platform designs and parts numbering conventions. Compressor supply for Carrier systems is primarily sourced from [[manufacturers/copeland]] (e.g., ZP20K5E-PFV-830 used in compressor replacements) [ticket-warranty-claims-2025-q4#WC-2025Q4-025:0000:34d54d4ab7]. Fan motor aftermarket crosses are maintained against [[manufacturers/us-motors]] listings [bulletin-carrier-tsb-2024-007-fan-motor:0000:e5466c5030].

Common field failure modes seen across warranty tickets include:
- TXV sticking (high superheat, good subcooling) [bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787][ticket-warranty-claims-2024-q2#WC-2024Q2-008:0000:6af78e4f66]
- Condenser fan motor bearing failure [bulletin-carrier-tsb-2024-007-fan-motor:0000:e5466c5030]
- Run capacitor failure (swollen case, low MFD) [ticket-warranty-claims-2025-q3#WC-2025Q3-018:0000:6b532b41df]
- Blower wheel hub cracking causing vibration at high speed [ticket-warranty-claims-2025-q4#WC-2025Q4-027:0000:9e1ee931fd][ticket-warranty-claims-2024-q1#WC-2024Q1-007:0000:1e7a47a682]
- Coil sensor failures causing excessive defrost cycles [ticket-warranty-claims-2026-q1#WC-2026Q1-015:0000:c9dc6c1d37]

---

## Product Categories

**Split-System Air Conditioners (R-410A)**
Current and recent production includes the 24ANB7 and 24SCA5 condenser families at 14.3–16 SEER2 ratings, covering 1.5–5 ton capacities [bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787]. These systems use [[refrigerants/r-410a]] and are subject to the TXV sticking bulletin (TSB 2025-010); OEM TXV replacement part is EF60CW415 [bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787].

**Split-System Air Conditioners (R-454B / A2L)**
The 26SCA4/5 condenser family marks Carrier's transition to [[refrigerants/r-454b]]. Models range from 2–5 ton at 13.4–14.3 SEER2 [bulletin-carrier-tsb-2025-012-line-set-reuse:0000:1f6f25c5bd]. The 27SCA5 series also runs R-454B, with field tickets already appearing for coil sensor failures [ticket-warranty-claims-2026-q1#WC-2026Q1-015:0000:c9dc6c1d37].

**Cased and Uncased Evaporator Coils (R-454B)**
The CVAVA series coils ship with an integrated leak sensor and require a mitigation board (HK42FZ975) wired between the thermostat and furnace control to comply with A2L safety requirements [bulletin-carrier-tsb-2026-010-a2l-mitigation-wiring:0000:faf7b541d6].

**Gas Furnaces**
The 58SC0B and 59SC5B furnace families appear in warranty claims for blower wheel hub failures (LH33EZ372, LH33AR089) [ticket-warranty-claims-2024-q1#WC-2024Q1-007:0000:1e7a47a682][ticket-warranty-claims-2025-q4#WC-2025Q4-027:0000:9e1ee931fd]. Furnaces paired with A2L coils must support blower-only operation (gas section off) for the mitigation board to function correctly [bulletin-carrier-tsb-2026-010-a2l-mitigation-wiring:0000:faf7b541d6].

**Condensing Unit Fan Motors**
The 24ABC6 series uses OEM motor HC39GE237 (supersedes HC39GE234). Failure mode is progressive bearing wear leading to locked rotor and high-pressure cutout. Blade orientation must be preserved on reinstall to prevent short-cycling [bulletin-carrier-tsb-2024-007-fan-motor:0000:e5466c5030].

---

## Regulatory Posture

Carrier's A2L transition is well underway. The 26SCA and 27SCA condenser lines and CVAVA coil series all run [[refrigerants/r-454b]], which is an A2L mildly flammable refrigerant requiring specific installation controls under regulations driving the phase-down of [[refrigerants/r-410a]] per the [[regulations/aim-act]] [bulletin-carrier-tsb-2025-012-line-set-reuse:0000:1f6f25c5bd][bulletin-carrier-tsb-2026-010-a2l-mitigation-wiring:0000:faf7b541d6].

Key compliance requirements surfaced in Carrier bulletins:

- **Line-set reuse for A2L systems** requires pressure testing with dry nitrogen, triple-flushing, a vacuum to ≤500 microns, and brazed or A2L-listed fittings at any joints inside walls. Line sets must be replaced after any burnout [bulletin-carrier-tsb-2025-012-line-set-reuse:0000:1f6f25c5bd].
- **Leak mitigation wiring** is mandatory on CVAVA A2L coil installations. The mitigation board must pass a functional test (outdoor unit stops, indoor blower starts on leak detection) before the job is closed out. Setups that skip or miswire this board leave the system non-compliant [bulletin-carrier-tsb-2026-010-a2l-mitigation-wiring:0000:faf7b541d6].
- **Filter drier replacement** is required on every refrigerant-circuit changeout, both for R-410A and R-454B systems [bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787][bulletin-carrier-tsb-2025-012-line-set-reuse:0000:1f6f25c5bd].

Neither line-set evaluation nor mitigation board installation is covered under Carrier's parts warranty — these are classified as setup or maintenance items [bulletin-carrier-tsb-2025-012-line-set-reuse:0000:1f6f25c5bd][bulletin-carrier-tsb-2026-010-a2l-mitigation-wiring:0000:faf7b541d6]. Standard parts warranty claims require model, serial, install date, and failure date, with replaced parts held 30 days post-payment [bulletin-carrier-tsb-2025-010-txv-sticking:0000:02f0328787].
