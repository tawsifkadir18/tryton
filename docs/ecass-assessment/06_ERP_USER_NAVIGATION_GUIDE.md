# 06 — ERP User Navigation Guide (ECASS demo)

Database **`ecass_demo`** at <http://127.0.0.1:8000/>. Company: **Nile Basin Resilience Initiative (NBRI) – FICTIONAL DEMO**. All names, amounts, rates and documents are fictional.

> Items marked **[WORKAROUND]** are standard Tryton records used to *illustrate* an NGO process that Tryton does not natively provide (e.g. staff advances, payroll). They do not mean the feature exists. Items marked **[GAP]** show something that does not exist. See doc 10.

## 1. Logging in

1. Open <http://127.0.0.1:8000/>, choose database `ecass_demo`.
2. Log in as a demo user (passwords: `~/tryton-dev/etc/demo_users.txt`) or `admin` (`~/tryton-dev/etc/admin.pass`).
3. The left pane is the **menu**. Each menu item opens a **tab** with a *list view*; double-click a row to open the *form view*. Toolbar: New, Save, Switch view, Reload, Previous/Next, Attachments (paper-clip), Notes, Actions/Relate/Print (cog, link and printer icons).
4. Filters: type in the search bar (e.g. `State: Posted`), or use the funnel icon. Bookmarks (star) save filters.

### Demo users and what they can do

| Login | Groups (exactly as created by `build_ngo_demo.py`) | Intended use in the demo |
|---|---|---|
| `fin.officer` | Accounting, Statement, Payment, Purchase, Purchase Request, Account Budget | **Maker**: create entries, supplier invoices, statements |
| `fin.manager` | Accounting, Accounting Administration, Statement, Payment, Payment Approval, Account Budget, Analytic Administration, Purchase | **Checker / level-1 approver**: posts entries and supplier invoices, closes/reopens periods |
| `exec.director` | Accounting, Payment Approval, Purchase Requisition Approval, Purchase | **Level-2 approver**: invoices > 5,000 USD, requisition approval, 2nd poster of journal entries |
| `prog.manager` | Purchase Requisition, Project Administration, Timesheet Administration | Raises requisitions, manages projects |
| `logistics` | Purchase, Purchase Request, Purchase Requisition, Stock | Purchase orders, goods receipt (GRN) |
| `auditor` | none | Demonstrates that a user with no groups sees almost nothing. [GAP] A real read-only auditor role must be designed (CM-11) |
| `admin` | Administration only (no business groups) | Configuration. *Cannot post supplier invoices* because of the button rules |

Exact group membership is in *Administration › Users › Users* › tab *Access Permissions*. Using a **role** (module `user_role`) is shown in §7.

## 2. Menu map (where things are)

| Business need | Menu path |
|---|---|
| Chart of accounts | Financial › Configuration › General Account › Accounts (tree with balances: Financial › Reporting › Chart of Accounts) |
| Journal entries (moves) | Financial › Entries › Moves |
| Journal entries awaiting post | Financial › Entries › Moves, filter `State: Draft` |
| Supplier invoices / bills | Financial › Invoices › Supplier Invoices |
| Customer (donor) invoices | Financial › Invoices › Customer Invoices |
| Payments | Financial › Payments › Lines to Pay / Payable Payments / Receivable Payments |
| Bank statements | Financial › Statements › Statements |
| Fiscal years / periods | Financial › Configuration › Fiscal Years › Fiscal Years / Periods; close/reopen in Financial › Processing › Periods |
| Analytic accounts (donor, grant, location…) | Financial › Configuration › Analytic › Accounts (balances: Financial › Reporting › Chart of Analytic Accounts) |
| Unallocated analytic lines | Financial › Processing › Analytic Lines to Complete |
| Budgets (GL) | Financial › Budgets › Budgets |
| Budgets per grant line (analytic) | Financial › Budgets › Analytic Budgets |
| Fixed assets | Financial › Assets › Assets; post depreciation with Financial › Assets › Create Assets Moves |
| Reports | Financial › Reporting › Balance Sheet / Income Statement / General Ledger (also prints the **Trial Balance**) / Aged Balance / Budgets / Analytic Budgets / Print Depreciation Table |
| Currencies and rates | Currencies › Currencies (rates inside each currency; editing restricted to currency administrators) |
| Purchase requisitions | Purchases › Requisitions |
| Purchase requests (from approved requisitions) | Purchases › Requests |
| Purchase orders | Purchases › Purchases |
| Goods received (GRN) | Inventory & Stock › Shipments › Supplier Shipments |
| Projects / tasks | Projects › Projects |
| Employees | Companies › Employees |
| Parties (donors, suppliers, staff) | Parties › Parties |
| Audit trail of a record | Administration › Models › Models › Logs (filter by resource); admin only by default |
| Approval rules | Administration › Models › Models Access › Buttons (open a button › *Rules*) |
| Dashboard | Dashboard |

