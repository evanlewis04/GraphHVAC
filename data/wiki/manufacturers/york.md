---
entity_type: manufacturers
entity_id: York
slug: york
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:55:36+00:00'
source_chunks:
- bulletin-york-tsb-2024-010-run-capacitor-tolerance:0000:96aa364127
- ticket-warranty-claims-2024-q2#WC-2024Q2-021:0000:3050e785af
- bulletin-york-tsb-2025-010-inducer-motor-noise:0000:c53c8212b3
- bulletin-york-tsb-2025-012-transformer-failure:0000:645d7132ff
- ticket-warranty-claims-2024-q1#WC-2024Q1-017:0000:377c7895c8
- bulletin-york-tsb-2026-010-rooftop-economizer-startup:0000:7916fe9389
- ticket-warranty-claims-2026-q2#WC-2026Q2-024:0000:42c96878d2
- ticket-warranty-claims-2025-q1#WC-2025Q1-022:0000:b0fac979a8
- ticket-warranty-claims-2026-q4#WC-2026Q4-035:0000:b08c1cb205
- ticket-warranty-claims-2025-q1#WC-2025Q1-006:0000:c472df55a5
synthesizer: llm
---

# York

## Overview

York is a long-established HVAC OEM whose residential and commercial equipment appears throughout the distributor's warranty and service bulletin record. Field tickets span warehouses from Atlanta and Houston to Chicago, Jacksonville, and Orlando, indicating broad geographic distribution coverage [ticket-warranty-claims-2024-q2#WC-2024Q2-021:0000:3050e785af][ticket-warranty-claims-2024-q1#WC-2024Q1-017:0000:377c7895c8][ticket-warranty-claims-2026-q4#WC-2026Q4-035:0000:b08c1cb205]. York issues Technical Service Bulletins (TSBs) addressed to service and parts managers; standard warranty claims require model, serial, install date, and failure date, with replaced parts held for 30 days after claim payment [bulletin-york-tsb-2024-010-run-capacitor-tolerance:0000:96aa364127][bulletin-york-tsb-2025-010-inducer-motor-noise:0000:c53c8212b3].

---

## Product Categories

York's active product portfolio covers four broad categories based on TSB and warranty ticket evidence:

**Split-System Air Conditioners**
Current residential condensers (YCE family) run [[refrigerants/r-410a]] at 14.3 SEER2 in sizes 2.5–4 Ton [bulletin-york-tsb-2024-010-run-capacitor-tolerance:0000:96aa364127]. A condenser header leak on a YCE48B21S was resolved under warranty with a coil replacement (S1-37336337207) [ticket-warranty-claims-2025-q1#WC-2025Q1-022:0000:b0fac979a8].

**Air Handlers**
The JHET family uses [[refrigerants/r-410a]]; the newer JMET family uses [[refrigerants/r-454b]], signaling a refrigerant transition within the same product line [bulletin-york-tsb-2025-012-transformer-failure:0000:645d7132ff]. A JMET48CCE2SN1 control board failure (locked-out cooling, board still opening the R circuit) was escalated to Tier 2 [ticket-warranty-claims-2026-q2#WC-2026Q2-024:0000:42c96878d2].

**Gas Furnaces**
The TG8S family (80% AFUE) and TM9E family (96% AFUE) are actively supported. Known field failures include stuck relay boards [ticket-warranty-claims-2024-q2#WC-2024Q2-021:0000:3050e785af], cracked igniter elements [ticket-warranty-claims-2024-q1#WC-2024Q1-017:0000:377c7895c8], failed gas valves [ticket-warranty-claims-2025-q1#WC-2025Q1-006:0000:c472df55a5], and cracked flame-rod porcelain [ticket-warranty-claims-2026-q4#WC-2026Q4-035:0000:b08c1cb205]. Inducer motor noise and slow cold-weather starts on TG8S and TM9E models are addressed in TSB 2025-010, with OEM replacement assembly S1-02468510851 [bulletin-york-tsb-2025-010-inducer-motor-noise:0000:c53c8212b3].

**Commercial Rooftop Units (RTUs)**
The ZEY and PCG families are packaged gas/electric rooftop units using [[refrigerants/r-454b]] in 4–12.5 Ton three-phase configurations. TSB 2026-010 covers startup protocol, emphasizing phase-rotation verification before first start and mandatory startup sheet documentation for compressor warranty claims [bulletin-york-tsb-2026-010-rooftop-economizer-startup:0000:7916fe9389].

**Key OEM Parts Referenced**

| Part Number | Description | SKU |
|---|---|---|
| S1-37394234976 | Run Capacitor | CAP-YOR-S1-37394234976 |
| S1-02468510851 | Inducer Motor 3/4 HP | MTR-YOR-S1-02468510851 |
| S1-37373634588 | 24V Transformer | SVC-YOR-S1-37373634588 |

[bulletin-york-tsb-2024-010-run-capacitor-tolerance:0000:96aa364127][bulletin-york-tsb-2025-010-inducer-motor-noise:0000:c53c8212b3][bulletin-york-tsb-2025-012-transformer-failure:0000:645d7132ff]

---

## Regulatory Posture

York's refrigerant trajectory is visible in the product record: the residential split and older air handler lines use [[refrigerants/r-410a]], while newer JMET air handlers and all current commercial RTUs (ZEY/PCG) have transitioned to [[refrigerants/r-454b]] [bulletin-york-tsb-2025-012-transformer-failure:0000:645d7132ff][bulletin-york-tsb-2026-010-rooftop-economizer-startup:0000:7916fe9389]. This aligns with the phasedown obligations under the [[regulations/aim-act]]. The 14.3 SEER2 rating on current residential condensers reflects compliance with post-January 2023 [[regulations/ahri-210-240]] minimum efficiency standards [bulletin-york-tsb-2024-010-run-capacitor-tolerance:0000:96aa364127].

For compressor warranty on commercial units, York requires a startup sheet on file — a stricter documentation requirement than the standard residential claim process [bulletin-york-tsb-2026-010-rooftop-economizer-startup:0000:7916fe9389]. See [[procedures/warranty-claim-escalation]] for Tier 2 handling of tickets without a matching bulletin, which applies to several York furnace failures in the warranty record [ticket-warranty-claims-2024-q1#WC-2024Q1-017:0000:377c7895c8][ticket-warranty-claims-2025-q1#WC-2025Q1-006:0000:c472df55a5][ticket-warranty-claims-2026-q4#WC-2026Q4-035:0000:b08c1cb205].
