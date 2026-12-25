---
type: concept
topic: Supplier concentration
---

# Supplier Concentration

Where one supplier accounts for an outsized share of a single category, a
disruption (price hike, allocation cut, M&A) becomes an immediate operational
issue. This page lists the top supplier x category cells by revenue so the
operating team can see where second-source effort would pay off.

## Top supplier-category combinations (last 24 months)

| Supplier | Name | Category | SKUs | Revenue |
|---|---|---|---|---|
| [[suppliers/SUP-045]] | National Refrigerants | Refrigerant | 17 | $23,376,627 |
| [[suppliers/SUP-008]] | Carrier Enterprise | AirConditioner | 84 | $18,902,767 |
| [[suppliers/SUP-021]] | Goodman Distribution | AirConditioner | 91 | $17,685,964 |
| [[suppliers/SUP-008]] | Carrier Enterprise | HeatPump | 56 | $17,017,005 |
| [[suppliers/SUP-021]] | Goodman Distribution | HeatPump | 63 | $15,565,575 |
| [[suppliers/SUP-021]] | Goodman Distribution | PackageUnit | 124 | $14,580,666 |
| [[suppliers/SUP-009]] | Trane Supply | PackageUnit | 100 | $12,487,436 |
| [[suppliers/SUP-022]] | Mitsubishi Electric Trane HVAC | MiniSplit | 24 | $11,881,568 |
| [[suppliers/SUP-009]] | Trane Supply | AirConditioner | 49 | $11,532,381 |
| [[suppliers/SUP-009]] | Trane Supply | HeatPump | 42 | $10,966,727 |
| [[suppliers/SUP-012]] | Gemaire Distributors | HeatPump | 21 | $10,193,342 |
| [[suppliers/SUP-012]] | Gemaire Distributors | AirConditioner | 28 | $10,031,061 |
| [[suppliers/SUP-008]] | Carrier Enterprise | PackageUnit | 106 | $9,933,780 |
| [[suppliers/SUP-008]] | Carrier Enterprise | Furnace | 49 | $9,162,213 |
| [[suppliers/SUP-021]] | Goodman Distribution | Furnace | 49 | $9,105,904 |
| [[suppliers/SUP-010]] | Lennox PartsPlus | AirConditioner | 35 | $8,983,533 |
| [[suppliers/SUP-010]] | Lennox PartsPlus | HeatPump | 21 | $8,575,814 |
| [[suppliers/SUP-021]] | Goodman Distribution | AirHandler | 56 | $8,472,423 |
| [[suppliers/SUP-008]] | Carrier Enterprise | AirHandler | 42 | $7,899,086 |
| [[suppliers/SUP-010]] | Lennox PartsPlus | PackageUnit | 44 | $6,972,703 |
| [[suppliers/SUP-018]] | Hills Distribution | AirConditioner | 21 | $6,325,551 |
| [[suppliers/SUP-046]] | Honeywell Refrigerants | Refrigerant | 17 | $6,082,054 |
| [[suppliers/SUP-050]] | Mueller Streamline | Copper | 178 | $5,937,710 |
| [[suppliers/SUP-008]] | Carrier Enterprise | Coil | 210 | $5,899,370 |
| [[suppliers/SUP-011]] | Refrigeration Sales Corp | Compressor | 135 | $5,662,033 |
| [[suppliers/SUP-021]] | Goodman Distribution | Coil | 210 | $5,642,210 |
| [[suppliers/SUP-006]] | Goodin Company | Copper | 85 | $5,492,601 |
| [[suppliers/SUP-018]] | Hills Distribution | HeatPump | 14 | $5,320,625 |
| [[suppliers/SUP-073]] | DiversiTech | Copper | 86 | $5,200,629 |
| [[suppliers/SUP-009]] | Trane Supply | Furnace | 35 | $4,959,929 |
| [[suppliers/SUP-009]] | Trane Supply | AirHandler | 28 | $4,877,560 |
| [[suppliers/SUP-011]] | Refrigeration Sales Corp | Refrigeration | 75 | $4,487,544 |
| [[suppliers/SUP-012]] | Gemaire Distributors | AirHandler | 14 | $4,449,294 |
| [[suppliers/SUP-021]] | Goodman Distribution | MiniSplit | 12 | $4,267,788 |
| [[suppliers/SUP-021]] | Goodman Distribution | Motor | 274 | $4,210,076 |
| [[suppliers/SUP-016]] | Pacific Coast Parts | MiniSplit | 12 | $4,156,442 |
| [[suppliers/SUP-001]] | Global Industries | Ductwork | 326 | $4,017,717 |
| [[suppliers/SUP-012]] | Gemaire Distributors | Furnace | 12 | $3,896,733 |
| [[suppliers/SUP-061]] | Flanders | Filter | 330 | $3,738,378 |
| [[suppliers/SUP-010]] | Lennox PartsPlus | Furnace | 21 | $3,684,237 |
| [[suppliers/SUP-009]] | Trane Supply | Coil | 112 | $3,641,001 |
| [[suppliers/SUP-056]] | Hart & Cooley | Grille | 165 | $3,607,568 |
| [[suppliers/SUP-062]] | Glasfloss Industries | Filter | 327 | $3,560,610 |
| [[suppliers/SUP-010]] | Lennox PartsPlus | AirHandler | 14 | $3,285,439 |
| [[suppliers/SUP-008]] | Carrier Enterprise | Motor | 272 | $3,249,034 |
| [[suppliers/SUP-056]] | Hart & Cooley | Ductwork | 63 | $3,242,523 |
| [[suppliers/SUP-060]] | Royal Metal Products | Ductwork | 358 | $3,205,981 |
| [[suppliers/SUP-004]] | ABCO Distribution | Refrigerant | 17 | $3,123,072 |
| [[suppliers/SUP-012]] | Gemaire Distributors | Coil | 56 | $3,020,416 |
| [[suppliers/SUP-019]] | Team Air Distributing | Ductwork | 60 | $2,980,188 |

## Sources
- DuckDB: `SELECT primary_supplier_id, category, COUNT(*), SUM(extended_price) FROM skus JOIN orders USING(sku_id... -- see query above`
