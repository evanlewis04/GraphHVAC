---
entity_type: procedures
entity_id: supplier-consolidation-post-mna
slug: supplier-consolidation-post-mna
template_version: 2
template_name: procedure.md.j2
last_built: '2026-12-25T18:55:28+00:00'
source_chunks:
- sop-supplier-consolidation-post-mna:0000:014bd6862b
- sop-price-book-update-procedure:0000:9150bb0c62
- sop-supplier-bulletin-triage:0000:9620fe3cf5
- sop-tariff-response-playbook:0000:48e5f73ab0
- sop-supplier-rebate-tracking:0000:4355cac00f
- anchor-doe-residential-cac-rule:0028:78d706b95d
- sop-storm-and-heat-wave-readiness:0000:b3b3b6672c
- email-internal-2026-02-10-dead-stock-list:0000:815b374fac
- sop-compressor-core-returns:0000:a21d750220
- anchor-doe-residential-cac-rule:0021:d4bfadd27d
- sop-new-sku-setup:0000:182079f2df
- sop-new-customer-onboarding:0000:8cc9ae717e
synthesizer: llm
---

# supplier-consolidation-post-mna

## purpose

When we acquire a regional distributor, we inherit a tangled web of supplier relationships — typically 6–15 — that overlap with our existing ones, often at worse price tiers, different rebate enrollments, and mismatched payment terms [sop-supplier-consolidation-post-mna:0000:014bd6862b]. This procedure exists to collapse that inherited list into a single consolidated supplier roster within 90 days of close, with combined purchase volume applied to the best price tier we qualify for [sop-supplier-consolidation-post-mna:0000:014bd6862b].

## steps

### Day 0–14 — Inventory the inherited supplier list

1. Pull the acquired company's last 12 months of purchase orders [sop-supplier-consolidation-post-mna:0000:014bd6862b].
2. For each supplier, capture: total spend, categories supplied, current price tier, rebate enrollment, payment terms, and any contracts in force [sop-supplier-consolidation-post-mna:0000:014bd6862b].
3. Cross-reference against our existing supplier list and tag every supplier as one of [sop-supplier-consolidation-post-mna:0000:014bd6862b]:
   - **Both** — we already buy from them.
   - **New** — they hold a relationship we don't.
   - **Drop candidate** — single-line, low volume, replaceable.
4. Pull rebate-program eligibility on combined volume. Major suppliers including [[manufacturers/lennox]], [[manufacturers/carrier]], and [[manufacturers/trane]] all have volume tiers we may now qualify for under their respective distribution programs [sop-supplier-consolidation-post-mna:0000:014bd6862b].

### Day 14–45 — Supplier conversations

Work through the tags in order [sop-supplier-consolidation-post-mna:0000:014bd6862b]:

1. **Both suppliers first.** Call the regional rep, present the new combined volume, and get the best available price tier locked in writing.
2. **New suppliers second.** Decide whether to keep them (if they add genuine category depth not covered by existing relationships) or transition their volume to a **Both** supplier. Suppliers we keep go through standard credit and onboarding.
3. **Drop candidates last.** Wind down open POs and issue formal notice of intent to discontinue.

Where pricing changes result from renegotiated supplier agreements, follow the [[procedures/tariff-response-playbook]] cadence for updating cost inputs and notifying the pricing committee [sop-tariff-response-playbook:0000:48e5f73ab0].

Any supplier bulletins received during the consolidation window — price changes, allocation notices, new rebate programs — must be routed and tagged per the standard supplier bulletin triage process before they reach this procedure [sop-supplier-bulletin-triage:0000:9620fe3cf5].

### Day 45–90 — Rationalize and close out

- Finalize the consolidated supplier list.
- Confirm all rebate program enrollments have been updated to reflect combined volume. Accrue expected rebates monthly as a reduction to cost of goods sold, and reconcile against supplier statements quarterly [sop-supplier-rebate-tracking:0000:4355cac00f].
- Once new cost agreements are live, trigger a price book update for all affected SKUs per the standard price book update procedure [sop-price-book-update-procedure:0000:9150bb0c62].
- Ensure any new supplier SKUs are set up in the ERP with all required fields: manufacturer, part number, category, unit cost, list price, and primary supplier [sop-new-sku-setup:0000:182079f2df].

**Target:** one supplier list, best available tier, all rebates enrolled — by Day 90 of close [sop-supplier-consolidation-post-mna:0000:014bd6862b].

## citations

| Chunk ID | Source | Relevance |
|---|---|---|
| [sop-supplier-consolidation-post-mna:0000:014bd6862b] | sop-supplier-consolidation-post-mna | Primary SOP — all phases and tagging logic |
| [sop-tariff-response-playbook:0000:48e5f73ab0] | sop-tariff-response-playbook | Pricing committee process for cost changes |
| [sop-supplier-bulletin-triage:0000:9620fe3cf5] | sop-supplier-bulletin-triage | Bulletin routing during consolidation window |
| [sop-supplier-rebate-tracking:0000:4355cac00f] | sop-supplier-rebate-tracking | Rebate accrual and reconciliation cadence |
| [sop-price-book-update-procedure:0000:9150bb0c62] | sop-price-book-update-procedure | Triggering price book refresh post-consolidation |
| [sop-new-sku-setup:0000:182079f2df] | sop-new-sku-setup | Required fields for newly onboarded supplier SKUs |
