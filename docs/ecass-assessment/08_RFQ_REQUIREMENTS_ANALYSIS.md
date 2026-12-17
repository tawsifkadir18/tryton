# 08 — RFQ Requirements Analysis

**RFQ:** E-CASS/RFQ/FIN-SYS/2026/001 — *Supply, configuration, implementation and support of an advanced online cloud-based Finance and Accounting Management System*.
**Buyer:** Environmental and Climate Action South Sudan (E-CASS), a national NGO in Juba (environment, climate resilience, livelihoods).
**Source:** the RFQ document supplied by the user, converted to text and PDF (19 pages) with LibreOffice. Page references in the matrix use that rendering, so Word pagination may differ by ±1.

The full requirement-by-requirement assessment is in **`09_RFQ_COMPLIANCE_MATRIX.xlsx`** (339 rows). This document explains how the RFQ was decomposed, what each section really demands, and where the risks are.

## 1. Key facts and deadlines

| Item | Value | Implication |
|---|---|---|
| Issue date | 9 Dec 2026 | — |
| Clarification deadline | **20 Dec 2026**, in writing to tenders@e-cass.org, subject "Clarification – E-CASS/RFQ/FIN-SYS/2026/001" | 5 days from today. Questions in doc 19 should go out first |
| Submission deadline | **31 Dec 2026** (South Sudan local time), on company letterhead, signed, with validity period | 16 days from today |
| Eligible bidders | Registered companies / software providers. "**Individual consultants are not the intended bidders.**" | A bid must come from a legal entity with implementation capacity |
| Ownership | "Ownership of, or authorized commercial rights to supply, the proposed software"; a non-owner must show reseller/implementation rights | Tryton is GPL-3 free software: anyone may supply it, but this must be explained clearly (doc 18) |
| Required format | Compliance matrix with **Compliant / Configurable / Custom Development / Third-Party Integration / Not Available** | Used verbatim in doc 09 |
| Technical threshold | E-CASS **may** apply 70% minimum technical score | Honest classification is required; overstating would fail at demo |
| Demonstration | Live, "functioning version of the proposed product", realistic NGO scenario, 14 steps (§12) | The local demo covers 11 of 14 fully or partly (see §5) |
| Contract | ≥ 12 months implementation + subscription, renewable | Recurring costs must be separated from one-off |
| Payment | Indicative 20 / 30 / 30 / 20 tied to acceptance | Cash-flow risk for the vendor; custom work front-loaded |
| Currency | All prices in USD, taxes stated | — |

## 2. Evaluation weights

| Area | Weight | Where Tryton stands (summary) |
|---|---|---|
| Core accounting and financial management | 25% | **Strong** — double-entry, periods, reconciliation, FX, AP/AR are standard |
| Project, donor, budget and grant management | 15% | **Weak without custom work** — dimensions exist; grants, fund accounting and budget enforcement do not |
| Internal controls, audit trail, compliance | 10% | **Partial** — button rules give multi-user posting and limits; no creator≠approver SoD, no value-level history |
| Cloud security, data protection, DR | 10% | Depends on the hosting design (doc 13); MFA needs a custom/third-party solution |
| Implementation, migration, training | 10% | Vendor capability |
| Vendor experience, references | 10% | Vendor capability. **Critical for a new bidder** |
| Support and SLA | 5% | Vendor capability |
| Commercial / TCO | 15% | Advantage: no licence fees |

## 3. How requirements were extracted

