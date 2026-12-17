# 04 — Module Analysis

The full 221-module inventory (area, activation status, dependencies, purpose from each README) is in [`evidence/module_inventory.md`](evidence/module_inventory.md). This document covers the modules that matter for an NGO finance system, and what each one *really* does according to its source code.

## 1. Status categories

| Category | Count | Meaning |
|---|---|---|
| **Activated** in `ecass_demo` / `ecass_dev` | 55 | 48 selected + 6 auto-resolved dependencies (`account_invoice_stock`, `account_product`, `company`, `project_revenue`, `ir`, `res`) + base |
| Present, not activated | 166 | Available in `modules/`, activation is one command. Mostly sales, e-commerce, manufacturing, carriers, EU/Belgian/French localisations |
| Available separately (community / commercial) | — | Not in this repo; see doc 10 §5. **No published Tryton payroll, grant-management, fund-accounting or budget-enforcement module was found.** |
| Does not exist anywhere in Tryton | — | Cash-flow statement, unrealised FX revaluation, reducing-balance depreciation, payroll engine, advances/liquidations, budget enforcement, commitment accounting, donor reporting |

Activation command used (repeatable):

```bash
source ~/tryton-dev/venv/bin/activate
trytond-admin -c ~/tryton-dev/etc/trytond.conf -d ecass_demo -u $(cat ~/tryton-dev/etc/activated_modules.txt) --activate-dependencies
```

## 2. Business-area coverage (based on source code, not module names)

| Business area | Modules (activated) | What really exists | What does not |
|---|---|---|---|
| Financial accounting / GL | `account` | Double-entry moves (draft→posted), journals, periods/fiscal years (open→closed→locked), reconciliation, move templates, year-end balance carry-forward, posted moves immutable | Approval states on moves; a reversal that requires a 2nd user |
| Chart of Accounts | `account` (+ templates) | Universal / DE / ES / FR / BE / SYSCOHADA templates, free custom accounts and account types driving BS/IS | NGO chart template. **Universal chart has type defects** (ISS-03) |
| Invoicing / AP / AR | `account_invoice`, `account_invoice_history`, `account_invoice_correction`, `account_invoice_watermark`, `document_incoming_invoice` | Customer/supplier invoices (draft→validated→posted→paid), payment terms, duplicate-reference warning, history of party/address/payment-term data used by invoices, incoming-document capture | Withholding tax at payment, payment voucher print |
| Banking & payments | `bank`, `account_payment`, `account_payment_clearing`, `account_statement` (+ `_ofx`, `_mt940`, `_sepa` (CAMT.053), `_rule`) | Bank accounts, payment groups with **approval group**, clearing accounts, statement import & rule-based auto-matching | Local South Sudan bank formats (unknown, CSV mapping likely) |
| Budget | `account_budget`, `analytic_budget` | Budgets per fiscal year/period on GL accounts, or per date range on one analytic root; actual & % | **No enforcement, no alerts, no commitments, no versions/revisions** (verified, T12) |
| Analytic / cost centres | `analytic_account`, `analytic_invoice`, `analytic_purchase` | Multiple independent roots (dimensions), hierarchical accounts, distribution ratios, analytic rules, invoice/PO/asset propagation, "analytic lines to complete" | Mandatory enforcement at posting (only flagged), dimensions on balance-sheet lines, cross-dimension validation |
| Projects | `project`, `project_invoice`, `project_revenue`, `project_disbursement`, `project_plan`(not activated), `timesheet`, `timesheet_cost` | Work/task tree with dates, effort, timesheet costing, disbursement re-invoicing | Grant agreements, ceilings, donor reporting (project = service-delivery oriented, not grant accounting) |
| Procurement | `purchase`, `purchase_request`, `purchase_requisition`, `purchase_request_quotation`, `purchase_amendment`, `purchase_history` | Requisition (approval group) → request → RFQ quotations → PO → receipt → invoice on fulfilment; amendments with history | Budget check at PO, three-way price tolerance |
| Inventory | `stock` (+ dependency `account_invoice_stock`) | Warehouses, receipts (GRN), moves | Not needed beyond receipts for an NGO |
| Fixed assets | `account_asset` | Asset register from supplier invoice line, **linear** depreciation monthly/yearly, revisions (value update), close/dispose, depreciation table; analytic dimensions inherited | Reducing balance, custodian, location, serial, transfers, maintenance, physical verification |
| Multi-currency | `currency`, `account` | ISO currencies (import script), dated rates, ECB cron, second-currency on lines, realised FX on reconciliation | SSP rate feed, unrealised revaluation, rate history |
| HR / payroll | `company` (employees), `attendance`, `company_work_time`, `timesheet` | Employee records, attendance, timesheets | **Payroll does not exist** in Tryton (verified: no module; forum proposals only) |
| Consolidation | `account_consolidation` | Multi-company consolidated BS/IS | — |
| Reporting | `account`, `account_budget`, `analytic_budget`, `account_asset` | Trial balance, GL, aged balance, BS/IS (+ comparison), general journal, depreciation table, budget views; ODT→PDF | Cash flow, net-asset changes, donor formats, XLSX from financial templates |
| Documents | `ir.attachment` (core), `document_incoming` | Attach any file to any record; incoming document inbox | Document types/metadata, lock after posting |
| Users & roles | `res`, `user_role` | Groups, time-bounded roles, record/field rules | — |
| Approvals | core `ir.model.button.rule`, `purchase_requisition`, `account_payment` | N-user / group / PYSON-condition rules on any button | Creator ≠ approver, delegation records, reasons |
| Audit trail | core `ir.model.log`, `_history` tables on parties/addresses/payment terms/purchases | User, timestamp, event, field names | Old/new values for most models |
| Security | `authentication_sms` (activated, not configured), core rate limiting | SMS second factor, login throttling | TOTP MFA, password complexity/expiry |
| Notifications | `notification_email` | E-mail on triggers | Budget/advance alerts (no source events) |
| Dashboard | `dashboard` | User-assembled board of actions | Pre-built finance KPIs |

