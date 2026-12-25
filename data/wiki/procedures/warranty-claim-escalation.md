---
entity_type: procedures
entity_id: warranty-claim-escalation
slug: warranty-claim-escalation
template_version: 2
template_name: procedure.md.j2
last_built: '2026-12-25T18:56:11+00:00'
source_chunks:
- sop-supplier-defective-returns:0000:86ab817876
- sop-warranty-claim-escalation:0000:f84fc045a9
- sop-price-book-update-procedure:0000:9150bb0c62
- bulletin-larkin-tsb-2026-010-electric-defrost-heaters:0000:1a1215ec1d
- bulletin-bohn-tsb-2025-010-electric-defrost-heaters:0000:90e5e5e3a7
- ticket-warranty-claims-2024-q4#WC-2024Q4-040:0000:ddf13e3e6a
- manual-synth-install-residential-condenser:0000:dc2822e656
- ticket-warranty-claims-2025-q3#WC-2025Q3-021:0000:7d4fdddf4b
- ticket-warranty-claims-2024-q1#WC-2024Q1-036:0000:ed9c1f92c4
- ticket-warranty-claims-2026-q1#WC-2026Q1-021:0000:27fb331686
- bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912
- ticket-warranty-claims-2024-q4#WC-2024Q4-028:0000:6241f2edf4
synthesizer: llm
---

# warranty-claim-escalation

## Purpose

This SOP defines how the warranty desk and customer-facing staff route contractor warranty claims through three tiers of authority, ensuring timely resolution and protecting contractor relationships. It applies to all defective-part returns and OEM warranty disputes handled at the counter or through the warranty desk [sop-warranty-claim-escalation:0000:f84fc045a9]. Claims that remain open beyond 60 days without supplier resolution feed into this escalation process from the standard defective-returns workflow [sop-supplier-defective-returns:0000:86ab817876].

---

## Steps

### Tier 1 — Counter Staff (Day 0)

Counter staff or phone-line CSR receives the warranty claim. Required packet [sop-warranty-claim-escalation:0000:f84fc045a9]:

- Original invoice (date, customer, SKU, serial #)
- Failure description from the contractor
- Photos of the failed part on installed equipment
- Service tech name and certification card #

If the SKU is within the OEM's standard warranty window **and** the failure mode matches a known manufacturer TSB, counter staff processes the swap directly. Replacement ships within 24 hours; SKU flows back to the manufacturer warranty pool [sop-warranty-claim-escalation:0000:f84fc045a9].

**Example TSB-backed swaps processed at Tier 1:**
- [[manufacturers/heil]] inducer motor failures matching bulletin criteria (noise, slow start, code 31) [bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912]
- Bohn/Larkin defrost heater failures with documented icing patterns [bulletin-bohn-tsb-2025-010-electric-defrost-heaters:0000:90e5e5e3a7][bulletin-larkin-tsb-2026-010-electric-defrost-heaters:0000:1a1215ec1d]

---

### Tier 2 — Service Ops (Day 1–3)

Escalate from Tier 1 if **any** of the following apply [sop-warranty-claim-escalation:0000:f84fc045a9]:

- SKU is **outside** the standard OEM warranty window but contractor claims extended-warranty coverage
- Failure mode is **not** documented in a manufacturer TSB
- Customer has had **>3 warranty claims for the same SKU** in the same quarter
- Total claim value **>$2,500**

Service ops opens an OEM warranty case with photos and contractor install records. Track in the warranty log.

| Outcome | SLA |
|---|---|
| Denial | 5 business days |
| Approval + ship | 10 business days |

**Example tickets routed to Tier 2:**
- [[manufacturers/goodman]] hub cracking on two separate models across quarters (repeat pattern, same failure mode) [ticket-warranty-claims-2024-q4#WC-2024Q4-040:0000:ddf13e3e6a][ticket-warranty-claims-2026-q1#WC-2026Q1-021:0000:27fb331686]
- [[manufacturers/carrier]] coil with third nitrogen loss since install — repeat claim on same SKU [ticket-warranty-claims-2025-q3#WC-2025Q3-021:0000:7d4fdddf4b]

---

### Tier 3 — VP Operations (Day 5+)

Escalate to VP Ops if the OEM denies a claim where the contractor has a strong case — e.g., a TSB existed but was not communicated, or a known production-date defect is involved [sop-warranty-claim-escalation:0000:f84fc045a9].

VP Ops chooses one of three paths [sop-warranty-claim-escalation:0000:f84fc045a9]:

1. **Eat the cost** internally to preserve the contractor relationship
2. **Push the OEM** via the regional rep; leverage allocation re-balance as pressure
3. **Decline the contractor**

Decision rule: most denials are absorbed internally if total exposure is **<$5K** and the customer's 24-month revenue exceeds **$50K** [sop-warranty-claim-escalation:0000:f84fc045a9].

---

### Supplier-Side Tracking (Ongoing)

The warranty desk files claims with the supplier within **10 days** of receiving a defective part and holds the part until the supplier requests it or 30 days after credit is issued. Claims open more than **60 days** are reviewed monthly with the supplier rep before triggering escalation [sop-supplier-defective-returns:0000:86ab817876].

For suppliers operating on a **defective allowance** model (credit on invoice rather than return), parts are scrapped after count is recorded [sop-supplier-defective-returns:0000:86ab817876].

---

## Citations

| Chunk ID | Source |
|---|---|
| [sop-warranty-claim-escalation:0000:f84fc045a9] | Warranty claim escalation SOP (Customer Service, 2023-Q4) |
| [sop-supplier-defective-returns:0000:86ab817876] | Returning defective goods to suppliers SOP (Warranty desk, 2025-06-25) |
| [bulletin-heil-tsb-2025-011-inducer-motor-noise:0000:36b682d912] | Heil TSB 2025-011 — Inducer motor noise and slow starts |
| [bulletin-bohn-tsb-2025-010-electric-defrost-heaters:0000:90e5e5e3a7] | Bohn TSB 2025-010 — Electric defrost heaters |
| [bulletin-larkin-tsb-2026-010-electric-defrost-heaters:0000:1a1215ec1d] | Larkin TSB 2026-010 — Electric defrost heaters |
| [ticket-warranty-claims-2024-q4#WC-2024Q4-040:0000:ddf13e3e6a] | WC-2024Q4-040 — Goodman hub crack, WH-NSH |
| [ticket-warranty-claims-2026-q1#WC-2026Q1-021:0000:27fb331686] | WC-2026Q1-021 — Goodman hub crack, WH-CHI |
| [ticket-warranty-claims-2025-q3#WC-2025Q3-021:0000:7d4fdddf4b] | WC-2025Q3-021 — Carrier coil nitrogen loss, WH-ATL |
