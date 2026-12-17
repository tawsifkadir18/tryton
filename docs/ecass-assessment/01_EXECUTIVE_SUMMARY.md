# 01 — Executive Summary

**Subject:** Tryton ERP as the basis for a bid to RFQ E-CASS/RFQ/FIN-SYS/2026/001 (cloud finance and accounting system for a South Sudan NGO).
**Date:** 15 December 2026. Clarification deadline **20 Dec 2026**; submission **31 Dec 2026**.
**Verdict:** **Proceed with conditions** (doc 20).

## At a glance

| Measure | Value | Source |
|---|---|---|
| Local system | Running at http://127.0.0.1:8000/ (Tryton 8.3 dev, 55 modules, PostgreSQL 16) with a fictional NGO demo company | doc 05 |
| RFQ rows analysed | 339 (239 software, 100 service/commercial) | doc 09 |
| Software requirements met **now and verified** | **115 / 239 = 48.1%** (mandatory: 113 / 224 = 50.4%) | doc 09 Summary |
| Compliant or Configurable with standard Tryton | **158 / 239 = 66.1%** (mandatory: 69.2%) | doc 09 |
| Custom Development / Third-Party / Not Available | 72 / 9 / 0 rows | doc 09 |
| Scenario tests | 22 PASS · 1 PARTIAL · 6 GAP-CONFIRMED · 0 FAIL | doc 17 |
| Effort (opt. / **real.** / cons.) | 379 / **566** / 860 person-days | doc 16 |
| Cost at assumed blended rates | $94,750 / **$181,120** / $387,000 (+15% contingency on realistic: $208,288) | doc 16 |
| Duration with 4.5 FTE | 4.7 / **≈ 7** / 10.6 months | docs 15, 16 |
| Licence fees | $0 (GPL-3) | doc 18 |

Percentages are counts of RFQ rows; they are not weighted by E-CASS's evaluation scores. "Met now" requires the feature to be standard or configurable, set up in the demo, and verified by a test or source review.

## Answers to the 20 executive questions

**1. What is Tryton and how does it work?**
A free, GPL-3 business application platform written in Python, with PostgreSQL. Its three tiers:
- `trytond` server: a JSON-RPC over HTTP API, an ORM with models extended by modules, workflows and access control.
- Clients: the Sao web client (JavaScript) or a desktop client.
- 221 optional modules, from accounting to purchasing.

For a Spring Boot / Angular engineer: `trytond` ≈ a Spring Boot app whose entities, services and REST endpoints are generated from model classes; modules ≈ Spring auto-configuration jars that extend each other's entities; Sao ≈ a generic Angular admin client driven by server-sent view definitions. (doc 02)

**2. What does the cloned project contain?**
The full Tryton monorepo on `main` (series 8.3, development, unreleased): server, Sao, proteus, the desktop client and 221 modules. The repo was clean at HEAD `26d568df5d`, recorded before any change. (docs 03, 04, `evidence/module_inventory.md`)

**3. Is the entire system running on the Mac?**
Yes. `trytond` (web + RPC) and `trytond-cron` run, bound to 127.0.0.1:8000, with PostgreSQL 16 and LibreOffice for PDF output. Databases: `ecass_demo` (demo), `ecass_dev` (empty) and `ecass_test` (test copy). It is verified by login, RPC calls and 29 scenario checks. The desktop GTK client was not installed; the web client is used. (doc 05)

**4. How can I access and explore it?**
Open http://127.0.0.1:8000/ and choose database `ecass_demo`. Log in as `admin` (password in `~/tryton-dev/etc/admin.pass`) or as demo users such as `fin.officer`, `fin.manager` or `exec.director` (passwords in `~/tryton-dev/etc/demo_users.txt`). Walk-throughs: doc 06. Start/stop: `~/tryton-dev/bin/start.sh` / `stop.sh`.

**5. Which features are available out of the box?** (84 Compliant rows)
- Double-entry GL with balance enforcement, immutable posted entries, fiscal years and periods with close/lock, reversal.
- Trial balance, GL, balance sheet, income statement, comparatives.
- AP/AR with ageing, payments, bank statements (OFX/MT940/CAMT import) and reconciliation.
- Multi-currency with dated rates and realised FX.
- Fixed assets with linear depreciation; attachments on any record.
- Audit log with user and timestamp; RBAC; login throttling; argon2 hashing.

**6. Which features need only configuration?** (74 Configurable rows)
- NGO chart of accounts; six analytic dimensions (project/grant, donor, location, department, activity, fund).
- Budgets and BvA by grant line; journals, banks and cash boxes.
- Approval rules on buttons: number of users, group, amount thresholds.
- Time-limited roles for delegation; password length and session timeouts; SMS-based MFA (with a provider).
- Report output to PDF; requisition → PO → receipt → invoice.

**7. Which additional modules can be reused?**
- Already activated: `analytic_budget`, `account_budget`, `purchase_requisition`, `purchase_request_quotation`, `purchase_amendment`, `account_statement_rule`, `account_payment_clearing`, `account_deposit` (deposits/prepayments applied to later invoices; code handles supplier invoices too, though its doc only describes customers), `account_consolidation`, `document_incoming_invoice`, `user_role`, `notification_email`, `project_disbursement`.
- Available, not yet activated: `authentication_saml` (SSO with an MFA-capable IdP), `ldap_authentication`, `account_invoice_defer`.
- No usable external Tryton modules were found for payroll, grants or budget enforcement. (docs 04, 18)

