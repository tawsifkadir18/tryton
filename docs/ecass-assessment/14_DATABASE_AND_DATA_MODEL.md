# 14 — Database and Data Model

Database: PostgreSQL 16, `ecass_demo` (41 MB with the demo data, 15 Dec 2026). Tables are created and migrated by `trytond-admin` from Python model definitions. There are no hand-written DDL files (like Hibernate `ddl-auto=update`, but with explicit migration code in each model's `__register__`).

## 1. Size of the schema (55 modules activated)

| Object | Count |
|---|---|
| Tables | 298 |
| Models (`ir.model`) | 425 |
| Fields (`ir.model.field`) | 5,852 |
| Model access rules (`ir.model.access`) | 285 |
| Record rules (`ir.rule`) | 109 |
| Menus | 240 |
| Buttons | 155 |
| Groups | 31 |
| Scheduled jobs (`ir.cron`) | 16 |

Demo row counts: `account_account` 166, `account_move` 32, `account_move_line` 73, `analytic_account_line` 126, `account_invoice` 9, `account_asset_line` 61, `currency_currency_rate` 12, `ir_model_log` 1,594, `res_user` 8, `party_party` 16, `company_employee` 6.

## 2. Conventions

| Convention | Meaning |
|---|---|
| Table name | Model name with `.` → `_` (`account.move.line` → `account_move_line`) |
| Primary key | `id` integer (sequence) on every table |
| Audit columns | `create_uid`, `create_date`, `write_uid`, `write_date` on every table |
| Many2One | Integer FK column with `ON DELETE` per field definition (`RESTRICT`/`CASCADE`/`SET NULL`) |
| One2Many / Many2Many | Reverse FK / relation table (`*_rel`) |
| Reference fields | Text `'model,id'` (e.g. `account_move.origin = 'account.invoice,12'`). **No FK integrity**, checked by the ORM |
| Selection fields | `VARCHAR` with allowed values enforced by the ORM |
| Numeric | `NUMERIC` (no floats for money); `digits` per currency |
| Multi-company | `company` column + record rules restrict to the user's companies |
| Translations | `ir_translation` for translatable fields |

## 3. Core accounting model

```mermaid
erDiagram
  COMPANY ||--o{ FISCALYEAR : has
  FISCALYEAR ||--o{ PERIOD : contains
  JOURNAL ||--o{ MOVE : groups
  PERIOD ||--o{ MOVE : dated_in
  MOVE ||--|{ MOVE_LINE : "balanced lines"
  ACCOUNT ||--o{ MOVE_LINE : posted_to
  PARTY ||--o{ MOVE_LINE : "receivable/payable"
  RECONCILIATION ||--o{ MOVE_LINE : matches
  MOVE_LINE ||--o{ ANALYTIC_LINE : "split per dimension root"
  ANALYTIC_ACCOUNT ||--o{ ANALYTIC_LINE : tagged
  INVOICE ||--o| MOVE : "creates on post"
  INVOICE ||--|{ INVOICE_LINE : has
  INVOICE_LINE }o--o{ ANALYTIC_ACCOUNT : "analytic entries"
  ASSET ||--|{ ASSET_LINE : depreciation
  ASSET_LINE ||--o| MOVE : "depreciation move"
  CURRENCY ||--o{ RATE : dated
```

| Table | Key columns | Notes |
|---|---|---|
| `account_move` | company, journal, period, date, number, state (`draft`/`posted`), post_date, origin, description | Posting assigns `number` from the period/fiscal-year sequence; posted moves are immutable |
| `account_move_line` | move, account, debit, credit, party, second_currency, amount_second_currency, maturity_date, reconciliation, state, **analytic_state** | One currency per company (functional, USD). Foreign currency kept in `second_currency` / `amount_second_currency`; the rate is implicit in amount ÷ amount_second_currency and in the dated rate table |
| `analytic_account_account` | code, name, type (`root`/`view`/`normal`/`distribution`), parent, root, state | Each **root** is one dimension (PRJ, DON, LOC, DEP, ACT, FND in the demo) |
| `analytic_account_line` | move_line, account, debit, credit, date | One line per root per move line. Segmented reports aggregate these without duplicating GL lines |
| `account_invoice` | type (`in`/`out`), party, reference, invoice_date, accounting_date, currency, state, move, validated_by, posted_by, totals cache | `validated_by`/`posted_by` give who approved (with `account_invoice` employee tracking) |
| `currency_currency_rate` | currency, date, rate | One rate per currency per date. **Editing a past rate overwrites it** (T08c) |
| `account_period` | fiscalyear, start/end, state (`open`/`closed`/`locked`), type | Closing blocks posting; `locked` is final |
| `account_budget*`, `analytic_account_budget*` | budget, account/analytic account, amount, periods | Report-only (no enforcement) |
| `account_asset`, `account_asset_line` | product, value, residual, start/end dates, depreciation_method (`linear`), lines with move | No custodian/location/serial |

## 4. Control and audit tables

| Table | Content | Gap |
|---|---|---|
| `ir_model_log` | resource (`model,id`), event (create/write/delete/button…), target (field or button names), user, timestamp | **No old/new values** (CM-09) |
| `*__history` tables (modules `account_invoice_history`, `purchase_history`) | Versioned copies of parties, addresses, identifiers, payment terms (so a posted invoice shows the party data valid at its date) and of purchases/purchase lines | Does **not** version invoices, moves, accounts or budgets |
| `ir_attachment` | resource (`model,id`), name, type, data/file_id (filestore), link | Deletion not blocked after posting (T15b) |
| `ir_model_button_rule` (+ `_click`) | button, number_user, group, condition (PYSON); clicks per user | Basis for maker-checker; no creator identity rule |
| `res_user_login_attempt` | login, IP network, timestamp | Throttling |
| `ir_session` | key (64-char token, plaintext), user, create/write date | SEC-05 |
| `res_user`, `res_group`, `res_user-res_group`, `res_user_role` | Users, groups, time-bound roles | |
| `ir_model_access`, `ir_model_field_access`, `ir_rule*` | Authorisation | Default-allow without rule (SEC-04) |

## 5. Demo master data (NGO coding model)

| Dimension root | Code | Examples | RFQ 5.2 dimension |
|---|---|---|---|
| Projects / grants | PRJ | GR-FCF-01 (BL1–BL5, INC), GR-GHF-02, CORE/ADM | Project, grant, budget line |
| Donors | DON | FCF, GHF, OWN | Donor / funding source |
| Locations | LOC | JUB, BOR, YAM | Location / field office |
| Departments | DEP | FIN, PRG, LOG, EXE | Department / cost centre |
| Activities | ACT | OUT1 (A1.1, A1.2), OUT2 (A2.1), SUP | Activity / output |
| Funds | FND | R-DIR, R-IND, UNR | Direct/indirect, restricted/unrestricted |

GL holds the *nature* of the transaction (account); analytics hold *who/where/why*. A design decision for implementation: whether the donor dimension is derived from the grant (recommended in CM-01, to avoid inconsistent coding) instead of entered separately.

## 6. Proposed new tables (custom modules, not built)

| Module | Main tables |
|---|---|
| CM-01 | `ecass_grant`, `ecass_grant_budget_line`, `ecass_grant_tranche`, `ecass_grant_eligibility_rule` |
| CM-02 | `ecass_fund`, `ecass_fund_release` |
| CM-03 | `ecass_budget_revision`, `ecass_budget_transfer`, `ecass_budget_commitment`, `ecass_budget_override` + version/state columns on budget tables |
| CM-04 | `ecass_approval_policy`, `ecass_approval_policy_level`, `ecass_approval_request`, `ecass_approval_delegation` |
| CM-05 | `ecass_advance`, `ecass_advance_liquidation`, `ecass_advance_liquidation_line` |
| CM-09 | `ecass_audit_change`, `ecass_currency_rate_history` |
| CM-10 | columns on `account_asset` + `ecass_asset_transfer`, `ecass_asset_verification`, `ecass_asset_maintenance` |
| CM-06 | `ecass_payroll_run`, `ecass_payslip`, `ecass_payslip_line`, `ecass_pay_component`, `ecass_employee_contract` |

## 7. Data migration approach

1. **Inputs from E-CASS:** chart of accounts, trial balance at cut-over date, open AP/AR by document, bank balances, fixed asset register with accumulated depreciation, grants with budgets and spend-to-date, open advances, employees.
2. **Mapping workbook:** old account → new account + default dimensions. Signed off by the Finance Manager.
3. **Load scripts** with proteus (as used for the demo): one opening move per balance-sheet group with analytic coding, open items as individual lines (so they can be reconciled later), assets via the asset model with *already depreciated* amounts.
4. **Validation:** trial balance at cut-over equals legacy TB to the cent; AP/AR ageing equals the legacy ageing; grant spend-to-date equals donor reports; sign-off record.
5. **Rehearsals:** at least two dry runs on staging before go-live.

## 8. Portability (RFQ 6.4)

- Full SQL dump (`pg_dump -Fc`) + filestore archive = complete copy.
- CSV export of any list from the client; JSON-RPC API for programmatic export.
- Schema is documented by the models themselves (`ir.model`, `ir.model.field`), which can be exported as a data dictionary.
