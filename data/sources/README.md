# Source corpus

Input documents for the ingestion pipeline. Every document fed to ingest
must be declared in [`manifest.yaml`](manifest.yaml).

## Layout

| Directory     | Contents                                                            |
| ------------- | ------------------------------------------------------------------- |
| `manuals/`    | One install guide (markdown, synthetic-internal).                   |
| `bulletins/`  | Manufacturer and regulatory bulletins (markdown, synthetic-internal), plus three real EPA/DOE PDFs. |
| `sops/`       | Internal procedure docs (markdown, synthetic-internal).             |
| `tickets/`    | Service-ticket exports (JSONL, synthetic-internal).                 |
| `emails/`     | Supplier email threads (markdown or `.eml`, synthetic-internal).    |
| `specs/`      | Price lists and spec sheets (CSV, synthetic-internal).              |

## License buckets

- **public-domain / redistributable** — checked into the repo.
- **reference-only** — real public documents, listed with a `fetch:` URL. The
  three EPA/DOE PDFs are US government works, so copies are checked in;
  `scripts/fetch_anchors.py` restores them if missing.
- **synthetic-internal** — generated for this project, checked in.

When adding a real anchor doc, default to `reference-only` unless you've
confirmed it's freely redistributable.

See [`manifest.yaml`](manifest.yaml) for the entry schema.

## Where the synthetic data comes from

The company, its customers, its people and every order, email and ticket are
made up. `src/ingest/synthetic.py` builds the sales data and
`scripts/generate_corpus.py` builds most of the documents from the same product
and customer tables, so a part number in a generated email also exists in the
ERP data. A few showcase documents are written by hand and mention some models
that aren't in those tables.

### Published sources

**Size, margin, product mix and seasonality**

- Watsco [FY2025 10-K](https://www.sec.gov/Archives/edgar/data/105016/000119312526082486/wso-20251231.htm)
  and its [Exhibit 13](https://www.sec.gov/Archives/edgar/data/105016/000119312526082486/wso-ex13.htm)
- [ACR Group FY2006 10-K](https://www.sec.gov/Archives/edgar/data/0000711307/000119312506121238/d10k.htm),
  the closest match in size ($204M)
- [Pameco FY2000 filing](https://www.sec.gov/Archives/edgar/data/0001036283/000093176300001420/0000931763-00-001420.txt)
- HARDI monthly sales reports, such as [December 2025](https://hardinet.org/posts/press-release/hardi-distributors-report-2-4-revenue-increase-in-december)
- AHRI [shipment statistics](https://www.ahrinet.org/sites/default/files/2026-02/December2025StatisticalRelease.pdf)
- EIA home energy survey, for [heating](https://www.eia.gov/consumption/residential/data/2020/state/pdf/State%20Space%20Heating.pdf)
  and [cooling](https://www.eia.gov/consumption/residential/data/2020/state/pdf/State%20Air%20Conditioning.pdf) equipment by state
- Census [business counts, 2022](https://www2.census.gov/programs-surveys/susb/tables/2022/us_state_naics_detailedsizes_2022.xlsx)

**Part numbers and prices**

- Model number guides and catalogs, such as [Goodman](https://www.webstaurantstore.com/documents/pdf/brochure/goodman_product_catalog_amst.pdf),
  [Carrier](https://www.shareddocs.com/hvac/docs/1009/Public/08/26SCA5-02PD.pdf),
  [Copeland](https://media.copeland.com/9b25fb4a-3f19-40ee-bd2a-b16d005b5c82/Copeland%20LP%20Warranty%20Policy.pdf)
  and [MARS](https://media.distributordatasolutions.com/xlsx_mars/2023q1/documents/b929521f90df2f245ccefc38bd7e27564c894be0.pdf)
- Online retail listings, scaled down to estimate distributor cost
- Refrigerant price history from archived pages of [one online seller](https://web.archive.org/web/20250524230431/https://refrigerantscenter.com/),
  with the R-454B peak lowered toward [trade press reports](https://www.contractingbusiness.com/refrigeration/article/55288344/cold-truth-the-r-454b-shortage)
- Manufacturer price increases from two trackers, [Paschal](https://gopaschal.com/resources/2026-hvac-price-increases/)
  and [The HVAC Brief](https://thehvacbrief.com/hvac-prices-2026/), not from the makers' own letters

**Document formats and rules**

- Service bulletins from [Carrier](https://www.hvactechgroup.com/files/Carrier%20DSB14-0012.pdf)
  and [Goodman](https://mobile.goodmanmfg.com/mobileapp/stellent/Toolkit/TechServices/SB/goodman/SA-All/SA-021+Service+End+Bells+for+Four-Wire+ECM+Motors.pdf)
- A [Mueller price letter](https://static1.squarespace.com/static/5aadb0c9d274cb972ff2b2e5/t/689b2aea26c1375da038032e/1754999530430/9-1+Mueller+Streamline+Price+Change.pdf)
  and a [Goodman warranty claim form](https://apps.goodmanmfg.com/brochures/files/55e9a29927696Goodman%20Warranty%20Claim%20Form.pdf)
- Distributor return and credit policies, such as [HVACDirect](https://hvacdirect.com/return-policy.html)
  and [Fortress](https://fortressacsupply.com/terms/)
- EPA rules on [refrigerant sales](https://www.epa.gov/section608/refrigerant-sales-restriction)
  and the [2026 change to the R-410A install deadline](https://www.govinfo.gov/content/pkg/FR-2026-05-26/html/2026-10387.htm)

### What isn't realistic

- About 200 of the 12,495 part numbers are real published numbers. The rest
  follow the makers' patterns and haven't been checked against a catalog, so
  some don't exist.
- Bulletins and price notices use real company names, but their contents are
  invented. Don't treat them as advice from those companies.
- One distributor rarely sells Carrier, Trane, Lennox and Goodman together. This
  one does, so there are more suppliers to compare.
- No filing gives margin by product category. Those figures are my estimates.
- Some part details came from search summaries, not from opening the original
  page.
- Service tickets aren't tied to specific ERP invoices.
