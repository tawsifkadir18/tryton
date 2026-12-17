# 10 — Functional Gap Analysis

What standard Tryton (8.x, 55 modules activated) does **not** do against the E-CASS RFQ, how severe each gap is, and how it would be closed. Row-level detail: `09_RFQ_COMPLIANCE_MATRIX.xlsx` (filter *Class* = Custom Development / Third-Party Integration, or *Current status* = Partial / Workaround / Not implemented).

## 1. Gap overview

| Class (software rows, n = 239) | Rows | Of which mandatory |
|---|---|---|
| Compliant (standard) | 84 | 82 |
| Configurable | 74 | 73 |
| **Custom Development** | **72** | **60** |
| **Third-Party Integration** | **9** | **9** |
| Not Available | 0 | 0 |

*Not Available = 0* does not mean "everything is easy". It means every gap can technically be built on Tryton's framework. The cost and risk of that work is the real question (doc 16).

Of the 158 C/CF rows, **115 are already demonstrated and verified**. The other 43 are standard or configurable but have not been configured in the demo, or were checked by source review only.

## 2. Gaps ranked by business impact

Severity: **Critical** = mandatory "must" with an explicit control sentence in the RFQ, or a step in the live demo · **High** = mandatory functional area · **Medium** = preferred or partially available.

| # | Gap | RFQ § | Evidence | Severity | Close with | Realistic pd |
|---|---|---|---|---|---|---|
| G-01 | **No budget enforcement**: overspend is posted without a block, override or record. No commitments/encumbrances, versions, revisions or transfers | 5.4 (final sentence), 5.3 | T12: 20,000 posted vs 8,000 budget (250%) | Critical | CM-03 `ecass_budget_control` | 35 |
| G-02 | **Segregation of duties incomplete**: creator can approve own invoice; one user holding two approver groups completes both levels; reversal bypasses the 2-user rule | 5.14 (final sentences) | T14b, T14c, T04b | Critical | CM-04 `ecass_approval` | 25 |
| G-03 | **No grant/award object**: no ceilings, tranches, eligibility, grant balance, closure | 5.3, 5.6 | Demo uses analytic accounts only | Critical | CM-01 `ecass_grant` | 30 |
| G-04 | **No advance lifecycle** (request → approve → disburse → liquidate → clear; ageing; overdue alerts) | 5.11, 5.7, §12 demo step | Workaround moves ADV-001/LIQ-001 | Critical | CM-05 `ecass_advance` | 20 |
| G-05 | **No donor-specific reports**, no cash-flow statement, no statement of changes in net assets, no XLSX from financial reports | 5.1, 5.12, §12 demo step | T10 PARTIAL | Critical | CM-07 `ecass_reports` | 35 |
| G-06 | **No restricted/unrestricted fund accounting** (release from restriction, fund balances) | 5.2, 5.6, 5.15 | Dimension FND only tags lines | High | CM-02 `ecass_fund` | 18 |
| G-07 | **Audit trail is field names only**: no old/new values; attachments on posted documents can be deleted; historical FX rates can be overwritten; period reopen reason not captured | 5.14, 5.8, 5.13 | T18, T15b, T08c, T17 | High | CM-09 `ecass_audit` | 18 |
| G-08 | **No payroll** (no Tryton module exists) | 5.9 ("should") | Forum research; workaround journal PAY-2026-06 | High (preferred, but scored) | CM-06 or third-party payroll + GL import | 45 (custom) |
| G-09 | **MFA only by SMS** (`authentication_sms` needs a provider); no TOTP; no password complexity/expiry | 6.2 | Source review; T21 (length only) | High | CM-11 `ecass_security` + SMS/TOTP | 12 |
| G-10 | **Fixed asset register lacks** custodian, location, serial, transfers, verification, maintenance history, reducing balance | 5.10 | T19 | Medium-High | CM-10 `ecass_asset_ext` | 12 |
| G-11 | **Treasury**: no petty-cash imprest, inter-office transfer document, cash forecast | 5.7, 5.4 | Source review | Medium | CM-12 `ecass_treasury` | 15 |
| G-12 | **AP extensions**: WHT at payment, payment voucher print, supplier statement; duplicate check is a warning | 5.5 | T16 | Medium | CM-13 `ecass_ap_ext` | 10 |
| G-13 | **Unrealised FX revaluation** of open items and bank balances (realised FX works) | 5.8 | T07 | High | CM-07 / revaluation wizard | (in CM-07) |
| G-14 | **Dashboards** with KPIs (budget use, cash, advances, grant balances) | 5.12 | `dashboard` module only offers saved views | Medium | CM-08 `ecass_dashboard` | 12 |
| G-15 | **SSP exchange-rate feed** | 5.8 | ECB only | Medium | Manual entry, or CM-12 import | (in CM-12) |
| G-16 | **Hosting, TLS, encryption at rest, backups, DR** (not features of the application) | 6.1–6.3 | Local only | High | Infrastructure (doc 13) | 25 |

