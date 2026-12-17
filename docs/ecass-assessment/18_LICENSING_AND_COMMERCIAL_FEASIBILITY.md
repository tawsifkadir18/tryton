# 18 — Licensing and Commercial Feasibility

This is not legal advice. The licence facts below come from the package metadata in the local environment (`pip-licenses`, `package.json`) and the repository's licence files. Commercial conclusions should be confirmed by a lawyer before the bid is signed.

## 1. Licences of the stack

| Component | Licence | Effect |
|---|---|---|
| `trytond` (server) and all 221 modules in the repo | **GPL-3.0-or-later** | Free to use, modify, host and sell services. If you *distribute* modified or derived code, you must distribute it under GPL-3 with source |
| Sao (web client) | GPL-3.0+ | Same; its JavaScript is sent to browsers, so its source must be available to users (it is, upstream) |
| `proteus` (scripting client) | LGPL-3.0-or-later | Use from any program |
| `relatorio` (reports), `html2text` | GPL-3.0-or-later | Same as trytond |
| `psycopg` 3 | LGPL-3.0 | Library use is fine |
| `pycountry` | LGPL-2.1 | Fine |
| `python-stdnum`, `num2words`, `ldap3` | LGPL | Fine |
| `qrcode` | BSD (the metadata also carries an "Other/Proprietary" classifier; the project's licence file is BSD — confirm before shipping) | Fine |
| Other Python packages (≈ 350) | MIT / BSD / Apache-2.0 / MPL-2.0 / PSF | Permissive |
| Sao front-end libraries (jQuery, Bootstrap 3, etc.) | MIT / ISC / Apache-2.0 | Permissive |
| PostgreSQL | PostgreSQL licence (permissive) | Fine |
| LibreOffice (PDF conversion) | MPL-2.0 | Used as an external program |

Full list: `pip-licenses` output (364 rows), regenerable with `pip-licenses --format=csv` in the venv.

There are **no licence fees, no per-user fees and no module fees** for any Tryton component.

## 2. What GPL means for this bid

| Question | Answer |
|---|---|
| Can a company sell a Tryton-based solution to E-CASS? | **Yes.** GPL allows charging for distribution, implementation, hosting and support |
| Is a reseller/distributor authorisation needed (RFQ §10, §11)? | No authorisation is needed from the Tryton Foundation or anyone else: the GPL itself grants the rights to use, modify and distribute. The bid should state this explicitly and attach the licence text. Evaluators may expect a vendor letter, so explain it in the cover letter |
| Can we keep the custom modules (`ecass_*`) proprietary? | Not if we hand them to E-CASS: they are derived works of GPL code, so E-CASS receives them under GPL-3 with source and may share them. If only hosted as SaaS and never distributed, GPL-3 (not AGPL) does not require source release — **but** keeping the client's own system closed conflicts with the RFQ's data-ownership and portability expectations. Recommendation: deliver full source to E-CASS under GPL-3 |
| Can E-CASS switch vendor later? | Yes. Any Tryton provider can take over the code and database. This is a strong argument for RFQ §6.4 (portability, no lock-in) |
| Trademark | "Tryton" is a trademark held by the Tryton Foundation. Use the name descriptively (e.g. "based on Tryton 8.0 LTS") and check the foundation's trademark policy before using logos or naming the product |
| Warranty | GPL software comes with no warranty. The **vendor** must provide warranty, SLA and liability in the contract |

## 3. "Commercially available and technically mature" (RFQ §2)

| Point | Assessment |
|---|---|
| Maturity | Tryton began in 2008 (fork of TinyERP/OpenERP 4.2); releases every 6 months; LTS 8.0 released 20 Apr 2026, maintained ≥ 5 years |
| Commercial availability | Supplied through service providers (tryton.org/service-providers lists e.g. B2CK, Datalife, Kopen Software, SISalp hosting, gcoop, m-ds, ACK, Silix, Power Solutions, Wuerfel). There is **no single vendor** offering an NGO edition |
| NGO fit | Strong accounting core, but grant/fund/budget-control functions must be built (doc 10). Competing commercial NGO products include these as standard |
| Evaluation risk | Evaluators may see "open-source + custom development" as riskier than an off-the-shelf NGO product. 72 custom-development rows must be presented honestly |

## 4. Commercial model options

| Model | Description | Pros | Cons |
|---|---|---|---|
| A. Implementation + managed hosting subscription | One-off implementation fee; annual subscription covering hosting, support, LTS updates, maintenance of `ecass_*` | Matches RFQ "subscription" wording; predictable revenue | Vendor carries hosting and SLA risk |
| B. Implementation only, E-CASS hosts | E-CASS's own cloud account; vendor support contract | E-CASS owns infrastructure | E-CASS lacks IT capacity (likely); RFQ asks for vendor cloud |
| C. Consortium with an established Tryton provider | Local company leads; experienced Tryton integrator does custom modules | Credibility, references (RFQ §10 is 10% of the score) | Margin sharing, coordination |

Recommended: **A**, ideally delivered as **C** if the bidding company has no Tryton references.

## 5. Indicative cost picture (from doc 16)

| Item | Optimistic | Realistic | Conservative |
|---|---|---|---|
| Implementation effort | 379 pd | 566 pd | 860 pd |
| Day rate (blended, assumption) | $250 | $320 | $450 |
| Implementation cost | **$94,750** | **$181,120** | **$387,000** |
| Realistic + 15% contingency | | 650.9 pd / **$208,288** | |
| Software licences | $0 | $0 | $0 |
| Recurring infrastructure / year | ≈ $2,000 – $5,200 (doc 13) | | |
| Maintenance & support / year | 48 pd × rate (≈ $15,360 at $320) | | |

Day rates are assumptions, not market quotes. Rates for teams in East Africa, Europe or South Asia differ a lot, and the totals scale directly with the rate.

Budget context (not verified): a national NGO in South Sudan may expect a total well below the realistic figure. Clarification Q-01 in doc 19 asks whether E-CASS has an indicative budget. If the budget is small, the phased approach (doc 15 §3) or reduced scope (no payroll, fewer donor templates) is the way to stay competitive without over-claiming.

## 6. TCO comparison factors (qualitative)

| Factor | Tryton-based | Typical commercial NGO SaaS |
|---|---|---|
| Licence/subscription | $0 licence; hosting + support only | Per-user or per-entity subscription each year |
| Fit for NGO requirements | Needs ≈ 287 pd of custom modules | Most features standard |
| Lock-in | Low (GPL, PostgreSQL, any provider) | Medium–high (data export terms vary) |
| Upgrade burden | Vendor maintains custom modules across LTS versions | Vendor maintains product |
| Local support | Depends on bidder | Depends on product partner network |

## 7. Feasibility conclusion

- **Legally:** feasible. GPL permits the whole commercial model. Deliver custom code under GPL-3.
- **Technically:** feasible, with significant custom development concentrated in the highest-weighted NGO areas.
- **Commercially:** feasible only if (a) the bidder is a registered company with credible Tryton/ERP references, or partners with one; (b) the price fits E-CASS's budget; and (c) the bid is explicit about what is custom and when it is delivered.