## 3. What is in the demo

| Area | Content |
|---|---|
| Company | USD functional currency, timezone Africa/Juba, fiscal year FY2026 with 12 monthly periods |
| Currencies | USD, SSP, EUR, KES. SSP fictional rates: 4000 (1 Jan) → 5200 (1 Dec) |
| Chart of accounts | Universal chart + NGO accounts: bank/cash USD and SSP (1.1.1.10/11/20/21/90), grants receivable 1.2.1.10, staff advances 1.2.3.10, WHT/PAYE/pension payables 2.5.x, deferred grant income 2.2.2.10, net assets 3.5.x, grant income 4.4.x, programme and support expenses 5.3.01–5.3.10, FX differences 6.2.1 |
| Analytic dimensions (6 roots) | **PRJ** grants `GR-FCF-01`, `GR-GHF-02` with budget lines BL1–BL5 + income nodes `/INC`, plus CORE/ADM · **DON** donors FCF, GHF, OWN · **LOC** JUB, BOR, YAM · **DEP** FIN, PRG, LOG, EXE · **ACT** OUT1 (A1.1, A1.2), OUT2 (A2.1), SUP · **FND** restricted direct / indirect / unrestricted |
| Budgets | GL budget *FY2026 Organisational Budget*; analytic budget per grant budget line |
| Transactions | Opening balances; 2 donor invoices + receipts [WORKAROUND for grant receipts]; 5 supplier invoices (one in SSP 10,800,000, paid in July → realised FX gain of 254.58 USD); vehicle invoice creating asset #1 with 9 depreciation moves; requisition PR-2026-031 → PO → GRN-0812 → invoice BSC-2026-077; April bank statement with bank charge |
| Draft items to practise on | `ADV-001` staff advance [WORKAROUND], `LIQ-001` advance liquidation [WORKAROUND], `PAY-2026-06` June payroll journal [WORKAROUND – no payroll module] |
| Evidence | 4 placeholder PDFs attached to invoices/moves (paper-clip icon) |

## 4. Walk-throughs

### 4.1 Maker–checker on a journal entry (ADV-001)

Rule configured: *account.move › Post* requires **2 distinct users** (button rule, number_user = 2).

1. Log in as **fin.manager**. *Financial › Entries › Moves*, filter `Description` contains `ADV-001` (3,000 USD advance to the Bor field officer). Open it: debit Staff Advances 1.2.3.10, credit cash.
2. Click **Post**. The entry stays **Draft**; the button now shows 1 of 2 clicks (recorded in the log).
3. Log out, log in as **exec.director**, open the same move and click **Post** → state **Posted**, number assigned.
4. Try editing or deleting it: refused. To undo you must use *cog › Cancel Moves* (creates a reversal) — note **[GAP]** reversal is not subject to the 2-user rule (test T04b).

Repeat for `LIQ-001` (liquidation: 2,350 training costs) and `PAY-2026-06` (June payroll journal, 17,000 gross split by grant).

### 4.2 Supplier invoice with approval thresholds

Rules: posting a supplier invoice requires group *Account Administration*; if total > 5,000 USD also group *Purchase Requisition Approval*.

1. **fin.officer**: *Financial › Invoices › Supplier Invoices › New*. Supplier e.g. *Juba Stationery & Supplies Ltd (FICTIONAL)*, invoice date, reference, lines with an expense account (5.3.xx) and **analytic accounts** for every root (Grant line, Donor, Location, Department, Activity, Fund).
2. Click **Validate** (allowed). **Post** is refused for fin.officer.
3. Attach the scanned invoice: paper-clip › Add.
4. **fin.manager** opens it and clicks **Post**. If the total ≤ 5,000 it posts. If > 5,000 the click is registered but it stays *Validated* until **exec.director** also clicks Post.
5. Try entering the same supplier + reference again → *similar invoice* warning (can be overridden: T16).