## 3. Detailed analysis of key modules

### 3.1 `account` — General ledger
- **Purpose:** double-entry core.
- **Models:** `account.account` (MPTT tree, type, reconcile, party_required, second_currency), `account.account.type` (statement = balance/income/off-balance; drives BS/IS), `account.journal`, `account.fiscalyear`, `account.period`, `account.move`, `account.move.line`, `account.move.reconciliation`, `account.tax*`, `account.move.template`.
- **Workflows:** move `draft→posted` (no un-post); period/fiscal year `open→closed→locked` (close/reopen limited to *Accounting Administration*; lock irreversible).
- **Validation (source `modules/account/move.py`):** posting is refused for empty or unbalanced moves (SQL `SUM(debit-credit)` per move, rounded to currency); posted moves cannot be modified or deleted (`check_modification`); dates must lie in an open period of the move's fiscal year.
- **Reports:** trial balance, general ledger, aged balance, account-type statement (BS/IS, with comparison context), general journal.
- **Menus:** Financial › Entries / Processing / Reporting / Configuration.
- **Limitations:** no approval state; reversal wizard posts directly; Universal chart type defects (ISS-03); no cash-flow statement.

### 3.2 `account_invoice`
- Supplier/customer invoices, payment terms, taxes, `pay` wizard with write-off and partial payments, credit notes. States: `draft→validated→posted→paid` (+ cancelled). `_check_similar` warns on same party + reference ±60 days (dismissible). Invoices generate moves and reconcile with payments.

### 3.3 `analytic_account` (+ `analytic_invoice`, `analytic_purchase`)
- Dimensions are **roots**. Each root is an independent axis. Accounts can be `view`, `normal` or `distribution` (ratio split, e.g. 60/40 staff cost).
- Analytic lines reference the GL move line, so segmented reporting **does not duplicate** the transaction.
- `analytic_state` on move lines: `valid` only if every root is fully distributed; otherwise `draft` and listed under *Analytic Lines to Complete*. Posting is **not blocked**.
- Only income-statement lines are required to carry analytics (`must_have_analytic`), so balance-sheet items (cash, advances, receivables, fund balances) carry no dimensions.