**8. Which features need custom development?** (72 rows, 13 proposed modules)
Grant agreements, fund accounting, budget enforcement and commitments, identity-based segregation of duties, value-level audit history, advances and liquidations, cash-flow and net-assets statements, donor reports and XLSX output, dashboards, asset register extensions with reducing balance, WHT and payment vouchers, petty-cash imprest, TOTP MFA, and (optionally) payroll. (doc 11)

**9. Which features need third-party integration?** (9 rows, plus options)
Cloud hosting, TLS proxy, encryption at rest, backup storage and DR (doc 13). Optional: SMS gateway or SAML identity provider for MFA, external payroll, SMTP relay, bank statement files from E-CASS's banks.

**10. What percentage of RFQ requirements is satisfied and verified?**
**48.1%** of software requirements (115 of 239), of which 99 were proven by runtime tests. For mandatory software requirements it is 50.4% (113 of 224). Standard capability after full configuration would be 66.1%. All 100 service/commercial rows depend on the bidder and are excluded. (doc 09)

**11. What are the most significant functional gaps?**
1. No budget enforcement or commitments (T12: 250% overspend posted).
2. Incomplete segregation of duties: creator can approve; one user can hold two approval levels; reversal skips approval (T14b, T14c, T04b).
3. No grant or fund accounting objects.
4. No advance/liquidation process.
5. No donor reports, cash-flow statement or XLSX statements.
6. No payroll. (doc 10)

**12. What are the most significant security risks?**
- MFA only via SMS or an external IdP (no TOTP).
- SoD gaps.
- Plaintext session tokens in the database.
- No security headers or TLS in the application itself (must be added by a proxy).
- Default-allow access for models without rules.
- Field names only in the audit log.
- Deletable evidence on posted documents.
- Overwritable historical FX rates.
- An outdated Bootstrap 3 in the web client.

None is critical for a well-hosted deployment, but several are RFQ "musts". No pen-test was done. (doc 12)

**13. Is Tryton a suitable foundation for NGO financial management?**
As a **foundation**, yes: the accounting core, multi-dimensional analytics, multi-currency, controls framework and extensibility are sound and verified. As a **finished NGO product**, no: NGO-specific concepts (grants, funds, budget control, advances, donor reporting) must be built.

**14. Can Tryton realistically fulfil the complete RFQ?**
Technically yes, with ≈ 287 person-days of custom modules plus configuration, hosting, migration and training. It cannot be fulfilled **out of the box**, and it should not be presented that way. Payroll is best fulfilled through integration. Vendor qualifications (§10) and SLA depend on the bidding company, not the software.

**15. How much development effort is required?**
566 person-days realistic in total: 287 for custom modules, 279 for configuration, integration, testing, infrastructure, migration, documentation/training and project management. The range is 379–860. (doc 16)

**16. What team composition is required?**
About 4.5 FTE:
- PM/BA (0.75)
- Finance functional consultant, ACCA/CPA with NGO experience (1.0)
- Two Tryton/Python developers (2.0)
- DevOps/security (0.25)
- QA/trainer (0.5)

(doc 15 §5)

**17. What is the estimated duration?**
About 7 months realistic (8 with contingency) from contract signature to operational acceptance. A phased option puts core accounting with controls live at about month 4. (doc 15)

**18. What are the estimated implementation and operating costs?**
Implementation: $94,750 / **$181,120** / $387,000 at assumed day rates of $250 / $320 / $450. Operating per year:
- Infrastructure: ≈ $2,000–5,200.
- Support and maintenance: ≈ 48 person-days (≈ $15,360 at $320/day).
- Licences: $0.

All rates are assumptions, not quotes. (docs 16, 13)

**19. Is extending Tryton more practical than building a new ERP?**
Yes, by a wide margin. Tryton provides a proven double-entry engine, ORM, security, workflow, UI and reporting, and 158 of 239 software requirements are covered by standard or configurable features. A new ERP would need to re-create all of that, plus audit and accounting integrity, before addressing the same 72 NGO-specific rows.

**20. Should we proceed with Tryton for this opportunity?**
**Proceed with conditions:**
1. Bid as a registered company with references, or in a consortium with an established Tryton provider.
2. The price fits E-CASS's budget (ask in clarification Q-01).
3. Submit an honest compliance matrix.
4. Build minimal versions of budget control, SoD, advances and a donor report on 8.0 LTS before the demo.
5. Offer payroll via integration.

If conditions 1 or 2 fail, recommend an alternative (a commercial NGO-oriented system). (doc 20)

## Limitations of this assessment

- Most tests ran on the **8.3 development branch**. The demo was later rebuilt on **8.0 LTS (8.0.17)** at http://127.0.0.1:8001/ and the 29 scenario checks gave the same result there (22/1/6/0). That needed one data-level fix for an 8.0 wizard-access regression (ISS-20); the upstream unit-test suites were not re-run on 8.0.
- Demo **workarounds** (advances, liquidation, payroll, grant receipts) are plain journal entries and are labelled as such.
- Accounting standards (IFRS/IPSAS) and South Sudan tax rules were **not** validated. That needs a qualified accountant and a local tax adviser.
- Production hosting, MFA, email, load and penetration testing were **not** performed.
- Upstream tests:
  - 1 core failure (macOS-specific);
  - 1 `account_invoice` scenario failure that depends on the external EU VIES service;
  - 10 of the 11 finance module suites passed fully (442 tests run, 1 failure — the VIES one above).
- Costs use assumed day rates and indicative cloud prices, not quotations.
