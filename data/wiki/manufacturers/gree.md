---
entity_type: manufacturers
entity_id: Gree
slug: gree
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:37+00:00'
source_chunks:
- ticket-counter-notes-2024-q2#CN-2024Q2-029:0000:1f43b7eb87
- bulletin-gree-tsb-2025-010-minisplit-communication-fault:0000:382587c91b
- ticket-counter-notes-2024-q2#CN-2024Q2-017:0000:29cdf12234
- ticket-counter-notes-2025-q2#CN-2025Q2-015:0000:af41cf7379
- ticket-counter-notes-2025-q4#CN-2025Q4-003:0000:f5286e5898
- ticket-counter-notes-2024-q4#CN-2024Q4-028:0000:0aec76a90a
- ticket-counter-notes-2024-q1#CN-2024Q1-011:0000:9ec4e54680
- ticket-counter-notes-2025-q1#CN-2025Q1-032:0000:a4761371db
synthesizer: llm
---

# Gree

## Overview

Gree is a mini-split heat pump manufacturer with active product movement across multiple distribution warehouses (WH-LAS, WH-ORL, WH-JAX, WH-DAL, WH-SAT) [ticket-counter-notes-2024-q2#CN-2024Q2-017:0000:29cdf12234][ticket-counter-notes-2024-q4#CN-2024Q4-028:0000:0aec76a90a][ticket-counter-notes-2025-q4#CN-2025Q4-003:0000:f5286e5898]. Counter and phone traffic indicates steady installer demand, with disconnect/whip kits being a consistent add-on sale at point of purchase [ticket-counter-notes-2025-q1#CN-2025Q1-032:0000:a4761371db][ticket-counter-notes-2025-q2#CN-2025Q2-015:0000:af41cf7379]. A common field issue — communication faults between indoor and outdoor units — is typically caused by wiring errors rather than board failures, per Gree's own service guidance [bulletin-gree-tsb-2025-010-minisplit-communication-fault:0000:382587c91b].

## Product Categories

Gree's active SKUs in this distribution network are wall-mount mini-split heat pump systems, sold as matched outdoor unit assemblies. Two distinct refrigerant lines are present:

**[[refrigerants/r-32]] line (LIV family)**
- LIV09HP230V1R32AO — 9K BTU, 19 SEER2 [bulletin-gree-tsb-2025-010-minisplit-communication-fault:0000:382587c91b]
- LIV12HP230V1R32AO — 12K BTU [ticket-counter-notes-2024-q1#CN-2024Q1-011:0000:9ec4e54680]
- LIV18HP230V1R32AO — 18K BTU [ticket-counter-notes-2024-q2#CN-2024Q2-029:0000:1f43b7eb87]
- LIV24HP230V1R32AO — 24K BTU [ticket-counter-notes-2024-q4#CN-2024Q4-028:0000:0aec76a90a]

**[[refrigerants/r-410a]] line (SAP family)**
- SAP09HP230V1AO — 9K BTU, 24 SEER2
- SAP12HP230V1AO — 12K BTU, 24 SEER2
- SAP30HP230V1AO — 30K BTU, 24 SEER2 [bulletin-gree-tsb-2025-010-minisplit-communication-fault:0000:382587c91b]

All models require a dedicated disconnect at the outdoor unit — this is a consistent installer question across locations and date ranges [ticket-counter-notes-2024-q2#CN-2024Q2-017:0000:29cdf12234][ticket-counter-notes-2025-q4#CN-2025Q4-003:0000:f5286e5898]. Stock disconnect/whip combos accordingly.

## Regulatory Posture

Gree's LIV family uses [[refrigerants/r-32]], positioning it ahead of the [[refrigerants/r-410a]]-based SAP line under the [[regulations/aim-act]] GWP reduction trajectory [bulletin-gree-tsb-2025-010-minisplit-communication-fault:0000:382587c91b]. The SAP family remains [[refrigerants/r-410a]]-based; as phase-down pressure increases, expect those SKUs to transition or be superseded.

On warranty coverage: Gree explicitly excludes communication faults caused by wiring errors from parts warranty — these are classified as setup or maintenance items, so labor and parts are not covered [bulletin-gree-tsb-2025-010-minisplit-communication-fault:0000:382587c91b]. Counter staff should communicate this clearly before a customer pursues a warranty claim on a board. See [[procedures/warranty-claim-escalation]] for escalation guidance.
