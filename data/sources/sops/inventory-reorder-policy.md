---
source_id: sop-inventory-reorder-policy
type: markdown
bucket: sops
title: Inventory reorder policy
issuer: Internal Ops
doc_date: 2024-07-15
license: synthetic-internal
---

# Inventory reorder policy

Owner: Purchasing. Internal SOP. Last reviewed 2024-07-15.

## When we reorder

A reorder is triggered when on-hand plus on-order quantity drops below the reorder point set for that SKU and branch.

## Setting the reorder point

Reorder points are recalculated every quarter from the trailing 26 weeks of demand. Safety stock is 1.5× weekly demand for cooling-season SKUs (May to August) and 1.2× for everything else.

## Long lead times

Suppliers with lead times over six weeks, mostly ocean freight, carry a manual override per category set by purchasing.

## Slow movers

SKUs with no sale at a branch in 12 months are moved to the nearest distribution center. Branches order them as needed.

## Overrides

Counter staff cannot bypass reorder points without VP Ops approval. Stock-outs are logged in the inventory exception log.
