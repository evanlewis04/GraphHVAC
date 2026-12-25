---
source_id: sop-price-book-update-procedure
type: markdown
bucket: sops
title: Price book update procedure
issuer: Internal Ops
doc_date: 2025-05-21
license: synthetic-internal
---

# Price book update procedure

Owner: Pricing. Internal SOP. Last reviewed 2025-05-21.

## Cadence

The price book is refreshed every quarter. Supplier changes between refreshes follow [[sops/tariff-response-playbook]].

## Steps

Load the new supplier costs into staging, apply the margin policy for each category, produce the proposed price book, review it with sales and the pricing committee, then publish it to the ERP and the counter terminals.

## Audit

Every update between refreshes is logged with the supplier letter it came from, the SKUs affected and the effective date.

## Telling customers

The top 25 customers by 24-month revenue hear from their rep directly. Everyone else gets the bulletin email.
