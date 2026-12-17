# 19 — RFQ Clarification Questions

To: tenders@e-cass.org · Subject: **Clarification – E-CASS/RFQ/FIN-SYS/2026/001** · Deadline: **20 December 2026**.

These questions are ready to send. They are neutral and do not disclose the proposed product. Priority **A** questions change the price or the architecture; **B** questions change scope details; **C** questions refine the plan.

## A. Scope and budget

| # | Pri. | Question | Why it matters | RFQ § |
|---|---|---|---|---|
| Q-01 | A | Does E-CASS have an indicative budget or budget ceiling for (a) implementation and (b) annual recurring costs? | Determines whether full scope or a phased approach is realistic | 11C, 13 |
| Q-02 | A | How many named users are expected at go-live and in three years, split by role (finance staff, approvers, budget holders, read-only/auditors)? How many field offices need access? | Sizing, licensing statement (§5.16), training | 5.16, 14 |
| Q-03 | A | What are the expected annual volumes: journal lines, supplier invoices, payments, active grants, donors, employees, fixed assets, documents/attachments (GB)? | Hosting sizing, migration effort, performance testing | 6.1, 7 |
| Q-04 | A | What is the expected go-live date, and is a phased go-live acceptable (core accounting and controls first, then grants/budget control/advances)? | Plan, payment milestones | 7, 15 |
| Q-05 | A | Is the RFQ open to a solution built on open-source software, delivered and supported by a registered company, where the GPL licence provides the right to supply instead of a manufacturer's authorisation letter? | Eligibility (§10 "authorized commercial rights") | 10, 11A |

## B. Accounting and finance

| # | Pri. | Question | Why it matters | RFQ § |
|---|---|---|---|---|
| Q-06 | A | Which financial reporting framework do E-CASS's statutory/audited accounts follow (IFRS, IFRS for SMEs, IPSAS, national requirements, donor cash-basis)? Who is the external auditor? | Fund accounting design, reports, §5.15 | 5.1, 5.15 |
| Q-07 | A | Should grant income be recognised as expenditure is incurred (deferred income / release from restriction), on receipt, or per donor rules? | Core design of CM-01/CM-02 | 5.6, 5.15 |
| Q-08 | A | Which donors and report formats must be produced at go-live (please share 2–3 sample donor financial reports)? | Number of report templates | 5.3, 5.12 |
| Q-09 | A | Budget control: should exceeding a budget line **block** the transaction, or warn and require an override? At which stage (requisition, purchase order, invoice, payment)? Who may approve overrides? | CM-03 design | 5.4 |
| Q-10 | A | Please share the approval matrix: transaction types, amount thresholds (in USD or SSP?), number of levels, roles, and delegation rules. | CM-04 design | 5.14 |
| Q-11 | B | What is the functional currency (USD or SSP)? Which rate source should be used for SSP (Bank of South Sudan, commercial bank, donor-prescribed rates)? Is revaluation needed monthly? | FX configuration | 5.8 |
| Q-12 | A | Payroll: is an integrated payroll module required at go-live, or is an established external payroll with automatic GL journal import acceptable? Headcount? Who currently calculates PAYE and pension contributions? | Largest optional cost item | 5.9 |
| Q-13 | B | Please confirm the statutory deductions to support (withholding tax on suppliers, PAYE, social security/pension) and provide current rates or the responsible tax adviser. | CM-13 / payroll | 5.5, 5.9 |
| Q-14 | B | Is a new chart of accounts expected to be designed, or will E-CASS provide its existing chart and coding structure (dimensions)? | Configuration effort | 5.2, 7 |
| Q-15 | B | Which depreciation methods and asset categories are required (straight-line only, or reducing balance as well)? Is there an existing asset register? | CM-10 | 5.10 |
| Q-16 | B | Advances: what types exist (staff, travel, operational, supplier), what is the liquidation deadline policy, and may a staff member hold more than one open advance? | CM-05 | 5.11 |
| Q-17 | B | "Cash-basis reporting where required": is a separate cash-basis set of statements needed, or a cash-basis view of donor reports? | CM-07 | 5.1 |

## C. Migration, integration, hosting

| # | Pri. | Question | Why it matters | RFQ § |
|---|---|---|---|---|
| Q-18 | A | What system holds the current accounts (Excel, QuickBooks, Sage, other), and how many years of history must be migrated (opening balances only, or detailed transactions)? | Migration effort | 4, 7 |
| Q-19 | B | Which banks does E-CASS use, and what statement export formats do they offer (MT940, CAMT.053, OFX, CSV, PDF only)? | Bank import/automation | 5.7 |
| Q-20 | B | Any data residency requirement (e.g. data must stay in a specific country/region) or donor rules on hosting location? | Cloud region | 6.1, 6.4 |
| Q-21 | B | Which MFA methods are acceptable (authenticator app, SMS, organisational single sign-on such as Microsoft 365 / Google Workspace)? Does E-CASS already have such an account? | MFA design; SMS reliability | 6.2 |
| Q-22 | B | Required RPO and RTO, and expected availability (e.g. 99.5% or 99.9%)? Is support needed outside East Africa Time business hours? | DR design, SLA cost | 6.3, 9 |
| Q-23 | C | Integration with spreadsheets: is export to Excel sufficient, or is import from Excel templates required (e.g. budgets, payroll journals)? | Integration scope | 4, 5.12 |

## D. Commercial and procedural

| # | Pri. | Question | Why it matters | RFQ § |
|---|---|---|---|---|
| Q-24 | B | Number of training sessions and participants per audience, and should training be delivered on-site in Juba, remote, or both? | Training cost, travel | 8 |
| Q-25 | B | Is the 20/30/30/20 payment structure fixed, or can the vendor propose an alternative (e.g. monthly development instalments)? | Cash flow | 15 |
| Q-26 | C | What contract period is expected for support and hosting after go-live (12 months, 3 years)? | Pricing of recurring items | 14 |
| Q-27 | C | Should prices include South Sudan taxes (VAT/WHT on services), and which entity will be invoiced? | Price build-up | 11C |
| Q-28 | C | For the demonstration (§12), will E-CASS provide a scenario/data set, and what notice period will shortlisted vendors receive? | Demo preparation | 12 |
| Q-29 | C | Can the technical proposal be submitted by email only (PDF, signed), or is a physical copy also required? | Logistics | 17 |