1. Every bullet and every "must / shall / should" sentence in §§4–20 became one row (339 rows).
2. "Must" → **Mandatory**; "should" / "where applicable" / "where available" → **Preferred** (17 rows, e.g. most of §5.9 payroll and §5.5's procurement link).
3. §§5–6 software requirements (239 rows) were classified by capability. §§4, 7–20 (100 rows) are **service or commercial obligations** (code `SV`) and are excluded from software percentages, because no source code can prove them.
4. Each software row has two independent status columns: **current local status** (Demonstrated / Workaround / Partial / Not implemented) and **verification** (Runtime test / Source review / Unverified). See doc 09 *Legend & method*.

## 4. Section-by-section analysis

Counts are rows in the matrix. *Met now* = classified Compliant or Configurable, **demonstrated** in `ecass_demo`, and verified by a runtime test or source review.

| § | Title | Rows | Mand. | C | CF | CD | TP | SV | Met now |
|---|---|---|---|---|---|---|---|---|---|
| 5.1 | Core accounting & GL | 20 | 20 | 10 | 5 | 5 | 0 | 0 | 14 |
| 5.2 | CoA & dimensions | 13 | 13 | 2 | 11 | 0 | 0 | 0 | 13 |
| 5.3 | Project, grant & donor | 14 | 14 | 1 | 6 | 7 | 0 | 0 | 5 |
| 5.4 | Budgeting & budgetary control | 14 | 14 | 3 | 4 | 7 | 0 | 0 | 5 |
| 5.5 | Accounts payable | 14 | 13 | 9 | 3 | 2 | 0 | 0 | 9 |
| 5.6 | AR, income & grant receipts | 9 | 9 | 2 | 3 | 4 | 0 | 0 | 4 |
| 5.7 | Cash, bank, treasury | 14 | 13 | 4 | 8 | 2 | 0 | 0 | 3 |
| 5.8 | Multi-currency & FX | 11 | 11 | 7 | 2 | 2 | 0 | 0 | 7 |
| 5.9 | Payroll | 12 | 1 | 0 | 0 | 11 | 0 | 1 | 0 |
| 5.10 | Fixed assets | 16 | 16 | 7 | 4 | 5 | 0 | 0 | 7 |
| 5.11 | Advances & liquidations | 11 | 11 | 1 | 1 | 9 | 0 | 0 | 1 |
| 5.12 | Reports & dashboards | 21 | 20 | 6 | 8 | 7 | 0 | 0 | 9 |
| 5.13 | Documents & evidence | 14 | 13 | 13 | 1 | 0 | 0 | 0 | 14 |
| 5.14 | Internal controls & SoD | 17 | 17 | 5 | 10 | 2 | 0 | 0 | 8 |
| 5.15 | Accounting standards | 9 | 9 | 1 | 0 | 7 | 0 | 1 | 1 |
| 5.16 | Multi-user & organisation | 12 | 12 | 6 | 4 | 1 | 0 | 1 | 8 |
| 6.1–6.4 | Cloud, security, DR, data | 36 | 36 | 7 | 4 | 1 | 9 | 15 | 7 |
| 4, 7–20 | Services & commercial | 82 | 80 | — | — | — | — | 82 | — |
| **Total** | | **339** | **322** | **84** | **74** | **72** | **9** | **100** | **115** |

(In 5.9, 5.15 and 5.16 one row each is a vendor statement, such as "state whether payroll is included" or "state the number of users", so it is SV.)

### 4.1 Commentary on the critical "must" sentences

These closing sentences of each section are the real pass/fail tests:

| § | RFQ sentence (abridged) | Tryton today | Class |
|---|---|---|---|
| 5.1 | "Enforce double-entry integrity and prevent unauthorized or unbalanced journal postings" | Unbalanced posting refused (T02); posting restricted by group + button rule (T01, T13) | C / CF |
| 5.1 | Cash Flow Statement; changes in net assets; notes | No cash-flow statement or net-assets report in standard Tryton | CD (CM-07, CM-02) |
| 5.2 | "Each transaction assigned to the relevant dimensions … consolidated and segmented reports without duplicating the transaction" | Multiple analytic roots on one line (6 roots demonstrated). One analytic line per root, so no duplication of the move | CF |
| 5.3 | "Separate project financial records while producing consolidated accounts" | Analytic per grant + one company ledger; no grant object (ceiling, tranches, eligibility, closure) | CF + CD (CM-01) |
| 5.4 | "**Prevent** commitments or transactions from exceeding approved budget limits unless an authorized override is granted and recorded" | **Not met.** Budgets are reports only; 250% overspend posted (T12). No commitments | **CD (CM-03)** — the single most important gap |
| 5.5 | Withholding tax; payment vouchers; duplicate detection | Taxes exist on invoices but WHT at payment time needs work; duplicate check is a bypassable warning (T16) | C / CD (CM-13) |
| 5.7 | Petty cash, inter-office transfers, cash forecast | Cash journals + statements exist; no imprest or transfer workflow; no forecast | CF / CD (CM-12) |
| 5.8 | "Must not overwrite historical exchange rates when new rates are entered" | New dated rates don't change posted moves (T08 PASS). **But** an admin can edit an old rate and no old value is kept (T08c GAP) | C + CD (CM-09) |
| 5.9 | Payroll "should" be included or integrated | No Tryton payroll module exists. Workaround journal only | CD (CM-06) or TP |
| 5.10 | Reducing balance; custodian/location/serial; audit trail of transfers | Linear only; no custodian/location/serial fields (T19) | C + CD (CM-10) |
| 5.11 | Full advance lifecycle with alerts | Nothing native; workaround moves only | **CD (CM-05)** |
| 5.12 | "Exportable to Excel, PDF" | PDF yes (via LibreOffice); list views export to CSV; the text-based financial reports cannot be produced as XLSX (T10 PARTIAL) | CF + CD (CM-07) |
| 5.13 | Documents linked and retrievable | Attachments on any record (T15). Deletion after posting not prevented (T15b) | C + CD (CM-09) |
| 5.14 | "No user should be able to initiate, approve and finally authorize the same transaction" | Multi-user approval works only when distinct users click; a user holding both groups can do both levels (T14c); creator can approve own invoice (T14b) | **CD (CM-04)** |
| 5.14 | "Retain the original record and history of amendments" | Posted moves immutable (T03); purchase amendments versioned (`purchase_amendment`/`purchase_history`); `ir.model.log` keeps **field names only**, no old/new values | C + CD (CM-09) |
| 5.15 | Vendor must not claim automatic IFRS compliance | Respected throughout: Tryton is a tool; compliance depends on configuration, policies and people | SV |
| 6.2 | MFA | Only SMS one-time code (`authentication_sms`) needs an SMS provider; no TOTP/WebAuthn | TP / CD (CM-11) |
| 6.3 | RPO/RTO, restore tested | `pg_dump`/restore verified locally (T23); production DR depends on hosting | SV / TP |

## 5. Demonstration scenario (§12) readiness

| Step required by E-CASS | Local status | Evidence |
|---|---|---|
| Create project and donor budget | Demonstrated | T11, doc 06 §4.6 |
| Record a financial transaction | Demonstrated | T05 |
| Apply accounting codes and dimensions | Demonstrated | T11 |
| Review and approval | **Partial** (multi-user posting works; SoD gaps) | T01, T14, T14b/c |
| Post to GL | Demonstrated | T01 |
| Budget utilisation and variance | Demonstrated (report only, no blocking) | T11, T12 |
| Bank reconciliation | Demonstrated | T06 |
| Multi-currency transaction | Demonstrated | T07 |
| Staff advance and liquidation | **Workaround only** (plain journal entries) | ADV-001 / LIQ-001 |
| Fixed asset and depreciation | Demonstrated | T19 |
| Trial balance and financial statements | Demonstrated (ODT/PDF) | T09, T10 |
| Donor-specific financial report | **Not available** (needs CM-07) | — |
| Documents and audit history | Demonstrated | T15, T18 |
| Permissions and SoD | **Partial** | T13, T14 |

The RFQ says "static screenshots or slides alone will not constitute proof". A demo built on workarounds would need to be labelled as such, and a donor report would have to be developed before the demonstration date.

## 6. Ambiguities and assumptions

| Topic | Ambiguity | Assumption used | Clarify? (doc 19) |
|---|---|---|---|
| Users | Number of users not stated | 10–25 named users, ≤ 3 field offices | Yes |
| Volumes | Transactions/year, documents, grants not stated | ≤ 20,000 move lines/year, ≤ 15 active grants | Yes |
| Reporting framework | "IFRS where applicable" — NGOs often use IPSAS or national GAAP, or donor rules | Accrual basis; framework confirmed with auditor | Yes |
| Payroll | "Should" — is a third-party payroll acceptable? Headcount? South Sudan PIT bands and NSIF rates? | Separate option, priced separately | Yes |
| Donor formats | Which donors and templates (USAID-type SF-425, EU, UN) | 2–3 templates in scope | Yes |
| Migration | Source system and years of history | Opening balances + current-year GL from Excel | Yes |
| Hosting location | Data residency or donor restrictions | EU or Africa region of a major cloud | Yes |
| MFA | Which factors are acceptable (SMS reliability in South Sudan) | TOTP authenticator app | Yes |
| Approval matrix | Thresholds and number of levels | 3 levels (maker / checker / authoriser), USD limits | Yes |
| Bank formats | Which banks; do they export MT940/CAMT/OFX/CSV? | CSV import with mapping as fallback | Yes |
| "Cash-basis reporting where required" | Separate cash-basis books or a report? | Report derived from bank/cash lines | Yes |

## 7. Requirements that cannot be satisfied by software alone

- Vendor eligibility, references, registration (§10–11) — depend on who bids.
- Training, manuals, attendance records (§8).
- SLA response times and 24/7 emergency cover (§9) — need staffing in an acceptable time zone (Juba is UTC+2).
- Accounting standards compliance (§5.15) — the organisation, its policies and its auditor decide this. The system can only *support* it.
- Data ownership, deletion and cross-border disclosure (§6.4, §16) — contractual.

## 8. Conclusion of the analysis

- The RFQ is written for a **mature, commercial, NGO-oriented** product with grant management, fund accounting, budget enforcement and advances as standard.
- Standard Tryton covers the **core accounting backbone well**: 66.1% of software requirements are Compliant or Configurable and 48.1% are already demonstrated and verified.
- It is **weak exactly where E-CASS is most specific**: grants, budget control, advances, SoD and donor reporting. These map to 13 custom modules (doc 11).
- Every figure above is traceable to rows in doc 09. They are not weighted by the evaluation scores, which are the buyer's judgement.
