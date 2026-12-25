---
entity_type: manufacturers
entity_id: Amana
slug: amana
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:17+00:00'
source_chunks:
- ticket-warranty-claims-2024-q2#WC-2024Q2-025:0000:29265d3116
- ticket-warranty-claims-2026-q2#WC-2026Q2-032:0000:186c29709b
- ticket-warranty-claims-2025-q3#WC-2025Q3-002:0000:cee102ac42
- ticket-warranty-claims-2024-q1#WC-2024Q1-035:0000:739c02ae91
- bulletin-amana-tsb-2025-012-blower-wheel-balance:0000:5c9b91875c
- ticket-warranty-claims-2026-q4#WC-2026Q4-002:0000:69c6acbd96
- bulletin-amana-tsb-2026-011-coil-matching:0000:a6dd13f959
- ticket-warranty-claims-2025-q3#WC-2025Q3-034:0000:6cfa378f32
- email-goodman-distribution-2025-04-01-amana-warranty-process:0000:9fda3144b8
- bulletin-amana-tsb-2026-010-contactor-inspection:0000:98ea6181d2
synthesizer: llm
---

# Amana

## Overview

Amana is a residential HVAC equipment brand distributed through [[manufacturers/goodman]] (Goodman Distribution), which handles warranty returns, credits, and parts supply on Amana's behalf [email-goodman-distribution-2025-04-01-amana-warranty-process:0000:9fda3144b8]. The brand covers gas furnaces, split-system air conditioners, and evaporator coils, with active warranty claim volume processed through this distributor's warehouse network (WH-TPA, WH-HOU, WH-DAL, WH-ATL) [ticket-warranty-claims-2024-q2#WC-2024Q2-025:0000:29265d3116][ticket-warranty-claims-2025-q3#WC-2025Q3-002:0000:cee102ac42][ticket-warranty-claims-2026-q2#WC-2026Q2-032:0000:186c29709b][ticket-warranty-claims-2026-q4#WC-2026Q4-002:0000:69c6acbd96].

Warranty credits are issued through Goodman Distribution; missing install dates are the leading rejection cause — 9 of 71 units were rejected on one recent credit run for this reason. Disputes must be filed within 30 days [email-goodman-distribution-2025-04-01-amana-warranty-process:0000:9fda3144b8]. Always collect install date and startup sheets at job close to avoid rejections [ticket-warranty-claims-2025-q3#WC-2025Q3-002:0000:cee102ac42][ticket-warranty-claims-2026-q2#WC-2026Q2-032:0000:186c29709b].

---

## Product Categories

**Gas Furnaces**
Amana's gas furnace line includes 80% and 96% AFUE models. Known models in service include:
- AM9S9610004CN / AM9S9610005CN / AM9S9612005DN — 96% AFUE units [bulletin-amana-tsb-2025-012-blower-wheel-balance:0000:5c9b91875c][ticket-warranty-claims-2024-q1#WC-2024Q1-035:0000:739c02ae91]
- AR9S8006003BN / AR9S8008004CN — 80% AFUE units [bulletin-amana-tsb-2025-012-blower-wheel-balance:0000:5c9b91875c][ticket-warranty-claims-2026-q4#WC-2026Q4-002:0000:69c6acbd96]

Common field issues include blower wheel vibration (cracked hubs, off-center set screws) and high-limit trips [bulletin-amana-tsb-2025-012-blower-wheel-balance:0000:5c9b91875c][ticket-warranty-claims-2026-q4#WC-2026Q4-002:0000:69c6acbd96].

**Split-System Air Conditioners (R-32)**
Current condenser lineup runs on [[refrigerants/r-32]], including ALXS4BA and ALXS5BA series (1.5–5 ton, 14.3–15.2 SEER2) [bulletin-amana-tsb-2026-010-contactor-inspection:0000:98ea6181d2][ticket-warranty-claims-2026-q2#WC-2026Q2-032:0000:186c29709b]. Legacy units such as the ASXH506010 were charged with [[refrigerants/r-410a]] and have shown condenser header leak patterns in the field [ticket-warranty-claims-2024-q2#WC-2024Q2-025:0000:29265d3116][ticket-warranty-claims-2025-q3#WC-2025Q3-002:0000:cee102ac42].

**Evaporator Coils**
Amana offers both [[refrigerants/r-32]] and [[refrigerants/r-410a]] cased evaporator coils (CAPEA series). R-32 and R-410A coils differ by a single character in the model number (suffix "3" vs. "4") and are not interchangeable — the R-32 coil includes a refrigerant-specific metering device and leak sensor [bulletin-amana-tsb-2026-011-coil-matching:0000:a6dd13f959]. Mixing refrigerant types voids both the efficiency rating and the warranty; counter staff must verify refrigerant type on every matched-system order [bulletin-amana-tsb-2026-011-coil-matching:0000:a6dd13f959]. Unregistered coils are subject to warranty denial [ticket-warranty-claims-2025-q3#WC-2025Q3-034:0000:6cfa378f32].

---

## Regulatory Posture

Amana's current R-32 condenser and coil product line (ALXS and CAPEA series) reflects compliance with [[regulations/aim-act]] GWP-reduction requirements, as [[refrigerants/r-32]] (GWP ~675) replaces [[refrigerants/r-410a]] (GWP ~2,088) across residential split systems [bulletin-amana-tsb-2026-010-contactor-inspection:0000:98ea6181d2][bulletin-amana-tsb-2026-011-coil-matching:0000:a6dd13f959]. SEER2 ratings on current condensers (14.3–15.2 SEER2) indicate alignment with [[regulations/ahri-210-240]] test standards [bulletin-amana-tsb-2026-010-contactor-inspection:0000:98ea6181d2].

The transition from R-410A to R-32 introduces a critical coil-matching discipline: mismatched systems (R-32 coil on an R-410A condenser or vice versa) will result in declined warranty claims [bulletin-amana-tsb-2026-011-coil-matching:0000:a6dd13f959]. Contactor failures caused by insect intrusion and blower wheel damage from improper installation are explicitly excluded from warranty coverage as non-manufacturing defects [bulletin-amana-tsb-2026-010-contactor-inspection:0000:98ea6181d2][bulletin-amana-tsb-2025-012-blower-wheel-balance:0000:5c9b91875c].
