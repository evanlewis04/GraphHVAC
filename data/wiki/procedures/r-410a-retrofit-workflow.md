---
entity_type: procedures
entity_id: r-410a-retrofit-workflow
slug: r-410a-retrofit-workflow
template_version: 2
template_name: procedure.md.j2
last_built: '2026-12-25T18:55:23+00:00'
source_chunks:
- sop-r-410a-retrofit-customer-outreach:0000:2349bfb54c
- bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973
- ticket-counter-notes-2024-q4#CN-2024Q4-003:0000:ad20075b19
- sop-refrigerant-pre-buy-guidance:0000:75588b7bfe
- ticket-counter-notes-2025-q2#CN-2025Q2-010:0000:d87e4bdb59
- ticket-counter-notes-2026-q1#CN-2026Q1-030:0000:5ce5559793
- ticket-counter-notes-2026-q4#CN-2026Q4-006:0000:051e510560
- ticket-counter-notes-2026-q1#CN-2026Q1-004:0000:65320a5d18
- ticket-counter-notes-2026-q4#CN-2026Q4-002:0000:6e4e1f74c0
- ticket-counter-notes-2024-q1#CN-2024Q1-014:0000:aa8a4f2692
- ticket-counter-notes-2024-q1#CN-2024Q1-031:0000:ea58456c5c
- ticket-counter-notes-2025-q2#CN-2025Q2-014:0000:491a447221
synthesizer: llm
---

# r-410a-retrofit-workflow

## Purpose

This workflow supports proactive outreach and quoting for contractor customers with high [[refrigerants/r-410a]] exposure, helping them transition installed base and service inventory ahead of regulatory and pricing pressure. The [[regulations/aim-act]] Technology Transitions Rule prohibits new manufacture and import of R-410A residential AC and heat pump equipment as of 2025-01-01; new OEM model years ship in [[refrigerants/r-32]] or [[refrigerants/r-454b]] [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973]. R-410A bulk-refrigerant pricing is expected to climb 20–60% through the transition window as allowances compress to 60% of baseline through 2028 [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973]. The goal is to get replacement quotes in front of contractors before service costs on existing R-410A equipment become unpassable [sop-r-410a-retrofit-customer-outreach:0000:2349bfb54c].

## Steps

1. **Build the target call list.** Run the exposure query against `orders` joined to `skus` and `customers`, filtering for `skus.refrigerant = 'R-410A'` and 24-month extended price > $15K. This keeps each regional call list to roughly 50 customers. Adjust the threshold per the daily exec brief [sop-r-410a-retrofit-customer-outreach:0000:2349bfb54c].

2. **Prioritize pre-buy eligible accounts.** Cross-reference the call list against the pre-buy eligibility criteria: 24-month total revenue > $50K **and** R-410A revenue share > 30%. These accounts warrant a pre-buy conversation in addition to the replacement quote [sop-refrigerant-pre-buy-guidance:0000:75588b7bfe].

3. **Execute contractor outreach.** Use the standard residential outreach script: flag the 2025-01-01 manufacture cutoff, the 18% year-over-year refill price increase already observed, and the two available options — (a) replacement quotes pricing [[refrigerants/r-32]] or [[refrigerants/r-454b]] equivalents against the customer's historical R-410A SKU list, and (b) pre-buy on refill cylinders to lock 2024 pricing for the 2025 service season [sop-r-410a-retrofit-customer-outreach:0000:2349bfb54c].

4. **Quote replacement equipment.** Pull the customer's R-410A equipment purchases from the last 5 years from the ERP and generate side-by-side pricing for R-32 or R-454B equivalents. OEMs including [[manufacturers/lennox]] and [[manufacturers/carrier]] have confirmed 2025 product-line mixes shifting to these refrigerants [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973].

5. **Structure pre-buy contracts where applicable.** Maximum pre-buy quantity is 18 months of trailing 24-month R-410A consumption, capped at 200 25-lb cylinders per customer. Price at spot + 8%. Require monthly draw-downs; bill storage at $0.85/cylinder/month after month 2. Customer takes possession at our warehouse — do not hold unallocated inventory [sop-refrigerant-pre-buy-guidance:0000:75588b7bfe].

6. **Tag ERP SKUs.** Confirm every R-410A SKU is tagged in the `skus.refrigerant` column so exposure queries remain one-step throughout the transition [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973].

7. **Inventory triage by 2024-Q4.** Identify R-410A SKUs to draw down vs. stockpile. Distributor inventory already on hand at 2024-12-31 may continue to be sold and installed [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973].

> **Note on forward buys for replacement refrigerants:** Forward buys on [[refrigerants/r-32]] and [[refrigerants/r-454b]] are not currently offered — supply is high-priced but not allocated. Revisit if supplier allocation notices appear [sop-refrigerant-pre-buy-guidance:0000:75588b7bfe].

## Citations

- [sop-r-410a-retrofit-customer-outreach:0000:2349bfb54c] — R-410A retrofit customer outreach playbook (Sales Ops, 2024-Q1): target list query, outreach script, replacement quote and pre-buy offer structure.
- [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973] — R-410A phase-out operational timeline: AIM Act cutoff dates, bulk-refrigerant price trajectory, distributor-side action checklist.
- [sop-refrigerant-pre-buy-guidance:0000:75588b7bfe] — Refrigerant pre-buy guidance (Inventory Ops, 2024-Q3): eligibility criteria, quantity caps, pricing formula, storage terms, and R-32/R-454B forward-buy policy.
