---
entity_type: manufacturers
entity_id: LG
slug: lg
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:49+00:00'
source_chunks:
- ticket-counter-notes-2025-q2#CN-2025Q2-013:0000:a1c5845ade
- bulletin-lg-tsb-2025-010-minisplit-flare-connections:0000:a1d0749ab0
- email-lg-air-conditioning-technologies-2024-01-26-price-increase-lg:0000:03cde2249e
synthesizer: llm
---

# LG

## Overview

LG Air Conditioning Technologies is a manufacturer of ductless mini-split systems sold through HVAC distributors in North America. Their product lineup spans multiple capacity ranges and refrigerant platforms, with active technical support via service bulletins and a dedicated channel rep structure for distributor accounts [email-lg-air-conditioning-technologies-2024-01-26-price-increase-lg:0000:03cde2249e]. Field issues on LG equipment — such as communication errors at startup due to swapped terminals — are handled through standard ticket escalation [ticket-counter-notes-2025-q2#CN-2025Q2-013:0000:a1c5845ade]. LG competes in the ductless segment alongside [[manufacturers/mitsubishi]], [[manufacturers/daikin]], [[manufacturers/fujitsu]], and [[manufacturers/gree]].

## Product Categories

LG's current distributed lineup consists entirely of ductless mini-split heat pump systems across two refrigerant families:

**[[refrigerants/r-32]] Platform (KUSXB series)**
Available in 9K, 12K, 24K, 30K, and 36K BTU configurations at 16.4 SEER2 [email-lg-air-conditioning-technologies-2024-01-26-price-increase-lg:0000:03cde2249e][bulletin-lg-tsb-2025-010-minisplit-flare-connections:0000:a1d0749ab0]. Models include KUSXB091A, KUSXB121A, KUSXB241A, KUSXB301A, and KUSXB361A.

**[[refrigerants/r-410a]] Platform (LS-HEV2 series)**
Available in 9K, 18K, and 30K BTU configurations at 19 SEER2 [email-lg-air-conditioning-technologies-2024-01-26-price-increase-lg:0000:03cde2249e][bulletin-lg-tsb-2025-010-minisplit-flare-connections:0000:a1d0749ab0]. Models include LS090HEV2, LS120HEV2, LS180HEV2, and LS300HEV2.

Both families use standard line-set configurations; flare joint quality is flagged as the primary field failure point across all models [bulletin-lg-tsb-2025-010-minisplit-flare-connections:0000:a1d0749ab0].

## Regulatory Posture

LG's current dual-refrigerant strategy reflects the industry transition driven by the [[regulations/aim-act]]. The active R-32 KUSXB lineup demonstrates LG's move toward lower-GWP refrigerants, while legacy [[refrigerants/r-410a]] LS-HEV2 models remain in distribution [email-lg-air-conditioning-technologies-2024-01-26-price-increase-lg:0000:03cde2249e]. Both product families are rated to [[regulations/ahri-210-240]]-aligned SEER2 efficiency metrics (16.4 and 19 SEER2 respectively) [bulletin-lg-tsb-2025-010-minisplit-flare-connections:0000:a1d0749ab0].

No explicit EPA SNAP or AIM Act compliance documentation was included in available source material beyond what refrigerant selection implies. Warranty coverage explicitly excludes labor and parts for setup or maintenance deficiencies, including improper flare work — a distinction that matters for warranty claim handling [bulletin-lg-tsb-2025-010-minisplit-flare-connections:0000:a1d0749ab0]. See [[procedures/warranty-claim-escalation]] before submitting any flare-related warranty tickets on LG ductless systems.
