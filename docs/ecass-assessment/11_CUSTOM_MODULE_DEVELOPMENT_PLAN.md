# 11 — Custom Module Development Plan

This is a **design proposal**. None of these modules has been written. Per the brief, missing RFQ functionality was *not* implemented in this assessment. Effort figures come from `16_EFFORT_AND_COST_ESTIMATION.xlsx` (optimistic / realistic / conservative person-days).

## 1. Principles

| Principle | Practical rule |
|---|---|
| Never fork core | All changes are separate Tryton modules that extend models through `PoolMeta` (like Spring `@Component` overriding beans, but by class inheritance at registration time). Core and LTS upgrades stay possible |
| Target **8.0 LTS** | Production pins `trytond~=8.0`. Development happens on 8.0, not on `main` (8.3 dev) |
| One business concept per module | 13 modules (`ecass_*`) with explicit dependencies (`tryton.cfg`), each installable alone where possible |
| Accounting integrity first | Custom code never writes `account.move.line` amounts directly. It uses standard `Move`/`Line` creation and the standard `post` path, so balance checks, period checks and immutability still apply |
| Controls server-side | Every check runs in model methods/`ModelView.button` overrides and access rules, never only in the view (Sao is not trusted) |
| Configurable, not hard-coded | Thresholds, approval levels, tolerances, WHT rates, statutory rates are records in configuration models, not constants |
| Tested | Each module ships unit tests (`ModuleTestCase`) and **doctest scenarios** (`tests/scenario_*.rst`, using proteus), as the upstream modules do. CI runs them on PostgreSQL |
| Licensing | Modules extending GPL code are distributed under GPL-3.0-or-later (doc 18) |

Repository: separate git repository `ecass-tryton-modules/` with one folder per module, packaged with `hatch-tryton` (same as upstream), installable via pip from a private index or a git tag.

## 2. Module catalogue and dependencies

```mermaid
graph TD
  CM01[CM-01 ecass_grant] --> analytic_account & account_invoice & project
  CM02[CM-02 ecass_fund] --> CM01
  CM03[CM-03 ecass_budget_control] --> CM01 & analytic_budget & purchase
  CM04[CM-04 ecass_approval] --> account & account_invoice & purchase
  CM09[CM-09 ecass_audit] --> account & currency & ir
  CM05[CM-05 ecass_advance] --> CM04 & account_payment & company
  CM13[CM-13 ecass_ap_ext] --> account_invoice & account_payment
  CM12[CM-12 ecass_treasury] --> account_statement & CM04
  CM10[CM-10 ecass_asset_ext] --> account_asset & CM01
  CM06[CM-06 ecass_payroll] --> CM01 & company & account
  CM07[CM-07 ecass_reports] --> CM01 & CM02 & CM03 & CM05
  CM08[CM-08 ecass_dashboard] --> CM07 & dashboard
  CM11[CM-11 ecass_security] --> res & ir
```

| Code | Module | RFQ § | Opt. | **Real.** | Cons. | Phase |
|---|---|---|---|---|---|---|
| CM-01 | `ecass_grant` | 5.2, 5.3, 5.6 | 22 | **30** | 45 | P3 |
| CM-02 | `ecass_fund` | 5.1, 5.6, 5.15 | 12 | **18** | 28 | P3 |
| CM-03 | `ecass_budget_control` | 5.3, 5.4 | 25 | **35** | 50 | P4 |
| CM-04 | `ecass_approval` | 5.1, 5.14 | 18 | **25** | 38 | P4 |
| CM-09 | `ecass_audit` | 5.8, 5.13, 5.14 | 12 | **18** | 28 | P4 |
| CM-05 | `ecass_advance` | 5.7, 5.11 | 14 | **20** | 30 | P5 |
| CM-13 | `ecass_ap_ext` | 5.5 | 7 | **10** | 16 | P5 |
| CM-12 | `ecass_treasury` | 5.4, 5.7 | 10 | **15** | 22 | P5 |
| CM-10 | `ecass_asset_ext` | 5.10 | 8 | **12** | 18 | P5 |
| CM-06 | `ecass_payroll` (or ~15 pd integration) | 5.9 | 30 | **45** | 70 | P5 |
| CM-07 | `ecass_reports` | 5.1, 5.3, 5.12 | 25 | **35** | 55 | P6 |
| CM-08 | `ecass_dashboard` | 5.12 | 8 | **12** | 20 | P6 |
| CM-11 | `ecass_security` | 6.2 | 8 | **12** | 20 | P7 |
| | **Total custom** | | **199** | **287** | **440** | |

Effort includes design, code, unit tests and scenarios for the module itself. Cross-module testing, UAT, PM and documentation are budgeted separately (doc 16).

## 3. Module designs

Model names follow Tryton conventions (`ecass.grant`, …). "Extends" means a `PoolMeta` class on an existing model.

