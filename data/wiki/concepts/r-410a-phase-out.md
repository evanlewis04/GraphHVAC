---
type: concept
topic: R-410A phase-out exposure
---

# R-410A Phase-Out Exposure

The HFC phase-down under the AIM Act bans manufacture of new R-410A residential
equipment starting January 2025. Service refills and existing inventory remain
legal but tighten quickly. Customers concentrated on R-410A-tied SKUs need
replacement-system quotes (R-32 or R-454B) and refrigerant pre-buy guidance.

**Total 24-month revenue from R-410A-tied SKUs:** $74,963,722

## Top 25 customers by R-410A exposure

| Customer | Name | Segment | Region | 24mo R-410A revenue |
|---|---|---|---|---|
| [[customers/CUS-0848]] | Hendrix Air Conditioning | Residential Contractor | Southeast | $2,025,118 |
| [[customers/CUS-2248]] | Medina Heating & Cooling LLC | Residential Contractor | Southwest | $1,224,515 |
| [[customers/CUS-2675]] | Escobar & Rhodes Climate Control | Residential Contractor | Southeast | $1,189,046 |
| [[customers/CUS-2210]] | Beacon Development Group | Builder | West | $444,851 |
| [[customers/CUS-1558]] | Vega Heating & Air | Residential Contractor | Midwest | $443,449 |
| [[customers/CUS-3120]] | Redwood Refrigeration & Air | Residential Contractor | West | $420,447 |
| [[customers/CUS-0218]] | Escobar Air Conditioning | Residential Contractor | Southwest | $410,620 |
| [[customers/CUS-1973]] | Underwood Comfort Systems | Residential Contractor | Southeast | $407,813 |
| [[customers/CUS-2827]] | Farris Construction LLC | Builder | Southeast | $404,256 |
| [[customers/CUS-2418]] | Jennings Mechanical LLC | Commercial Contractor | Southeast | $364,925 |
| [[customers/CUS-0380]] | Sutton Building Company | Builder | Southeast | $339,652 |
| [[customers/CUS-0006]] | Granger Industrial Mechanical | Commercial Contractor | Southwest | $327,039 |
| [[customers/CUS-2948]] | Boerne Air Conditioning | Residential Contractor | Southwest | $326,199 |
| [[customers/CUS-1848]] | Lakeside Building Company | Builder | Southeast | $319,690 |
| [[customers/CUS-3233]] | Tucker Commercial HVAC Inc. | Commercial Contractor | West | $303,947 |
| [[customers/CUS-2317]] | Lujan Mechanical | Commercial Contractor | Southeast | $301,190 |
| [[customers/CUS-3160]] | Underwood Development Group | Builder | Southeast | $298,536 |
| [[customers/CUS-0776]] | Crenshaw & Pickett Mechanical Contractors | Commercial Contractor | Southeast | $290,705 |
| [[customers/CUS-3286]] | Trussville Builders | Builder | Southeast | $288,050 |
| [[customers/CUS-1967]] | Sandoval Development Group | Builder | Southeast | $283,404 |
| [[customers/CUS-2724]] | McBride Construction | Builder | West | $281,327 |
| [[customers/CUS-3356]] | Dalton Heating & Air Conditioning | Residential Contractor | West | $257,344 |
| [[customers/CUS-3196]] | Lujan Mechanical Services Co. | Commercial Contractor | Southeast | $248,777 |
| [[customers/CUS-0872]] | Dempsey Plumbing, Heating & Air | Residential Contractor | Southwest | $246,457 |
| [[customers/CUS-2861]] | Sexton Mechanical | Commercial Contractor | Southeast | $246,314 |

## Recommended actions
- Outreach to top-10 customers for replacement equipment quotes (route to [[refrigerants/r-32]] or [[refrigerants/r-454b]])
- Refrigerant pre-buy guidance ahead of Q4 price escalation
- Inventory triage: drawdown plan for R-410A SKUs at warehouses (see [[warehouses/]] pages)

## Sources
- DuckDB: `SELECT customer_id, SUM(extended_price) FROM orders_24mo o JOIN skus s ON o.sku_id=s.id WHERE s.refrigerant='R-410A' GROUP BY 1 ORDER BY 2 DESC`
- See also: [[refrigerants/r-410a]], [[concepts/supplier-concentration]]