## 3. Gaps by RFQ area

### 3.1 Core accounting (5.1, 5.8) — small gaps
Standard: double-entry with balance check, periods and fiscal years, closing, reversal, trial balance, GL, balance sheet, income statement, comparatives, multi-currency with realised FX.
Missing: cash-flow statement, net assets statement, notes schedules, cash-basis view, unrealised revaluation, and approval on reversals.

### 3.2 Grants, budgets, funds (5.3, 5.4, 5.6) — **the core of the gap**
Standard Tryton thinks in *companies, accounts and analytic accounts*. E-CASS thinks in *donors, grants, budget lines, funds and commitments*. The analytic dimensions give the *coding*, but there is no grant life-cycle, no commitment accounting and no budget control. This is the area with the highest evaluation weight after core accounting (15%) and the most specific "must" sentence (§5.4).

### 3.3 Controls (5.14, 5.13) — partial
Strengths verified: posted entries immutable, period locking, group-based access, button rules (number of users, group, amount condition), login lockout, logs with user and time.
Weaknesses: SoD based on identity (creator ≠ approver) is not available; no delegation with documented authorisation; no value-level amendment history; evidence deletion not blocked.

### 3.4 Operations (5.5, 5.7, 5.10, 5.11) — mixed
AP, bank and assets are good. Advances are absent; treasury and asset register need extensions.

### 3.5 Payroll (5.9) — absent
Options (decision for E-CASS, see doc 19 Q-12):
1. **Third-party payroll** (a local payroll bureau or SaaS), with a monthly GL journal import into Tryton (CSV → move with analytic split). Lowest risk. ~8–10 pd integration.
2. **Custom payroll module** (CM-06). ~45 pd realistic, plus ongoing maintenance of South Sudan tax/NSIF rules, which must be validated by a local tax adviser.
3. **Exclude payroll** from scope (allowed because it is "should"), declared clearly.

### 3.6 Reporting (5.12) — partial
Available: TB, GL, BS, IS, aged balance, BvA (analytic budgets), depreciation table, list exports (CSV).
Missing: donor templates, grant utilisation, fund reports, cash-flow, cashbook print, reconciliation statement, dashboards, XLSX output for financial statements.

### 3.7 Security and hosting (6.x)
Covered in docs 12 and 13. The application provides RBAC, session timeout, login throttling and argon2 hashing (verified). Everything else (TLS, encryption at rest, backups, DR, monitoring) is infrastructure that the vendor must operate.

## 4. Workarounds used in the demo (not features)

| Demo item | What was actually done | Why it is not the feature |
|---|---|---|
| ADV-001 staff advance | Plain journal entry to account 1.2.3.10 | No advance document, approval, ageing or alert |
| LIQ-001 liquidation | Plain journal entry clearing 1.2.3.10 | No link to the advance, no receipts review |
| PAY-2026-06 payroll | Manual journal with analytic split | No payroll calculation, payslips or statutory deductions |
| Donor invoices for grant receipts | Customer invoices to donor parties, income tagged to `/INC` analytic nodes | No grant agreement, tranche schedule or deferral |
| Grant budget lines | Analytic accounts + analytic budget | No ceiling enforcement |
| Approval thresholds | Button rules on *Post* with amount condition | Only on posting, not on creation; no SoD by identity |

## 5. What does *not* need custom work (often assumed)

- Multiple analytic dimensions on the same transaction (6 roots shown).
- Consolidated vs segmented reporting without duplicating transactions.
- Bank statement import (OFX, MT940, CAMT.053 modules) and reconciliation rules.
- Attachments on any record, with access control inherited from the record.
- Multi-level approval by number of users, group and amount (button rules) — partially covers §5.14.
- Time-limited role assignment (`user_role`) — usable for documented delegation if combined with an approval record.
- Purchase requisition → request → PO → receipt → invoice chain.

## 6. Residual risks even after custom development

- Custom modules must be **maintained across Tryton upgrades** (one LTS migration every ~2 years, or annual series updates).
- South Sudan tax, PAYE and pension rules must be validated by a qualified local adviser. Nothing in this assessment verifies them.
- IFRS/IPSAS treatment depends on E-CASS's accounting policies and auditor. The software only supports it.
- Small ecosystem in the region: support capacity and references must be demonstrated by the bidding company.