[GAP] The creator can also be the approver if they hold both groups (T14b/T14c). Segregation of duties needs custom module CM-04.

### 4.3 Requisition → PO → GRN → invoice (three-way flow)

1. **prog.manager**: *Purchases › Requisitions › New* (employee, warehouse, lines with product and estimated price, supply date). **Wait** → state *Waiting*.
2. **exec.director** (group Purchase Requisition Approval): **Approve**. A *Purchase Request* is created.
3. **logistics/fin.officer**: *Purchases › Requests* › select › *Create Purchase* → draft PO. Quote → Confirm → Process.
4. **logistics**: *Inventory & Stock › Shipments › Supplier Shipments* — receive the incoming moves → *Received* → *Done* (GRN).
5. Invoice is created by the PO (invoice method *On Shipment*/fulfilment); fin.officer completes it, posting per §4.2 (BSC-2026-077 is under 5,000 USD, so fin.manager alone posts it).

Look at PR-2026-031 / GRN-0812 / BSC-2026-077 in the demo for the finished example. [GAP] No automatic price/quantity tolerance block (3-way *match* control is partly manual).

### 4.4 Bank statement and reconciliation

*Financial › Statements › Statements* › open *April Bank USD*. Lines match the payment of invoice JSS-7781 and a 35 USD bank charge. Buttons: **Validate** → **Post**. Imports: OFX, MT940, CAMT.053 via *Statements › Import Statement*.

### 4.5 Multi-currency (SSP)

Open the SSP supplier invoice (10,800,000 SSP). Tab *Other info* / currency → the USD equivalent uses the rate on the invoice date. Its July payment used a different rate, so a realised FX gain (254.58 USD, the SSP weakened between booking and payment) was booked on 6.2.1. Rates: *Currencies › Currencies › SSP* (admin only; fin.manager is refused — T08b).

### 4.6 Budgets vs actuals

*Financial › Reporting › Analytic Budgets* (or open the budget and click *Lines*). Columns: amount, actual, percentage. Grant GR-FCF-01 BL lines show spend against budget. [GAP] Nothing blocks posting over budget (T12: 20,000 posted against 8,000 budget = 250%). No commitments/encumbrances.

### 4.7 Fixed assets

*Financial › Assets › Assets* › asset #1 (vehicle, 38,000 USD, residual 8,000, 60 months linear). Tab *Lines* shows the schedule; *Print Depreciation Table* report. Run *Financial › Assets › Create Assets Moves* for a date to post the next months. [GAP] No custodian, location, serial number, tagging or disposal-approval fields (CM-10).

### 4.8 Period close

*Financial › Processing › Periods* › select *2026-01* › **Close**. Posting into it is then refused. **fin.manager** can **Re-Open** (fin.officer cannot). [GAP] No reason/approval captured on reopen.

### 4.9 Reports

*Financial › Reporting › General Ledger* (select accounts, then the printer icon › *Trial Balance* or *General Ledger*), *Balance Sheet*, *Income Statement* → set dates/period → **Print**. Output is ODT, or PDF when the report's extension is set to PDF (LibreOffice conversion). Excel output is not produced for these text reports — export lists instead with the toolbar menu **Export...** (CSV) — T10.

## 5. Audit trail

Every create/write/delete/button click is logged in `ir.model.log` with user, time and *field names* (not old/new values). View it in *Administration › Models › Models › Logs* (administrator). Posted entries cannot be changed. Modules `account_invoice_history` and `purchase_history` keep dated versions of party/address/payment-term data and of purchases, so old documents show the data valid at their date. They do not keep a history of invoice or journal-entry changes.

## 6. Resetting things you break

- Restore the full demo: `pg_restore` from `~/tryton-dev/backups/ecass_demo_ngo_built.dump` (stop services first), or rebuild via doc 05 §5.
- Unlock a user after too many failed logins: wait 30 minutes (doc 05 §7).

## 7. Roles (user_role)

*Administration › Users › Roles* defines a role as a set of groups. On a user, tab *Roles* assigns a role with optional **from/to dates** — useful for temporary delegation (e.g. acting Finance Manager while on leave). Changes apply at next login/reload.
