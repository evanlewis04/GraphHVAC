---
source_id: bulletin-trane-tsb-2025-010-a2l-sensor-setup
type: markdown
bucket: bulletins
title: Trane TSB 2025-010 — Refrigerant leak sensor setup after a control board change
issuer: Trane (synthetic)
manufacturer: Trane
refrigerants:
- R-454B
doc_date: 2025-01-08
license: synthetic-internal
---

# Trane Technical Service Bulletin 2025-010

**Subject:** Refrigerant leak sensor setup after a control board change  
**Date:** 2025-01-08  
**To:** Service and parts managers

## Models affected

- TSK036A3S000000 (3 Ton Rooftop Cooling 208/230-3 R-454B)
- TSK036A4S000000 (3 Ton Rooftop Cooling 460-3 R-454B)
- TSK150A4S000000 (12.5 Ton Rooftop Cooling 460-3 R-454B)
- YSK180A4S000000 (15 Ton Rooftop Gas/Electric 460-3 R-454B)

Similar models in the same families are included.

## Situation

After a control board change, some rooftop units report a leak sensor fault with no refrigerant present. The replacement board has not stored the correct refrigerant type, so it reads a healthy sensor relay backwards.

## Solution

At the service menu, set the refrigerant type to R-410A, save, then set it back to R-454B and save again. Cycle power and confirm the sensor status reads normal. If the fault returns, check the sensor harness, then replace the mitigation board with CNT08334.

## Field action

Do this check whenever a board is replaced on an R-454B rooftop unit. Record the before and after status on the startup sheet.

## Parts

- CNT08334: Trane OEM A2L Mitigation Board R-454B (our SKU CTL-TRA-CNT08334)

## Claiming

This is a setup or maintenance item, so labor and parts are not covered under the parts warranty.

*Synthetic example for this demo. Not issued by Trane.*