### 3.4 `account_budget` / `analytic_budget`
- `account.budget`: per fiscal year, lines per account (or account type), split into periods; *Update Lines*, *Copy* with factor.
- `analytic_account.budget`: per analytic root and date range, lines per analytic account; actual amount and percentage.
- **Verified by test T12:** posting a USD 20,000 invoice against an 8,000 budget line succeeded with no warning (250% utilisation). The only validation is that period ratios ≤ 100%.

### 3.5 `account_asset`
- Asset created from a supplier invoice line of a depreciable product. Fields include value, residual value, start/end, frequency. Lines are computed with *Create Lines*, *Run*, and the *Create Assets Moves* wizard or cron. *Update Asset* records revisions. *Close* disposes.
- `depreciation_method` selection contains only `linear`.
- Requires the depreciation account's type to be flagged `fixed_asset`. With the Universal chart that is impossible until it is re-typed (ISS-03).

### 3.6 `account_statement` (+ formats, rules)
- Statement journals per bank account and currency; validation by balance, amount or number of lines; lines matched to invoices/parties; *Post* creates moves and reconciliations. Import formats: OFX, MT940, CAMT.053 (SEPA), CODA, AEB43, CSV. `account_statement_rule` auto-matches lines by regex rules.

### 3.7 `account_payment`
- Payments (`draft→submitted→approved→processing→succeeded/failed`). The *Approve* button is restricted to group *Payment Approval*. Overpayment raises a warning. Clearing accounts via `account_payment_clearing`.

### 3.8 `purchase_requisition` / `purchase_request` / `purchase`
- Requisition (employee, lines, warehouse) `draft→waiting→approved/rejected→processing→done`. The approve button is restricted to group *Purchase Requisition Approval*, and `approved_by` is recorded. Approved lines become purchase requests, then a PO (wizard). PO `draft→quotation→confirmed→processing→done`. Invoice method manual / on order / **on fulfilment** (invoice only for received quantities). Demonstrated end-to-end (demo phase 2).

### 3.9 `user_role`
- Roles bundle groups and are assigned to users with optional **from/to datetimes**. A cron job synchronises groups. This is the standard building block for time-bounded **delegation**, but no reason or authoriser is recorded.

### 3.10 `authentication_sms`
- Adds the `sms` authentication method: `[session] authentications = password+sms`. It needs an SMS sending function configured. Activated but **not configured** locally (no gateway).

### 3.11 `account_deposit`
- Deposit accounts (`type.deposit`) for **customer/supplier advances**, applied to later invoices. Covers "supplier advances" but **not staff advances** (no liquidation, no expense-claim document).

### 3.12 `account_consolidation`
- Consolidated BS/IS across several companies. Relevant if field offices were set up as separate companies (not recommended; see doc 11).

### 3.13 `project` family
- Project/task tree (`project.work`) with dates, efforts, timesheets, costing and invoicing. `project_disbursement` handles re-invoicing of costs to customers. These are **professional-services modules**: they don't model donor agreements, ceilings or eligibility. For E-CASS, grants are modelled with analytic accounts (demo) plus a custom `ecass_grant` module (doc 11).

## 4. Modules deliberately not activated

- Sales/e-commerce/manufacturing/carriers (not relevant).
- Country localisations (`account_be`, `account_fr`, `account_syscohada`, …): no South Sudan localisation exists. SYSCOHADA is the OHADA (francophone West/Central Africa) framework and isn't applicable.
- `ldap_authentication`, `authentication_saml`: options if E-CASS later uses a central identity provider.
- `account_tax_cash`: cash-basis *tax*, which is not cash-basis financial reporting.
- `project_plan`, `account_invoice_defer` (deferred revenue/expense spreading): candidates for Phase 3.

## 5. Known limitations summary

1. No NGO-specific objects (grant, fund, advance, payroll, commitment).
2. Budget is reporting-only.
3. Approval rules count distinct users but don't separate maker from approver, and wizard paths bypass them (T04b, T14b/c).
4. Reporting templates are text documents, so XLSX output isn't possible without new templates.
5. Universal chart type defects must be corrected during CoA configuration.
6. The development branch (8.3) is not a release. Production must use **8.0 LTS** (released 20 Apr 2026, supported ≥ 5 years) or 8.2.
