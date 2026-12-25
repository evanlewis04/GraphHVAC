---
entity_type: regulations
entity_id: EPA-SNAP
slug: epa-snap
template_version: 2
template_name: regulation.md.j2
last_built: '2026-12-25T18:56:13+00:00'
source_chunks:
- anchor-epa-snap-rule-23-summary:0000:4cd1700304
- anchor-doe-residential-cac-rule:0026:c5f265027a
- anchor-doe-residential-cac-rule:0024:4660750284
- bulletin-epa-aim-act-summary:0000:2219085edc
- anchor-doe-residential-cac-rule:0106:9587f905d2
- bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973
- anchor-doe-residential-cac-rule:0081:4e39eaed2c
- anchor-epa-aim-act-final-rule:0003:42a22460b1
- anchor-epa-aim-act-final-rule:0002:04894e7d5f
- anchor-epa-aim-act-final-rule:0001:af9f4e07c2
synthesizer: llm
---

# EPA-SNAP

## Summary

The Significant New Alternatives Policy (SNAP) Program operates under Section 612 of the Clean Air Act (CAA), requiring EPA to evaluate substitutes for ozone-depleting chemicals in a comparative risk framework. EPA classifies substitutes as acceptable, acceptable subject to use conditions, acceptable subject to narrowed use limits, or unacceptable (prohibited) for specific end uses [anchor-epa-snap-rule-23-summary:0000:4cd1700304]. The evaluation criteria include flammability, toxicity, ecosystem impacts, local air quality, and global atmospheric effects [anchor-epa-snap-rule-23-summary:0000:4cd1700304].

SNAP directly governs which refrigerants may be used in HVAC/R equipment sold in the U.S. market by identifying and publishing approved refrigerant lists [anchor-doe-residential-cac-rule:0024:4660750284]. Manufacturers have cited the SNAP Program as a source of regulatory burden alongside DOE energy conservation standards, since it restricts which refrigerants are permissible in new equipment designs [anchor-doe-residential-cac-rule:0106:9587f905d2].

SNAP operates alongside — but is distinct from — the [[regulations/aim-act]], which controls bulk HFC production and import allowances and sets equipment-level GWP limits through the Technology Transitions Rule. The AIM Act Technology Transitions Rule effectively supersedes earlier SNAP listings for the most commercially significant equipment categories, establishing hard GWP cutoffs rather than a substitute-by-substitute approval process [bulletin-epa-aim-act-summary:0000:2219085edc].

SNAP Rule 23 (finalized April 23, 2021) added new listings for the refrigeration and air conditioning sector, listing certain substances as acceptable subject to use conditions or acceptable with narrowed use conditions [anchor-epa-snap-rule-23-summary:0000:4cd1700304]. Note that prior SNAP rulemakings (e.g., April 10, 2015) introduced allowances for flammable refrigerants in specific applications [anchor-doe-residential-cac-rule:0106:9587f905d2].

## Effective Dates

SNAP Rule 23 was finalized on **April 23, 2021** [anchor-epa-snap-rule-23-summary:0000:4cd1700304].

For the broader AIM Act Technology Transitions Rule — which builds on SNAP authority and establishes the most operationally significant current deadlines — restrictions take effect by equipment subsector [anchor-epa-aim-act-final-rule:0002:04894e7d5f]:

- **January 1, 2025:** Earliest manufacture and import restrictions take effect (or model year 2025 for some motor vehicle AC, no earlier than one year after rule publication) [anchor-epa-aim-act-final-rule:0002:04894e7d5f].
- **January 1, 2028:** Latest manufacture and import restrictions take effect across all covered sectors [anchor-epa-aim-act-final-rule:0002:04894e7d5f].
- **Three years after manufacture/import restriction dates:** Sale, distribution, and export of products containing higher-GWP HFCs prohibited [anchor-epa-aim-act-final-rule:0002:04894e7d5f].
- **Calendar year 2025 data (reports due March 31, 2026):** Annual reporting requirements begin for manufacturers and importers of covered RACHP equipment [anchor-epa-aim-act-final-rule:0003:42a22460b1].

For distributors, the operative cliff is **January 1, 2025**, after which new [[refrigerants/r-410a]] residential AC and heat pump equipment cannot be manufactured or imported. R-410A inventory already held at December 31, 2024 may continue to be sold and installed [bulletin-r-410a-phase-out-timeline:0000:ef1c9a2973].

## Affected Equipment

SNAP and the associated AIM Act Technology Transitions Rule cover the full RACHP (Refrigeration, Air Conditioning, and Heat Pump) sector. Key categories and their GWP cutoffs [bulletin-epa-aim-act-summary:0000:2219085edc]:

| Equipment Category | GWP Limit | Effective Date |
|---|---|---|
| Residential & light commercial AC / heat pumps | < 700 | January 1, 2025 |
| Variable refrigerant flow (VRF) systems | < 700 | January 1, 2026 |
| Chillers, industrial process refrigeration | Category-specific | 2025–2027 |

[[refrigerants/r-410a]] (GWP ~2088) does not qualify under the < 700 threshold. Primary compliant replacements are [[refrigerants/r-454b]] (GWP ~466) and [[refrigerants/r-32]] (GWP ~675) [bulletin-epa-aim-act-summary:0000:2219085edc].

Labeling requirements apply to **all** new products and components using HFCs, taking effect on the same date as the applicable manufacture and import restriction. Replacement components using higher-GWP HFCs must be labeled "for servicing existing equipment only" [anchor-epa-aim-act-final-rule:0003:42a22460b1].

Critically, components used to **repair existing RACHP systems** are not subject to manufacture, import, sale, distribution, or export restrictions — service refills of R-410A remain legal after the 2025 manufacture cutoff [anchor-epa-aim-act-final-rule:0002:04894e7d5f][bulletin-epa-aim-act-summary:0000:2219085edc].

Manufacturers across the OEM landscape — including [[manufacturers/carrier]], [[manufacturers/trane]], [[manufacturers/lennox]], [[manufacturers/daikin]], [[manufacturers/rheem]], [[manufacturers/goodman]], and [[manufacturers/york]] — are transitioning new residential equipment lines to compliant refrigerants ahead of or in response to these deadlines. See [[procedures/r-410a-retrofit-workflow]] for distributor-side transition handling.
