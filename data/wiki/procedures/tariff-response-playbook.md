---
entity_type: procedures
entity_id: tariff-response-playbook
slug: tariff-response-playbook
template_version: 2
template_name: procedure.md.j2
last_built: '2026-12-25T18:56:04+00:00'
source_chunks:
- sop-supplier-bulletin-triage:0000:9620fe3cf5
- sop-tariff-response-playbook:0000:48e5f73ab0
- sop-price-book-update-procedure:0000:9150bb0c62
- email-carrier-tariff-passthrough-2025-03:0000:c1e7dd2120
- sop-supplier-consolidation-post-mna:0000:014bd6862b
- email-dobbs-refrigeration-air-2025-07-14-tariff-question:0000:fd199067aa
- sop-top-customer-pricing-communication:0000:12c6c4710a
- email-refrigeration-sales-corp-2025-04-10-price-increase-copeland:0000:7a839336e4
- email-walton-commercial-hvac-2026-08-19-tariff-question:0000:e56c81e456
- anchor-doe-residential-cac-rule:0029:ed3ac76d8e
- anchor-doe-residential-cac-rule:0028:78d706b95d
- email-goodman-distribution-2025-02-18-price-increase-amana:0000:adc2102edd
synthesizer: llm
---

# tariff-response-playbook

## Purpose

This playbook defines how the organization responds to tariff-driven supplier price changes or allocation cuts. It is owned by VP Operations and applies any time a supplier announces a price increase >5% attributed to tariffs (Section 232 steel/aluminum, Section 301 China, anti-dumping, etc.), an allocation reduction, or when a major OEM — including [[manufacturers/carrier]], [[manufacturers/trane]], [[manufacturers/lennox]], [[manufacturers/goodman]], [[manufacturers/rheem]], [[manufacturers/york]], or [[manufacturers/daikin]] — publishes an out-of-cycle price-list update [sop-tariff-response-playbook:0000:48e5f73ab0].

Bulletins are routed here from the supplier inbox triage process: any email tagged `pricing`, `allocation`, or `tariff` triggers this playbook [sop-supplier-bulletin-triage:0000:9620fe3cf5].

---

## Steps

### Day 0 — Within 4 hours of bulletin receipt

1. **Confirm triage.** Verify the bulletin has been tagged per the supplier bulletin triage SOP before proceeding [sop-supplier-bulletin-triage:0000:9620fe3cf5].
2. **Pull exposure.** Query the staging DuckDB to calculate 24-month revenue at risk for the affected manufacturer and category [sop-tariff-response-playbook:0000:48e5f73ab0]:
   ```sql
   SELECT s.id AS sku_id, s.manufacturer, s.category,
          SUM(o.extended_price) AS revenue_24mo
   FROM orders o
   JOIN skus s ON o.sku_id = s.id
   WHERE s.manufacturer = :manufacturer
     AND s.category = :category
     AND o.order_date >= CURRENT_DATE - INTERVAL 24 MONTH
   GROUP BY 1, 2, 3
   ORDER BY revenue_24mo DESC;
   ```
3. **Identify top-N customers** for the affected SKUs [sop-tariff-response-playbook:0000:48e5f73ab0].
4. **Confirm substitute availability** across suppliers for the affected category [sop-tariff-response-playbook:0000:48e5f73ab0].

### Day 1 — Pricing decision

The pricing committee (VP Ops + CFO + sales lead) selects one of three options [sop-tariff-response-playbook:0000:48e5f73ab0]:

- **Pass-through:** increase >7% and substitutes exist below the new price → pass through immediately to protect margin.
- **Partial absorption:** increase 3–7% → typically absorb half through end-of-quarter to protect customer relationships.
- **Full absorption:** reserved for strategic SKUs or contractually locked customers.

