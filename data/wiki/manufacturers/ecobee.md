---
entity_type: manufacturers
entity_id: Ecobee
slug: ecobee
template_version: 2
template_name: manufacturer.md.j2
last_built: '2026-12-25T18:54:34+00:00'
source_chunks:
- bulletin-ecobee-tsb-2025-010-thermostat-power-c-wire:0000:af846f58e9
- ticket-counter-notes-2026-q1#CN-2026Q1-005:0000:5e030d6f42
- email-munch-s-supply-2025-12-25-price-increase-ecobee:0000:cb89f50984
- spec-parts-smart-thermostats-2026-12:0000:e994d0fe5a
synthesizer: llm
---

# Ecobee

## Overview

Ecobee is a smart thermostat manufacturer whose products are stocked by this distributor primarily through Munch's Supply as the supply channel [email-munch-s-supply-2025-12-25-price-increase-ecobee:0000:cb89f50984]. The line is positioned in the mid-to-upper tier of the smart thermostat market, sitting above [[manufacturers/emerson]] Sensi and Nest entry-level units but below proprietary communicating controls from [[manufacturers/carrier]], [[manufacturers/lennox]], and [[manufacturers/trane]] [spec-parts-smart-thermostats-2026-12:0000:e994d0fe5a]. Ecobee units are universal/non-proprietary, making them broadly compatible across equipment brands and a common upsell on retrofit jobs. Volume purchasing is a documented field pattern — multi-unit apartment orders have been placed through the Dallas warehouse [ticket-counter-notes-2026-q1#CN-2026Q1-005:0000:5e030d6f42].

## Product Categories

Ecobee's active catalog at this distributor covers two Smart Thermostat Pro models:

| SKU | Model | List (Dec 2026) | Tier-B |
|---|---|---|---|
| EB-STATE6LP-01 | Smart Thermostat Enhanced Pro | $203.45 | $160.73 |
| EB-STATE6P-01 | Smart Thermostat Premium Pro | $260.34 | $205.67 |

[spec-parts-smart-thermostats-2026-12:0000:e994d0fe5a][email-munch-s-supply-2025-12-25-price-increase-ecobee:0000:cb89f50984]

Both models require a steady 24 V common (C-wire) supply for reliable Wi-Fi and display operation. Units ship with an adapter for installs lacking a spare conductor; without it, relay chatter, blank screens, and dropped network connections are the typical failure modes [bulletin-ecobee-tsb-2025-010-thermostat-power-c-wire:0000:af846f58e9]. The Enhanced Pro (EB-STATE6LP-01) is the go-to replacement part referenced in service bulletins [bulletin-ecobee-tsb-2025-010-thermostat-power-c-wire:0000:af846f58e9].

**Pricing note:** A 2.5% list price increase took effect 2026-02-01, attributed to an annual cost adjustment by Munch's Supply. Orders placed before the effective date and shipping within 30 days were honored at prior pricing; volume above the 30-day average was billed at new pricing [email-munch-s-supply-2025-12-25-price-increase-ecobee:0000:cb89f50984].

## Regulatory Posture

_No source coverage._