### CM-01 `ecass_grant` — donors and grant agreements
- **New models:** `ecass.grant` (code, donor party, award reference, currency, start/end dates, ceiling amount, indirect-cost rate, state *draft → active → closing → closed*, analytic root/account link, project link); `ecass.grant.budget_line` (line code, description, analytic account, amount, category); `ecass.grant.tranche` (expected date, amount, condition, linked receipt move line, status); `ecass.grant.eligibility_rule` (account/category/date restrictions, max per line).
- **Extends:** `analytic_account.account` (link to grant line); `account.move.line` / `account.invoice.line` — validation at posting: grant active on the posting date, line eligible, all mandatory dimensions present (turns the analytic `draft` flag into a hard rule per configuration).
- **Wizards:** *Close grant* (checklist: no draft documents, advances cleared, commitments released, unspent balance computed, final report generated, refund payable created if needed).
- **Reports:** grant balance (ceiling – received – spent – committed), received/recognised/utilised/outstanding.
- **Tests:** posting outside grant dates refused; ineligible account refused; closure blocked with open advances.

### CM-02 `ecass_fund` — restricted / unrestricted funds
- **New:** `ecass.fund` (type restricted/unrestricted/designated, net-asset accounts, linked grant), `ecass.fund.release` (period, amount, generated move).
- **Logic:** month-end wizard calculates expenditure on restricted funds and posts *release from restriction* (Dr Net assets – restricted, Cr Net assets – unrestricted) or deferred-income recognition, depending on the chosen policy (to be decided with E-CASS's auditor: IPSAS-style vs IFRS for NPOs vs donor rules).
- **Reports:** statement of changes in net assets / funds (input to CM-07).

### CM-03 `ecass_budget_control` — budget versions, commitments and enforcement
- **Extends:** `analytic_account.budget` and `account.budget` with version (original / revised / forecast), state (*draft → submitted → approved → superseded*), approval record and attachment.
- **New:** `ecass.budget.revision` / `ecass.budget.transfer` (from line → to line, amount, reason, approver; approval via CM-04); `ecass.budget.commitment` (source: purchase requisition/PO/advance, analytic line, amount in company currency, status *open → partially consumed → closed*); `ecass.budget.override` (document, line, excess amount, reason, approver, timestamp).
- **Check points:** `purchase.requisition` approve, `purchase.purchase` confirm, `account.invoice` post, `account.move` post, advance approval (CM-05). Available = approved budget – actuals – open commitments. Per budget line policy: *none / warn / block*. *Block* raises `UserError` unless a valid override exists. *Warn* raises a non-bypassable-without-reason warning stored as an override.
- **Alerts:** cron computes utilisation; notifications (module `notification_email`) at 80% / 100% (configurable).
- **Performance:** availability computed with SQL aggregates on `analytic_account_line` indexed by account and date; to be benchmarked with migration volumes.
- **Tests:** T12 must turn from GAP to PASS: 20,000 posting against 8,000 budget is refused without override; with override it posts and the override record is created.

### CM-04 `ecass_approval` — maker / checker / authoriser and SoD
- **New:** `ecass.approval.policy` (model, condition (PYSON or domain), amount bands in company currency, ordered levels with group, `distinct_from_creator`, `distinct_from_previous_levels`); `ecass.approval.request` (reference to document, level, approver, decision, comment, timestamp); `ecass.approval.delegation` (from user, to user, dates, scope, authorising document, approved by).
- **Extends:** `account.move` (states *draft → reviewed → approved → posted*; **reversal/cancel** goes through the same policy, fixing T04b); `account.invoice`, `purchase.purchase`, `account.payment`, `account.statement`, period reopen. Override of each button checks that the request chain is complete.
- **SoD rules:** creator (`create_uid`) ≠ any approver; same user cannot approve two levels even with several groups (fixes T14b/T14c); delegate acts only within an active, approved delegation, and both identities are recorded.
- **Why not only button rules:** `ir.model.button.rule` counts distinct clicks and checks groups but has no notion of creator identity or level ordering. CM-04 keeps button rules for simple cases and adds identity-based SoD.

### CM-09 `ecass_audit` — value-level history and evidence protection
- **New:** `ecass.audit.change` (model, record id, field, old value, new value, user, timestamp) filled by an `on_write`/`write` hook for a configured list of models and fields (parties' bank accounts, accounts, rates, users/groups, budget lines, approval policies). Read-only for everyone, deletion forbidden by access rule.
- **Extends:** `ir.attachment` — no deletion or replacement once the parent document is posted/approved (fixes T15b); `currency.currency.rate` — editing a rate used by posted moves is refused; changes are versioned (fixes T08c); `account.period` — reopen requires a reason and an approval (CM-04).
- **Reports:** user activity by period, changes to master data, login history (from `res.user.login.attempt` and session events).

### CM-05 `ecass_advance` — advances and liquidations
- **New:** `ecass.advance` (employee/supplier, type *staff / travel / operational / supplier*, purpose, grant/analytic coding, amount, currency, due liquidation date, state *draft → requested → approved → disbursed → partially liquidated → liquidated / refunded / written off*); `ecass.advance.liquidation` (lines with expense account, analytic coding, receipts as attachments, reviewer, approver).
- **Accounting:** disbursement → Dr Advances receivable (employee party), Cr Bank/Cash. Approved liquidation → Dr Expense (with dimensions), Cr Advances; surplus refund or shortfall payment; automatic reconciliation of the advance lines.
- **Controls:** approval through CM-04; budget commitment through CM-03; no new advance if overdue advances exist (configurable).
- **Alerts and reports:** overdue cron + email; ageing by employee/project/location/age band.

### CM-13 `ecass_ap_ext` — AP extensions
- Withholding tax at payment (WHT rate configuration per supplier type, WHT certificate report, liability account 2.5.1). South Sudan rates **to be confirmed by a tax adviser**.
- Payment voucher report (prepared / checked / approved signatures, linked invoices, analytic coding).
- Supplier statement report; hard duplicate-invoice rule (configurable block instead of warning).

### CM-12 `ecass_treasury`
- Petty-cash imprest (float, replenishment request, count sheet), inter-account and inter-office transfers with in-transit account and approval, cash position by office/currency, 13-week cash forecast (open AP/AR, commitments, tranches, payroll), optional SSP rate import (Bank of South Sudan publication, if a machine-readable source exists — unverified).

### CM-10 `ecass_asset_ext`
- Extends `account.asset`: tag number, serial, custodian (employee), location, donor/grant, condition. History models for transfers, maintenance and physical verification campaigns. Adds a **declining-balance** depreciation method by extending `depreciation_method` (currently `linear` only) and its computation.

### CM-06 `ecass_payroll` (option)
- Employees' contracts, pay components (basic, allowances, deductions), statutory rules (PAYE bands, pension/NSIF — to be validated locally), payroll run per month with approval, payslips (PDF, emailed), GL journal with analytic split by employee allocation, salary advances deduction, confidential access (payroll group, record rules).
- **Alternative (recommended):** external payroll + `ecass_payroll_import` (CSV → balanced move, dimension mapping, validation), ~15 pd.

### CM-07 `ecass_reports`
- Spreadsheet (`.fods`) templates so outputs open in Excel; XLSX conversion via LibreOffice.
- Reports: cash-flow (indirect method using account tags), statement of financial position / performance in NGO layout with fund columns, changes in net assets, BvA by period/quarter/semester, grant utilisation, donor templates (2–3 formats to be agreed), FX gain/loss incl. unrealised revaluation wizard, cashbook with running balance, bank reconciliation statement, outstanding advances.

### CM-08 `ecass_dashboard`
- Read-only KPI views (budget use %, cash by office/currency, overdue advances, grant burn rate, pending approvals) as Tryton board actions with graph views; SQL views (`ModelSQL` with `table_query`) for speed.

### CM-11 `ecass_security`
- TOTP second factor as a login method (Tryton's `authentications` setting already supports chained methods like `password+sms`; add `password+totp`), recovery codes, password complexity/expiry/history, hashing of session tokens (subject to upstream compatibility check), alerts on repeated failed logins or logins from new IPs.

## 4. Engineering workflow

| Step | Practice |
|---|---|
| Repo layout | `ecass-tryton-modules/<module>/{__init__.py, tryton.cfg, *.py, *.xml, view/, tests/, locale/}` |
| Environments | dev (local), CI (ephemeral PostgreSQL), staging (copy of production config, anonymised data), production |
| CI | `python -m unittest` per module + flake8/isort; scenario tests on PostgreSQL; build wheels; `pip-audit` |
| Reviews | Every change reviewed by a second developer; financial logic also reviewed by a qualified accountant |
| Upgrades | Track 8.0 LTS bug-fix releases monthly; plan migration to the next LTS (9.0, which by the 6-monthly cadence would follow 8.8, i.e. around 2029 — not yet announced) with a module port |
| Data migrations | Each schema change ships a `__register__` migration, as upstream does |
| Upstreaming | Generic improvements (declining balance, audit of values, TOTP) proposed upstream to reduce long-term maintenance |

## 5. Risks

| Risk | Mitigation |
|---|---|
| Budget-control checks slow down posting | SQL aggregates + indexes, benchmark at 2× expected volume |
| Approval engine conflicts with standard button rules | Clear policy: CM-04 owns the documents it covers; button rules only for others |
| Payroll statutory rules wrong | External payroll recommended; otherwise local adviser sign-off and test cases per rule |
| Upstream API changes between series | Stay on LTS; contract-test extension points |
| Key-person dependency on Tryton skills | At least two developers trained; documentation in repo |