Real-world examples requiring Day 1 decisions include the [[manufacturers/carrier]] 4.2% Section 301 pass-through on the 24ABC6, 24ANB7, and 25HCC5 residential lines effective 2025-03-17 [email-carrier-tariff-passthrough-2025-03:0000:c1e7dd2120], the [[manufacturers/goodman]] / [[manufacturers/daikin]] / [[manufacturers/amana]] 8% tariff-driven increase effective 2025-04-01 [email-goodman-distribution-2025-02-18-price-increase-amana:0000:adc2102edd], and the [[manufacturers/copeland]] 9% increase on compressors and refrigeration parts effective 2025-05-19 [email-refrigeration-sales-corp-2025-04-10-price-increase-copeland:0000:7a839336e4].

### Customer communication

- Top-25 customers by 24-month revenue are contacted by their account rep via phone call, followed by a written email confirmation. Same-day contact is required for tariff and allocation changes [sop-top-customer-pricing-communication:0000:12c6c4710a].
- All remaining customers receive a bulletin email [sop-price-book-update-procedure:0000:9150bb0c62].
- When customers ask how much of an increase is tariff-related, reps cite manufacturer letters attributing increases to metals, parts tariffs, and refrigerant transitions, and offer to forward the original supplier letters as documentation [email-dobbs-refrigeration-air-2025-07-14-tariff-question:0000:fd199067aa][email-walton-commercial-hvac-2026-08-19-tariff-question:0000:e56c81e456].

### Price book update

Supplier cost changes are loaded into staging, margin policy is applied per category, and the revised price book is reviewed by sales and the pricing committee before publishing to the ERP and counter terminals. Every between-cycle update is logged with the source supplier letter, affected SKUs, and effective date [sop-price-book-update-procedure:0000:9150bb0c62].

### In-flight PO protection

Track supplier grace windows carefully — these vary by bulletin. Examples: [[manufacturers/carrier]] honored old pricing on POs shipping by 2025-03-31 [email-carrier-tariff-passthrough-2025-03:0000:c1e7dd2120]; [[manufacturers/copeland]] protected orders entered before the effective date if they shipped complete within 45 days [email-refrigeration-sales-corp-2025-04-10-price-increase-copeland:0000:7a839336e4]; [[manufacturers/goodman]]/[[manufacturers/daikin]]/[[manufacturers/amana]] did not adjust open orders but required quotes older than 30 days to be refreshed [email-goodman-distribution-2025-02-18-price-increase-amana:0000:adc2102edd].

### Supplier consolidation consideration

If a tariff event reveals over-dependence on a single supplier or category, escalate to the [[procedures/supplier-consolidation-post-mna]] SOP to evaluate cross-supplier volume rebalancing [sop-supplier-consolidation-post-mna:0000:014bd6862b].

---

## Citations

| Chunk | Source |
|---|---|
| [sop-tariff-response-playbook:0000:48e5f73ab0] | Tariff response playbook SOP (VP Ops, 2024-Q1) |
| [sop-supplier-bulletin-triage:0000:9620fe3cf5] | Supplier bulletin triage SOP (Purchasing, 2023-Q3) |
| [sop-price-book-update-procedure:0000:9150bb0c62] | Price book update procedure (Pricing, 2025-05-21) |
| [sop-top-customer-pricing-communication:0000:12c6c4710a] | Top customer pricing communication SOP (Sales, 2026-03-21) |
| [email-carrier-tariff-passthrough-2025-03:0000:c1e7dd2120] | Carrier Enterprise — 2025-03 tariff pass-through email |
| [email-goodman-distribution-2025-02-18-price-increase-amana:0000:adc2102edd] | Goodman Distribution — Amana/Daikin/Goodman 8% increase email |
| [email-refrigeration-sales-corp-2025-04-10-price-increase-copeland:0000:7a839336e4] | Refrigeration Sales Corp — Copeland 9% increase email |
| [email-dobbs-refrigeration-air-2025-07-14-tariff-question:0000:fd199067aa] | Dobbs Refrigeration & Air — customer tariff question email |
| [email-walton-commercial-hvac-2026-08-19-tariff-question:0000:e56c81e456] | Walton Commercial HVAC — customer tariff question email |
| [sop-supplier-consolidation-post-mna:0000:014bd6862b] | Supplier consolidation post-M&A SOP (VP Ops, 2024-Q1) |
