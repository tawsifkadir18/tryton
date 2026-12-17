"""Requirement-by-requirement data for RFQ E-CASS/RFQ/FIN-SYS/2026/001.

One row per bullet / obligation in the RFQ. Used to generate
09_RFQ_COMPLIANCE_MATRIX.xlsx and 08/10 markdown tables.

Codes
  cls  C  Compliant (standard)          CF Configurable
       CD Custom Development            TP Third-Party Integration
       NA Not Available                 SV Service / commercial obligation
                                           (vendor, not a software feature;
                                           excluded from software %)
  cur  D  Demonstrated in local demo    W  Demo WORKAROUND only (feature absent)
       P  Partially implemented         N  Not implemented locally
       X  Not applicable (service/commercial)
  ver  R  Verified at runtime (test id in 'test')
       S  Verified by source-code review
       U  Unverified
       X  Not applicable
Pages: RFQ rendered to PDF with LibreOffice (19 pages); Word pagination may
differ by +-1 page.
Effort: indicative person-days for the gap on that row. Rows covered by the
same custom module overlap: use 16_EFFORT_AND_COST_ESTIMATION.xlsx for totals.
"""

PAGES = {'5.1': 3, '5.2': 3, '5.3': 4, '5.4': 4, '5.5': 5, '5.6': 5,
    '5.7': 5, '5.8': 6, '5.9': 6, '5.10': 7, '5.11': 7, '5.12': 8,
    '5.13': 8, '5.14': 9, '5.15': 9, '5.16': 10, '6': 10, '6.1': 10,
    '6.2': 11, '6.3': 11, '6.4': 11, '7': 11, '8': 12, '9': 13, '10': 13,
    '11': 14, '12': 15, '13': 16, '14': 17, '15': 17, '16': 17, '17': 18,
    '18': 18, '19': 19, '20': 19, '4': 2}

CM = {
    'CM-01': 'ecass_grant - donors, grants/awards, ceilings, tranches, '
        'eligibility, closure',
    'CM-02': 'ecass_fund - restricted/unrestricted fund accounting and '
        'net-asset releases',
    'CM-03': 'ecass_budget_control - versions, revisions, transfers, '
        'commitments, hard/soft budget checks with override log',
    'CM-04': 'ecass_approval - maker-checker-authoriser, SoD (creator != '
        'approver), limits in company currency, delegation, reasons',
    'CM-05': 'ecass_advance - staff/travel/operational advances, '
        'liquidation, ageing, alerts',
    'CM-06': 'ecass_payroll - payroll runs, components, statutory '
        'deductions (South Sudan rules to be validated), payslips, GL',
    'CM-07': 'ecass_reports - cash-flow, net assets, donor/grant reports, '
        'BvA periods, FX gain/loss, XLSX (.fods) templates',
    'CM-08': 'ecass_dashboard - KPI boards (budget use, cash, advances, '
        'grant balances)',
    'CM-09': 'ecass_audit - value-level change history, evidence locking, '
        'rate history, period reopen reasons, activity reports',
    'CM-10': 'ecass_asset_ext - custodian, location, serial, donor, '
        'transfers, verification, reducing balance',
    'CM-11': 'ecass_security - TOTP MFA, password complexity/expiry, '
        'session hardening, login monitoring alerts',
    'CM-12': 'ecass_treasury - inter-account/office transfers, petty cash '
        'imprest, cash position & forecast',
    'CM-13': 'ecass_ap_ext - withholding tax at payment, payment voucher '
        'print, AP statements',
}

ROWS = []


def R(sec, text, mand, module, cls, cur, ver, exist, missing, solution,
        pd=0, prio='Medium', test='', dep=''):
    ROWS.append(dict(sec=sec, text=text, mand=mand, module=module, cls=cls,
            cur=cur, ver=ver, exist=exist, missing=missing,
            solution=solution, pd=pd, prio=prio, test=test, dep=dep))


M, P = 'Mandatory', 'Preferred'
H, MED, L = 'High', 'Medium', 'Low'

# ---------------------------------------------------------------- 5.1
s = '5.1'
R(s, 'Fully integrated double-entry accounting framework', M, 'account',
    'C', 'D', 'R', 'Moves must balance before posting (SQL SUM check)', '-',
    'Use standard', 0, H, 'T02, T09')
R(s, 'General Ledger (GL) management', M, 'account', 'C', 'D', 'R',
    'Accounts, journals, moves, GL account view & report', '-',
    'Use standard', 0, H, 'T10')
R(s, 'Journal entry creation, review, approval, posting and reversal', M,
    'account + ir.model.button.rule', 'CD', 'P', 'R',
    'Create/post/cancel(reversal); button rules give N-user approval',
    'Reviewed/approved states; reversal wizard posts without 2nd user '
    '(T04b); no reason capture', 'CM-04 approval states on account.move; '
    'route reversal through approval', 8, H, 'T01, T04, T04b', 'CM-04')
R(s, 'Automated debit and credit postings', M, 'account_invoice, '
    'account_asset, account_statement', 'C', 'D', 'R',
    'Invoices, payments, depreciation, statements post automatically', '-',
    'Use standard', 0, H, 'T05, T06, T19')
R(s, 'Configurable Chart of Accounts (CoA)', M, 'account', 'CF', 'D', 'R',
    'Template wizard + custom accounts/types (26 NGO accounts added)',
    'No NGO template; Universal chart has 16 type mismatches (ISS-03)',
    'Design E-CASS CoA as data module', 5, H, 'T09', '')
R(s, 'Accounting periods, financial years and period-end controls', M,
    'account', 'C', 'D', 'R', 'Fiscal years, monthly periods, close/lock',
    '-', 'Use standard', 0, H, 'T17')
R(s, 'Accrual-based accounting', M, 'account, account_invoice', 'C', 'D',
    'R', 'Invoices recognised on invoice date; accrual moves', '-',
    'Use standard', 0, H, 'T05')
R(s, 'Cash-basis reporting capability where required', M,
    'account (account_tax_cash is tax only)', 'CD', 'N', 'S',
    'Cash journals identifiable; tax on cash basis only',
    'No cash-basis financial statements', 'CM-07 cash-basis view of I&E '
    'from reconciled payments', 6, MED, '', 'CM-07')
R(s, 'Trial Balance generation', M, 'account', 'C', 'D', 'R',
    'Trial balance report (ODT, PDF via LibreOffice)', 'XLSX not from '
    'template (T10)', 'Use standard + CSV export', 0, H, 'T10')
R(s, 'General Ledger transaction reports', M, 'account', 'C', 'D', 'R',
    'General ledger report & drill-down', '-', 'Use standard', 0, H, 'T10')
R(s, 'Statement of Financial Position (Balance Sheet)', M, 'account',
    'CF', 'D', 'S', 'Balance sheet from account type tree (BS/IS reports)',
    'NGO presentation (net assets) needs type design',
    'Configure account types for NGO SoFP', 2, H, 'T09')
R(s, 'Statement of Financial Performance (Income and Expenditure)', M,
    'account', 'CF', 'D', 'S', 'Income statement from account types',
    'NGO I&E layout by fund/restricted columns', 'Configure types; '
    'CM-07 for fund columns', 3, H, 'T09', 'CM-07')
R(s, 'Cash Flow Statement', M, '-', 'CD', 'N', 'S', 'None (verified: no '
    'cash-flow report in account module)', 'Direct/indirect cash-flow '
    'statement', 'CM-07 cash-flow report with account tagging', 8, H, '',
    'CM-07')
R(s, 'Changes in net assets/funds reporting', M, '-', 'CD', 'N', 'S',
    'Equity accounts only', 'Statement of changes in net assets by fund',
    'CM-02 + CM-07', 5, H, '', 'CM-02')
R(s, 'Notes and supporting schedules for financial statements', M,
    'account (GL, aged balance, asset table)', 'CD', 'P', 'S',
    'GL, aged balances, depreciation table', 'Notes templates',
    'CM-07 schedules; notes drafted by accountants', 5, MED, '', 'CM-07')
R(s, 'Opening balance management and controlled adjustments', M,
    'account (situation journal)', 'CF', 'D', 'R',
    'Opening move posted 1 Jan 2026 (demo); maker-checker on manual moves',
    'Migration tooling', 'Import via proteus/CSV + 2-user posting', 3, H,
    'T01')
R(s, 'Period closing and reopening restrictions', M, 'account', 'C', 'D',
    'R', 'Close/reopen limited to Accounting Administration; lock '
    'irreversible', 'No reason/approval captured on reopen',
    'CM-09 reopen reason log', 2, H, 'T17', 'CM-09')
R(s, 'Comparative financial reporting across accounting periods', M,
    'account (comparison context)', 'C', 'P', 'S',
    'Balance sheet/income comparison context with second date range',
    'Multi-period columns (e.g. 12 months) in one report',
    'CM-07 for multi-column', 2, MED, '')
R(s, 'Enforce double-entry integrity; prevent unbalanced postings', M,
    'account', 'C', 'D', 'R', 'Unbalanced move refused at post', '-',
    'Use standard', 0, H, 'T02')
R(s, 'Prevent unauthorized journal postings', M, 'account, button rules',
    'CF', 'D', 'R', 'Group-restricted buttons + 2-user rule',
    'Reversal bypass (T04b); creator may approve (T14b)', 'CM-04', 5, H,
    'T01, T13, T04b, T14b', 'CM-04')

# ---------------------------------------------------------------- 5.2
s = '5.2'
R(s, 'Flexible, expandable CoA with E-CASS-configurable codes and '
    'descriptions', M, 'account', 'C', 'D', 'R', 'Free codes, hierarchy',
    'Sub-accounts must share parent type (design constraint)',
    'Design CoA hierarchy accordingly', 0, H, 'T09')
for dim, prio in (('Organization and department', H),
        ('Project and program', H), ('Donor and funding source', H),
        ('Grant or award reference', H),
        ('Geographic location and field office', H),
        ('Activity and output', H), ('Budget line and cost category', H),
        ('Cost center and responsible unit', H),
        ('Direct and indirect expenditure classification', MED),
        ('Restricted and unrestricted funds', H)):
    R(s, f'Dimension: {dim}', M, 'analytic_account (multi-root)', 'CF', 'D',
        'R', '6 analytic roots in demo (PRJ, DON, LOC, DEP, ACT, FND)',
        'Dimensions apply to income/expense lines only; no '
        'cross-dimension validation (e.g. grant->donor)', 'Configure roots; '
        'CM-01 to derive donor/fund from grant', 2, prio, 'T11, T19',
        'CM-01')
R(s, 'Assign each transaction to relevant dimensions', M,
    'analytic_account, analytic_invoice, analytic_purchase', 'CF', 'D', 'R',
    'Invoice/PO/move lines carry 6 dimensions; analytic rules can '
    'auto-fill', 'Missing dimensions only flag line (analytic_state draft); '
    'balance-sheet lines not dimensioned', 'CM-01 mandatory dimension '
    'check at posting', 4, H, 'T05, T11')
R(s, 'Consolidated and segmented reports without duplicating '
    'transactions', M, 'analytic_account', 'C', 'D', 'R',
    'Analytic lines reference the single GL line', 'Pivot-style segment '
    'reports', 'CM-07 segment report', 3, H, 'T11')

# ---------------------------------------------------------------- 5.3
s = '5.3'
for text, cls, cur, ver, ex, mi, so, pd, pr, t in (
    ('Registration of multiple projects and grants', 'CF', 'D', 'R',
        'Grants as analytic accounts; project.work exists', 'No grant '
        'agreement record (donor, dates, ceiling, currency, conditions)',
        'CM-01 grant model', 10, H, 'T11'),
    ('Donor-specific budget structures', 'CF', 'D', 'R', 'Budget lines as '
        'analytic children of grant + analytic budget', 'Donor budget '
        'templates/mapping to CoA', 'CM-01/CM-03', 6, H, 'T11'),
    ('Project start and end dates', 'CD', 'P', 'S', 'project.work has '
        'dates; analytic accounts have none', 'Date validity on grant '
        'coding', 'CM-01 date checks at posting', 2, H, ''),
    ('Grant ceilings and approved funding amounts', 'CD', 'N', 'S', '-',
        'Ceiling field and enforcement', 'CM-01 + CM-03', 4, H, ''),
    ('Budget allocation by activity, output, location and expenditure '
        'category', 'CF', 'P', 'R', 'Analytic budget per single root',
        'Multi-dimension budget (grant x line x location)', 'CM-03', 8, H,
        'T11'),
    ('Tracking of expenditure against individual donor budgets', 'CF', 'D',
        'R', 'Analytic budget actual & % per budget line', '-',
        'Use standard', 0, H, 'T11'),
    ('Project-level income and expenditure statements', 'CF', 'P', 'R',
        'Analytic balances per grant', 'Formatted I&E per project',
        'CM-07', 4, H, 'T11'),
    ('Donor-specific financial reports', 'CD', 'N', 'S', '-', 'Donor '
        'templates (format per donor)', 'CM-07', 10, H, ''),
    ('Grant balances and unspent fund calculations', 'CD', 'P', 'S',
        'Budget - actual per line', 'Received - spent - committed per grant',
        'CM-01', 4, H, ''),
    ('Tracking of advances, commitments and outstanding obligations', 'CD',
        'N', 'S', 'Open POs visible; advances via party ledger (workaround)',
        'Commitments against grant budgets', 'CM-03 + CM-05', 6, H, ''),
    ('Identification of ineligible, unsupported or misallocated '
        'expenditure', 'CD', 'N', 'S', '-', 'Eligibility rules, flags, '
        'reclassification workflow', 'CM-01', 6, MED, ''),
    ('Project closure and final financial reporting', 'CD', 'N', 'S',
        'Analytic account state closed', 'Closure checklist, final report, '
        'refund of unspent balance', 'CM-01', 4, MED, ''),
    ('Consolidated organizational reporting across active and closed '
        'grants', 'C', 'D', 'R', 'GL is consolidated by design', '-',
        'Use standard', 0, H, 'T09'),
    ('Maintain separate project records while producing consolidated '
        'organizational accounts', 'CF', 'D', 'R', 'Analytic sub-ledgers + '
        'single GL', '-', 'Use standard', 0, H, 'T11'),
        ):
    R(s, text, M, 'analytic_account, analytic_budget, project', cls, cur,
        ver, ex, mi, so, pd, pr, t, 'CM-01')

# ---------------------------------------------------------------- 5.4
s = '5.4'
for text, cls, cur, ver, ex, mi, so, pd, pr, t in (
    ('Preparing annual organizational budgets', 'C', 'D', 'R',
        'account_budget per fiscal year, period split', '-', 'Use standard',
        0, H, 'T11'),
    ('Preparing project and donor-funded budgets', 'CF', 'D', 'R',
        'analytic_budget per grant budget line', '-', 'Use standard', 0, H,
        'T11'),
    ('Developing activity-based and departmental budgets', 'CF', 'P', 'S',
        'One analytic budget per root (ACT or DEP)', 'Combined dimensions',
        'CM-03', 4, MED, ''),
    ('Establishing approved, revised and forecast budgets', 'CD', 'N', 'S',
        'Budgets can be copied with factor', 'Version/state (approved, '
        'revised, forecast)', 'CM-03', 6, H, ''),
    ('Recording budget revisions with documented approval', 'CD', 'N', 'S',
        '-', 'Revision workflow + attachment', 'CM-03 + CM-04', 4, H, ''),
    ('Tracking actual expenditure against approved budgets', 'C', 'D', 'R',
        'Actual & percentage on budget lines', '-', 'Use standard', 0, H,
        'T11'),
    ('Generating Budget versus Actual (BvA) reports', 'CF', 'D', 'R',
        'Budget report views; CSV export', 'Printable BvA by period',
        'CM-07', 3, H, 'T11'),
    ('Calculating expenditure and budget utilization percentages', 'C', 'D',
        'R', 'percentage field', '-', 'Use standard', 0, H, 'T11'),
    ('Monitoring budget variances and commitments', 'CD', 'P', 'S',
        'Variance derivable', 'Commitments', 'CM-03', 4, H, ''),
    ('Alerts for overspending and approaching budget limits', 'CD', 'N',
        'R', '-', 'Thresholds + notifications', 'CM-03 + notification',
        3, H, 'T12'),
    ('Budget reallocation and transfer controls', 'CD', 'N', 'S', '-',
        'Transfer documents with approval', 'CM-03', 4, H, ''),
    ('Monthly, quarterly, semi-annual and annual budget reports', 'CF', 'P',
        'S', 'Period lines; date filters', 'Period-column report', 'CM-07',
        3, MED, ''),
    ('Cash-flow forecasting and expenditure projections', 'CD', 'N', 'S',
        '-', 'Forecast model', 'CM-12', 6, MED, ''),
    ('Prevent commitments/transactions exceeding approved budget unless '
        'authorized override is granted and recorded', 'CD', 'N', 'R',
        'None - over-budget invoice posted (T12)', 'Hard/soft check at PO '
        'confirm & invoice post; override with approver + reason',
        'CM-03', 12, H, 'T12'),
        ):
    R(s, text, M, 'account_budget, analytic_budget', cls, cur, ver, ex,
        mi, so, pd, pr, t, 'CM-03')

# ---------------------------------------------------------------- 5.5
s = '5.5'
for text, mod, cls, cur, ver, ex, mi, so, pd, pr, t in (
    ('Supplier and vendor registration', 'party', 'C', 'D', 'R',
        'Parties with addresses, identifiers', '-', 'Use standard', 0, H,
        'T05'),
    ('Supplier records and payment details', 'party, bank', 'C', 'D', 'S',
        'Bank accounts on parties (bank module)', '-', 'Use standard', 0, H,
        ''),
    ('Purchase invoice recording', 'account_invoice', 'C', 'D', 'R',
        'Supplier invoices', '-', 'Use standard', 0, H, 'T05'),
    ('Invoice verification and approval', 'account_invoice + button rules',
        'CF', 'D', 'R', 'Validate then post; FM/ED rules by amount',
        'Creator can approve (T14b)', 'CM-04', 3, H, 'T05, T14'),
    ('Payment voucher preparation', 'account_payment', 'CD', 'P', 'S',
        'Payments with approval step', 'Printable payment voucher with '
        'signatures', 'CM-13 voucher report', 3, H, ''),
    ('Supplier account statements', 'account', 'CF', 'P', 'S',
        'Party ledger in GL by party', 'Statement print', 'CM-13', 2, MED,
        ''),
    ('Accounts payable ageing reports', 'account (aged balance)', 'C', 'D',
        'S', 'Aged balance (suppliers)', '-', 'Use standard', 0, H, ''),
    ('Advance payments and supplier advances', 'account_deposit', 'CF', 'N',
        'S', 'Deposit accounts per party, applied to invoices', '-',
        'Configure deposit', 1, MED, ''),
    ('Payment scheduling and due-date tracking', 'account_invoice payment '
        'terms, account_payment', 'C', 'P', 'S', 'Payment terms, maturity '
        'dates, payment groups', '-', 'Use standard', 0, MED, ''),
    ('Withholding tax and other statutory deductions', 'account tax',
        'CD', 'N', 'S', 'Negative taxes on invoice possible',
        'WHT at payment, certificates, rates to be validated for South '
        'Sudan', 'CM-13', 6, H, ''),
    ('Supporting invoice and payment documentation', 'ir.attachment',
        'C', 'D', 'R', 'Attachments on any record', 'Deletable after '
        'posting (T15b)', 'CM-09 lock', 0, H, 'T15'),
    ('Supplier payment history', 'account', 'C', 'D', 'S', 'Reconciled '
        'payments per party', '-', 'Use standard', 0, MED, ''),
    ('Duplicate invoice detection or prevention controls',
        'account_invoice', 'C', 'D', 'R', 'Similar-invoice warning (party + '
        'reference +/-60 days)', 'Warning is bypassable', 'CM-04 hard block '
        'option', 1, H, 'T16'),
    ):
    R(s, text, M, mod, cls, cur, ver, ex, mi, so, pd, pr, t, 'CM-13')
R(s, 'Links with procurement: purchase requisitions, purchase orders, '
    'goods received and invoice matching', P, 'purchase_requisition, '
    'purchase, stock', 'C', 'D', 'R', 'Requisition approval -> request -> '
    'PO -> GRN -> invoice on fulfilment', 'Price/qty tolerance checks',
    'Use standard', 0, MED, 'demo phase 2')

# ---------------------------------------------------------------- 5.6
s = '5.6'
for text, cls, cur, ver, ex, mi, so, pd, pr, t in (
    ('Recording of donor grants and other institutional income', 'CF', 'W',
        'R', 'Grant tranches as customer invoices (workaround)',
        'Grant agreement object', 'CM-01', 4, H, 'T09'),
    ('Donor receivable balances', 'CF', 'D', 'S', 'Grants receivable '
        'account per donor party', '-', 'Use standard', 0, H, ''),
    ('Grant instalment and disbursement tracking', 'CD', 'W', 'S',
        'Invoice per tranche', 'Schedule of tranches vs agreement',
        'CM-01', 4, H, ''),
    ('Recording of bank and cash receipts', 'C', 'D', 'R', 'Receipts via '
        'pay wizard/statements', '-', 'Use standard', 0, H, 'T06'),
    ('Receipts allocation to projects and funding sources', 'CF', 'D', 'R',
        'Analytic on income line', 'Receipts on BS not dimensioned',
        'CM-02', 3, H, 'T11'),
    ('Outstanding receivables and ageing reports', 'C', 'D', 'S',
        'Aged balance customers', '-', 'Use standard', 0, MED, ''),
    ('Recognition and reconciliation of grant income', 'CD', 'P', 'S',
        'Manual journals; account_invoice_defer for deferral',
        'Income recognised on expenditure (IFRS/IPSAS NGO practice)',
        'CM-02 release-from-restriction', 6, H, ''),
    ('Deferred income and restricted fund tracking where applicable', 'CD',
        'P', 'S', 'Deferred income account exists', 'Automated deferral & '
        'fund balances', 'CM-02', 5, H, ''),
    ('Reporting of funding received, recognized, utilized and outstanding',
        'CD', 'N', 'S', '-', 'Grant funding report', 'CM-07', 3, H, ''),
        ):
    R(s, text, M, 'account_invoice, account, analytic_account', cls, cur,
        ver, ex, mi, so, pd, pr, t, 'CM-01')

# ---------------------------------------------------------------- 5.7
s = '5.7'
for text, mod, cls, cur, ver, ex, mi, so, pd, pr, t in (
    ('Multiple bank account registration', 'bank, account', 'C', 'D', 'R',
        'USD & SSP bank accounts/journals', '-', 'Use standard', 0, H,
        'T06'),
    ('Multiple cash accounts and petty cash management', 'account', 'CF',
        'P', 'S', 'Petty cash accounts/journals', 'Imprest replenishment '
        'workflow', 'CM-12', 3, H, ''),
    ('Cashbook management', 'account, account_statement', 'CF', 'P', 'S',
        'Journal/statement per cash account', 'Cashbook print with running '
        'balance', 'CM-07', 2, H, ''),
    ('Bank transaction recording and bank reconciliation', 'account_'
        'statement', 'C', 'D', 'R', 'Statements reconcile lines', '-',
        'Use standard', 0, H, 'T06'),
    ('Importing bank statements in supported formats', 'account_statement_'
        'ofx/mt940/sepa(camt)', 'C', 'P', 'S', 'OFX, MT940, CAMT.053, CSV',
        'Local bank formats unknown', 'Confirm bank formats; CSV mapping',
        2, H, ''),
    ('Identification of outstanding deposits and unpresented payments',
        'account', 'CF', 'P', 'S', 'Unreconciled lines on bank account',
        'Reconciliation report', 'CM-07', 2, MED, ''),
    ('Bank reconciliation adjustments with approval controls',
        'account_statement + button rules', 'CF', 'P', 'S', 'Statement '
        'post can carry button rules', 'Adjustment approval states',
        'CM-04', 2, MED, ''),
    ('Cash position reports', 'account', 'CF', 'P', 'S', 'Cash account '
        'balances by currency', 'Dashboard', 'CM-08', 2, MED, ''),
    ('Cash-flow forecasts', '-', 'CD', 'N', 'S', '-', 'Forecast',
        'CM-12', 5, MED, ''),
    ('Cash advances, retirements and liquidations', '-', 'CD', 'W', 'R',
        'Journal-entry workaround (ADV-001/LIQ-001)', 'Advance workflow',
        'CM-05', 0, H, 'demo'),
    ('Field office cash management', 'account + analytic LOC', 'CF', 'P',
        'S', 'Per-office cash accounts', 'Office-level access rules',
        'Record rules per company/office', 3, MED, ''),
    ('Inter-account and inter-office transfers', 'account', 'CF', 'P', 'S',
        'Transfer via transit account', 'Transfer document', 'CM-12', 3,
        MED, ''),
    ('Foreign currency bank account management', 'account (second '
        'currency)', 'C', 'D', 'R', 'SSP bank with second currency', '-',
        'Use standard', 0, H, 'T07'),
    ):
    R(s, text, M, mod, cls, cur, ver, ex, mi, so, pd, pr, t, 'CM-12')
R(s, 'Automated bank reconciliation where supported by bank/format', P,
    'account_statement_rule', 'CF', 'N', 'S', 'Statement rules match '
    'lines automatically', '-', 'Configure rules', 2, MED, '')

# ---------------------------------------------------------------- 5.8
s = '5.8'
for text, cls, cur, ver, ex, mi, so, pd, pr, t in (
    ('South Sudanese Pound (SSP) and US Dollar (USD)', 'C', 'D', 'R',
        'ISO currencies imported', '-', 'Use standard', 0, H, 'T07'),
    ('Other international currencies as required', 'C', 'D', 'S',
        'EUR, KES rates in demo', '-', 'Use standard', 0, MED, ''),
    ('Configurable exchange rates', 'C', 'D', 'R', 'Dated rates; ECB cron',
        'No SSP feed (ECB does not publish SSP)', 'Manual entry or CM '
        'feed from Bank of South Sudan', 2, H, 'T08'),
    ('Recording of transaction currency and functional/reporting currency',
        'C', 'D', 'R', 'Second currency stored on lines', '-',
        'Use standard', 0, H, 'T07'),
    ('Exchange-rate differences on transactions and settlements', 'C', 'D',
        'R', 'Exchange move on reconciliation', '-', 'Use standard', 0, H,
        'T07'),
    ('Realized and unrealized foreign exchange gains and losses', 'CD',
        'P', 'R', 'Realised: yes (T07)', 'Unrealised revaluation of open '
        'items/bank balances', 'CM-07/new revaluation wizard', 6, H, 'T07'),
    ('Foreign currency revaluation', 'CD', 'N', 'S', 'None (no revaluation '
        'code in modules)', 'Period-end revaluation with reversal',
        'Custom revaluation wizard', 6, H, ''),
    ('Multi-currency bank reconciliation', 'C', 'P', 'S', 'Statement in '
        'journal currency', '-', 'Use standard', 0, MED, ''),
    ('Historical exchange-rate records', 'C', 'D', 'R', 'Rates table '
        'by date', 'Rates editable by admins, no history (T08c)', 'CM-09',
        2, H, 'T08, T08c'),
    ('Clear reporting of transaction currency, base currency and '
        'conversion rates', 'CF', 'P', 'S', 'Amounts in both currencies on '
        'lines', 'Rate used not stored explicitly', 'CM-07 FX report', 2,
        MED, ''),
    ('Preserve original currency and rate; never overwrite historical rates '
        'when new rates are entered', 'CF', 'D', 'R', 'Posted amounts '
        'immutable (T08); new rates are new rows', 'Admin can edit old rate '
        '(T08c)', 'CM-09 rate immutability', 2, H, 'T08, T08c'),
        ):
    R(s, text, M, 'currency, account', cls, cur, ver, ex, mi, so, pd, pr, t,
        'CM-09')

# ---------------------------------------------------------------- 5.9
s = '5.9'
for text in ('Employee payroll records', 'Monthly salary processing',
        'Allowances and benefits', 'Statutory deductions and applicable tax '
        'calculations', 'Pension or other statutory contribution fields',
        'Payroll approval and payment schedules',
        'Payroll journals automatically posted to the General Ledger',
        'Staff cost allocation by project, donor, department and location',
        'Salary advances and deductions', 'Payroll reports and payslips',
        'Confidential access restrictions'):
    alloc = 'allocation' in text
    R(s, text, P, 'company (employees only)', 'CD', 'W' if (alloc or 'journal'
            in text) else 'N', 'R' if alloc else 'S',
        'Employees; manual payroll journal with analytic split (workaround)'
        if alloc or 'journal' in text else 'Employee records only',
        'No payroll engine in Tryton (verified: no module, forum only)',
        'CM-06 or integrate external payroll (TP) posting a summarised '
        'journal', 6, MED, 'demo' if alloc else '', 'CM-06')
R(s, 'State whether payroll is included, an add-on or third-party', M,
    '-', 'SV', 'X', 'X', '-', 'Commercial decision', 'Declare: not standard; '
    'custom module or third-party integration', 0, H, '')

# ---------------------------------------------------------------- 5.10
s = '5.10'
for text, cls, cur, ver, ex, mi, so, pd, t in (
    ('Asset registration and unique asset identification', 'C', 'D', 'R',
        'Asset number sequence', '-', 'Use standard', 0, 'T19'),
    ('Asset category and classification', 'C', 'D', 'S', 'Product '
        'categories with asset accounts', '-', 'Use standard', 0, ''),
    ('Purchase date and acquisition cost', 'C', 'D', 'R', 'From supplier '
        'invoice line', '-', 'Use standard', 0, 'T19'),
    ('Funding source and donor attribution', 'CF', 'D', 'R', 'Analytic '
        'dimensions inherited from invoice', 'Dedicated donor field & '
        'reporting', 'CM-10', 1, 'T19'),
    ('Asset location and assigned custodian', 'CD', 'N', 'S', '-', 'Fields '
        '+ history', 'CM-10', 3, ''),
    ('Serial number and other identification details', 'CD', 'N', 'S', '-',
        'Fields', 'CM-10', 1, ''),
    ('Useful life and residual value', 'C', 'D', 'R', 'Start/end dates, '
        'residual value', '-', 'Use standard', 0, 'T19'),
    ('Configurable depreciation methods incl. straight-line and reducing '
        'balance', 'CD', 'P', 'S', 'Linear only (verified)', 'Reducing '
        'balance', 'CM-10', 4, 'T19'),
    ('Automated depreciation calculations and posting', 'C', 'D', 'R',
        'Create-moves wizard / cron', '-', 'Use standard', 0, 'T19'),
    ('Accumulated depreciation and net book value', 'C', 'D', 'R',
        'Per line', 'Requires chart fix ISS-03', 'Configure', 0, 'T19'),
    ('Asset transfer and disposal', 'CF', 'P', 'S', 'Disposal via close/'
        'sale', 'Inter-location/project transfer', 'CM-10', 3, ''),
    ('Impairment and revaluation records', 'CF', 'P', 'S', 'Update wizard '
        '(value revision)', 'Impairment classification', 'CM-10', 2, ''),
    ('Asset movement and maintenance history', 'CD', 'N', 'S', '-',
        'History tables', 'CM-10', 3, ''),
    ('Physical verification records', 'CD', 'N', 'S', '-', 'Verification '
        'campaigns', 'CM-10', 3, ''),
    ('Fixed asset schedules and depreciation reports', 'C', 'P', 'S',
        'Depreciation table report', 'Register schedule (opening, '
        'additions, disposals, closing)', 'CM-07', 2, ''),
    ('Complete audit trail of additions, transfers, adjustments and '
        'disposals', 'CF', 'P', 'S', 'ir.model.log + revisions', 'Value '
        'history', 'CM-09', 1, ''),
        ):
    R(s, text, M, 'account_asset, analytic_invoice', cls, cur, ver, ex, mi,
        so, pd, MED if cls == 'CD' else H, t, 'CM-10')

# ---------------------------------------------------------------- 5.11
s = '5.11'
for text in ('Staff advances and operational advances',
        'Travel and field activity advances', 'Supplier advances',
        'Advance approval and disbursement',
        'Advance ageing and outstanding balances',
        'Liquidation and retirement of advances',
        'Uploading supporting documents and receipts',
        'Review and approval of liquidation submissions',
        'Automatic clearing or adjustment of approved advances',
        'Alerts for overdue liquidations',
        'Reporting of outstanding advances by employee, project, location '
        'and age'):
    if text == 'Supplier advances':
        R(s, text, M, 'account_deposit', 'CF', 'N', 'S', 'Supplier deposits',
            '-', 'Configure', 1, MED, '', '')
        continue
    if 'Uploading' in text:
        R(s, text, M, 'ir.attachment', 'C', 'D', 'R', 'Attachment on LIQ-001',
            'Locking', 'CM-09', 0, H, 'T15', 'CM-05')
        continue
    R(s, text, M, 'account (party receivable)', 'CD',
        'W' if 'Liquidation' in text or 'Staff' in text else 'N',
        'R' if 'Liquidation' in text else 'S',
        'Staff advance account + journal entries (ADV-001/LIQ-001) '
        'workaround; aged balance by party', 'Advance document, workflow, '
        'clearing, alerts, reports', 'CM-05', 3, H, 'demo', 'CM-05')

# ---------------------------------------------------------------- 5.12
s = '5.12'
for text, cls, cur, ver, ex, mi, so, pd, t, dep in (
    ('Report: Trial Balance', 'C', 'D', 'R', 'Standard', '-', '-', 0,
        'T10', ''),
    ('Report: General Ledger', 'C', 'D', 'R', 'Standard', '-', '-', 0,
        'T10', ''),
    ('Report: Cashbook', 'CF', 'P', 'S', 'GL filtered to cash account',
        'Cashbook layout', 'CM-07', 2, '', 'CM-07'),
    ('Report: Bank Reconciliation', 'CD', 'P', 'S', 'Statement report',
        'Reconciliation statement', 'CM-07', 2, '', 'CM-07'),
    ('Report: Statement of Financial Position', 'CF', 'D', 'S', 'Account '
        'type report', 'NGO layout', 'Configure', 1, 'T09', ''),
    ('Report: Statement of Financial Performance', 'CF', 'D', 'S',
        'Account type report', 'Fund columns', 'CM-07', 2, 'T09', 'CM-07'),
    ('Report: Cash Flow Statement', 'CD', 'N', 'S', '-', 'Report', 'CM-07',
        0, '', 'CM-07'),
    ('Report: Budget versus Actual', 'CF', 'D', 'R', 'Budget views', 'Print '
        'layout', 'CM-07', 1, 'T11', 'CM-07'),
    ('Report: Project and donor expenditure reports', 'CF', 'P', 'R',
        'Analytic balances', 'Donor formats', 'CM-07', 0, 'T11', 'CM-07'),
    ('Report: Grant utilization reports', 'CD', 'P', 'R', 'Budget %',
        'Grant-level report', 'CM-07', 2, 'T11', 'CM-07'),
    ('Report: Accounts Payable and Receivable', 'C', 'D', 'S', 'Aged balance '
        '/ party GL', '-', '-', 0, '', ''),
    ('Report: Supplier ageing', 'C', 'D', 'S', 'Aged balance', '-', '-', 0,
        '', ''),
    ('Report: Outstanding advances and liquidations', 'CD', 'W', 'S',
        'Party balance on advance account', 'Report', 'CM-05', 1, '',
        'CM-05'),
    ('Report: Fixed Asset Register', 'CF', 'P', 'S', 'Asset list export',
        'Register layout', 'CM-07', 1, '', 'CM-10'),
    ('Report: Depreciation Schedule', 'C', 'D', 'S', 'Depreciation table',
        '-', '-', 0, 'T19', ''),
    ('Report: Payroll reports', 'CD', 'N', 'S', '-', 'Payroll', 'CM-06', 0,
        '', 'CM-06'),
    ('Report: Foreign Exchange Gain/Loss', 'CF', 'P', 'R', 'FX account GL',
        'Unrealised part', 'CM-07', 1, 'T07', 'CM-07'),
    ('Report: Restricted and unrestricted fund reports', 'CD', 'P', 'S',
        'FND dimension + net asset accounts', 'Fund statement', 'CM-02', 2,
        '', 'CM-02'),
    ('Report: Consolidated organizational financial reports', 'C', 'D', 'R',
        'Single GL; account_consolidation for multi-company', '-', '-', 0,
        'T09', ''),
    ('Export to Excel, PDF and other common formats', 'CF', 'P', 'R',
        'PDF via LibreOffice; CSV export of any list; ODT', 'XLSX from '
        'financial reports (text templates)', 'CM-07 .fods templates', 4,
        'T10', 'CM-07'),
        ):
    R(s, text, M, 'account, account_budget, analytic', cls, cur, ver, ex,
        mi, so, pd, H, t, dep)
R(s, 'Dashboards: budget utilization, expenditure trends, cash position, '
    'outstanding advances, grant balances, KPIs', P, 'dashboard', 'CD', 'N',
    'S', 'Dashboard module (user-assembled actions, graphs)', 'Designed KPI '
    'boards', 'CM-08', 8, MED, '', 'CM-08')

# ---------------------------------------------------------------- 5.13
s = '5.13'
for doc in ('Payment vouchers', 'Receipts and invoices', 'Purchase orders',
        'Contracts and agreements', 'Bank statements', 'Delivery notes',
        'Approval documents', 'Payroll schedules',
        'Travel and activity liquidation documents',
        'Donor approvals and budget revisions',
        'Other relevant financial evidence'):
    R(s, f'Upload/attach/view/retrieve: {doc}', M, 'ir.attachment', 'C', 'D',
        'R', 'Attachments on any record (4 in demo + T15)',
        'No document types/metadata; deletable after posting (T15b)',
        'CM-09 evidence locking & types', 1, H, 'T15, T15b', 'CM-09')
R(s, 'Every financial transaction can carry supporting documentation', M,
    'ir.attachment', 'C', 'D', 'R', 'Generic', '-', '-', 0, H, 'T15')
R(s, 'Documents linked to transaction, grant, project or record and '
    'retrievable for audit', M, 'ir.attachment', 'CF', 'D', 'R', 'Linked '
    'to resource; access follows resource', 'Retention lock', 'CM-09', 2,
    H, 'T15, T15b', 'CM-09')
R(s, 'Common formats: PDF, Excel, Word, images', P, 'ir.attachment', 'C',
    'D', 'R', 'Any binary; filestore on disk', 'Type/size validation, AV '
    'scan', 'Proxy limits + ClamAV (TP)', 2, MED, 'T15')

# ---------------------------------------------------------------- 5.14
s = '5.14'
for text, cls, cur, ver, ex, mi, so, pd, t in (
    ('Role-based access control', 'C', 'D', 'R', 'Groups, user_role, '
        'model/field/record rules', '-', '-', 0, 'T13'),
    ('User-specific permissions', 'C', 'D', 'R', 'Per-user groups/rules',
        '-', '-', 0, 'T13'),
    ('Segregation of duties', 'CD', 'P', 'R', 'Distinct users per rule',
        'Creator may approve; combined roles complete chain (T14b/c)',
        'CM-04', 8, 'T14b, T14c'),
    ('Maker-checker-authorizer workflows', 'CF', 'P', 'R', 'Button rules '
        '(number of users, group, condition)', 'Explicit stages + reasons',
        'CM-04', 6, 'T01, T14'),
    ('Configurable transaction approval limits', 'CF', 'D', 'R', 'PYSON '
        'conditions on amount (invoice currency)', 'Company-currency '
        'limits', 'CM-04', 2, 'T14'),
    ('Multi-level approval structures', 'CF', 'D', 'R', 'Several rules per '
        'button (FM + ED)', '-', '-', 0, 'T14'),
    ('Approval delegation with documented authorization', 'CF', 'P', 'S',
        'user_role with from/to dates', 'Delegation record with authoriser '
        '& reason', 'CM-04', 3, ''),
    ('Prevention of unauthorized posting and payment approval', 'CF', 'D',
        'R', 'Group-restricted buttons; payment approval group',
        'Reversal bypass (T04b)', 'CM-04', 2, 'T13, T04b'),
    ('Restricted access to sensitive payroll and banking information', 'CF',
        'P', 'S', 'Field/record rules possible', 'Payroll n/a', 'Config + '
        'CM-06', 2, ''),
    ('Period-locking and controlled reopening', 'C', 'D', 'R', 'Close/'
        'reopen/lock', 'Reason log', 'CM-09', 1, 'T17'),
    ('Controlled journal adjustments and reversals', 'CF', 'P', 'R',
        'Posted moves immutable; reversal wizard', 'Reversal approval',
        'CM-04', 2, 'T03, T04b'),
    ('Audit logs showing user activity and changes', 'CF', 'P', 'R',
        'ir.model.log (user, time, event, fields)', 'Old/new values; '
        'login/report activity', 'CM-09', 6, 'T18'),
    ('Time and date stamps for approvals and transactions', 'C', 'D', 'R',
        'create/write dates, logs, clicks', '-', '-', 0, 'T18'),
    ('Prevention or flagging of duplicate payments and invoices', 'C', 'D',
        'R', 'Similar invoice & overpay warnings', 'Hard block option',
        'CM-04', 1, 'T16'),
    ('Automatic recording of transaction amendments', 'CF', 'P', 'S',
        'ir.model.log (user, time, field names); purchase amendments '
        'versioned; _history on party/address/payment-term data; posted '
        'moves immutable', 'Old/new values for invoices, moves, master '
        'data', 'CM-09', 4,
        ''),
    ('No user can initiate, approve and finally authorize the same '
        'transaction where SoD prohibits it', 'CD', 'N', 'R', '-',
        'Confirmed gap T14b/T14c', 'CM-04', 0, 'T14b, T14c'),
    ('Retain original record and amendment history; no unauthorized '
        'deletion or silent alteration of posted transactions', 'CF', 'P',
        'R', 'Posted moves cannot change/delete (T03)', 'Attachments '
        'deletable (T15b); value history', 'CM-09', 0, 'T03, T15b'),
        ):
    R(s, text, M, 'res, ir, user_role, account', cls, cur, ver, ex, mi, so,
        pd, H, t, 'CM-04')

# ---------------------------------------------------------------- 5.15
s = '5.15'
for text in ('IFRS where applicable to E-CASS reporting framework',
        'Relevant International Accounting Standards (IAS)',
        'Double-entry bookkeeping and accrual accounting principles',
        'Fund accounting and restricted grant accounting practices',
        'Internal control and audit principles',
        'Generally accepted NGO / donor-funded financial practices',
        'South Sudan statutory accounting, tax and reporting requirements',
        'Consistency with ACCA/CPA professional practice'):
    double = 'Double-entry' in text
    R(s, text, M, 'account (+ custom)', 'C' if double else 'CD',
        'D' if double else 'P', 'R' if double else 'U',
        'Software supports the mechanics' if not double else 'Verified',
        '-' if double else 'Requires accountant validation; fund accounting '
        'needs CM-02; SS statutory rules unverified',
        'Validation by ACCA/CPA and SS tax adviser', 0 if double else 3,
        H, 'T02, T09' if double else '', 'CM-02')
R(s, 'Identify limitations; do not claim software guarantees compliance',
    M, '-', 'SV', 'X', 'X', '-', '-', 'Disclose in proposal (doc 20)', 0, H,
    '')

# ---------------------------------------------------------------- 5.16
s = '5.16'
for text, cls, cur, ver, ex, mi, so, pd, t in (
    ('Configurable user accounts', 'C', 'D', 'R', '7 users in demo', '-',
        '-', 0, 'T21'),
    ('Role-based access permissions', 'C', 'D', 'R', 'Groups/roles', '-',
        '-', 0, 'T13'),
    ('Multiple organizational departments', 'CF', 'D', 'R', 'DEP dimension',
        'Department-based record rules', 'Config', 2, 'T11'),
    ('Multiple field offices', 'CF', 'D', 'R', 'LOC dimension; or '
        'multi-company', 'Office-scoped access', 'Config', 2, 'T11'),
    ('Multiple projects and donors', 'CF', 'D', 'R', 'PRJ/DON dimensions',
        '-', '-', 0, 'T11'),
    ('Centralized management oversight', 'C', 'D', 'S', 'Single database',
        '-', '-', 0, ''),
    ('Restricted access based on user responsibilities', 'CF', 'P', 'R',
        'Groups + record rules', 'Rules per office/project', 'Config', 3,
        'T13'),
    ('Simultaneous access by authorized users', 'C', 'D', 'S', 'Multi-'
        'user WSGI + PostgreSQL MVCC; concurrency not load-tested', 'Load '
        'test', 'Load test in staging', 2, ''),
    ('User activity monitoring', 'CD', 'P', 'S', 'ir.model.log, login '
        'attempts table', 'Activity reports/alerts', 'CM-09', 3, 'T18'),
    ('User account suspension and deactivation', 'C', 'D', 'R', 'Active '
        'flag blocks login', '-', '-', 0, 'T21'),
    ('Scalable user licensing', 'C', 'X', 'S', 'GPL: no per-user licence '
        'fee', '-', '-', 0, ''),
        ):
    R(s, text, M, 'res, user_role, company', cls, cur, ver, ex, mi, so, pd,
        H, t, '')
R(s, 'State number of users included and cost of additional users', M, '-',
    'SV', 'X', 'X', '-', '-', 'Commercial: unlimited users (no licence fee)',
    0, H, '')

# ---------------------------------------------------------------- 6
s = '6'
R(s, 'Genuinely online cloud-based; no E-CASS physical server', M,
    'deployment', 'SV', 'N', 'X', 'Runs as web app; local only now',
    'Cloud hosting', 'Doc 13 architecture', 10, H, '')
s = '6.1'
for text, cls, pr in (
    ('Secure cloud hosting through reputable provider', 'TP', H),
    ('High system availability and service continuity', 'TP', H),
    ('Access through modern web browsers', 'C', H),
    ('Responsive interface for desktop, laptop and tablet', 'C', MED),
    ('Secure remote access for authorized users', 'CF', H),
    ('Scalable hosting capacity', 'TP', MED),
    ('Documented hosting architecture and infrastructure', 'SV', H)):
    browser = 'browser' in text
    R(s, text, M, 'sao / infrastructure', cls, 'D' if browser else 'N',
        'R' if browser else ('U' if 'tablet' not in text else 'U'),
        'Sao web client verified on localhost' if browser else
        'Bootstrap-based responsive Sao (not tested on tablet)'
        if 'tablet' in text else '-', '-' if browser else 'Cloud setup',
        'See doc 13', 0 if browser else 3, pr, '', '')
s = '6.2'
for text, cls, cur, ver, ex, mi, so, pd, t in (
    ('Encrypted communication using HTTPS/TLS', 'TP', 'N', 'S', 'Server '
        'supports TLS/proxy (num_proxies)', 'Reverse proxy + certificates',
        'Caddy/Nginx + Let\'s Encrypt', 1, ''),
    ('Encryption of sensitive data at rest', 'TP', 'N', 'U', '-', 'Disk/DB '
        'encryption; filestore', 'Encrypted volumes + encrypted backups', 2,
        ''),
    ('Multi-factor authentication (MFA)', 'CF', 'P', 'S', 'password+sms '
        '(authentication_sms, needs SMS gateway)', 'TOTP/app MFA',
        'Configure SMS (TP) or CM-11 TOTP', 5, ''),
    ('Strong password policies', 'CF', 'D', 'R', 'Min length, forbidden '
        'list, not = login/email', 'Complexity, expiry, history',
        'CM-11', 2, 'T21'),
    ('Role-based access controls', 'C', 'D', 'R', 'Groups', '-', '-', 0,
        'T13'),
    ('Session management and automatic logout', 'C', 'D', 'R', 'Idle '
        'timeout + max_age configured', 'Tokens stored plaintext (SEC-05)',
        'CM-11 hash tokens', 2, 'T20'),
    ('Secure account recovery', 'CF', 'N', 'S', 'Reset password by email '
        '(timeout 24h)', 'SMTP setup', 'Configure SMTP', 1, ''),
    ('Monitoring of suspicious login activity', 'CD', 'P', 'R', 'Rate '
        'limit 429 after 5 failures (T20); attempts table', 'Alerts/'
        'reporting', 'CM-11 + log monitoring', 3, 'T20'),
    ('Protection against unauthorized access', 'C', 'D', 'R', 'Server-side '
        'access checks; injection probes refused', 'Security headers at '
        'proxy', 'Proxy headers', 1, 'T13, T22'),
    ('Documented incident response procedures', 'SV', 'N', 'X', '-',
        'Procedure', 'Doc 12 outline', 2, ''),
        ):
    R(s, text, M, 'trytond / infrastructure', cls, cur, ver, ex, mi, so, pd,
        H, t, 'CM-11')
s = '6.3'
for text, cls, cur, ver in (
    ('Automated regular data backups', 'TP', 'N', 'U'),
    ('Secure backup storage', 'TP', 'N', 'U'),
    ('Backup retention policy', 'SV', 'N', 'X'),
    ('Documented restoration procedures', 'SV', 'P', 'R'),
    ('Disaster recovery arrangements', 'TP', 'N', 'U'),
    ('Defined Recovery Point Objective (RPO)', 'SV', 'N', 'X'),
    ('Defined Recovery Time Objective (RTO)', 'SV', 'N', 'X'),
    ('Evidence of backup restoration testing', 'SV', 'P', 'R'),
    ('Business continuity for hosting/system failure', 'TP', 'N', 'U')):
    R(s, text, M, 'PostgreSQL / infrastructure', cls, cur, ver,
        'pg_dump/pg_restore round-trip verified locally (T23)' if ver == 'R'
        else '-', 'Production backup service', 'Doc 13 backup design', 1, H,
        'T23' if ver == 'R' else '', '')
s = '6.4'
for text, cls, cur, ver in (
    ('Vendor does not claim ownership of E-CASS data', 'SV', 'X', 'X'),
    ('Vendor does not use data for unrelated purposes', 'SV', 'X', 'X'),
    ('No disclosure to unauthorized third parties', 'SV', 'X', 'X'),
    ('Complete data export facilities', 'C', 'D', 'R'),
    ('Data in commonly usable formats', 'C', 'D', 'R'),
    ('Support data migration when contract ends', 'SV', 'X', 'X'),
    ('Reasonable transition assistance', 'SV', 'X', 'X'),
    ('Secure deletion or return of data after termination', 'SV', 'X', 'X'),
    ('Disclose hosting locations, third parties, cross-border transfers',
        'SV', 'X', 'X')):
    R(s, text, M, 'PostgreSQL, CSV export' if cls == 'C' else '-', cls, cur,
        ver, 'Full SQL dump (open format) + CSV export; GPL source'
        if cls == 'C' else 'Contractual', '-', 'Contract clause / proposal',
        0, H, 'T23' if cls == 'C' else '', '')

# ---------------------------------------------------------------- 7-19
SERVICE = [
    ('4', 'Vendor must distinguish standard/configurable/custom/third-party '
        'and disclose all costs', M),
    ('7', 'Initial needs assessment and requirements confirmation', M),
    ('7', 'Review of existing accounting structure', M),
    ('7', 'Configuration of the Chart of Accounts', M),
    ('7', 'Setup of projects, donors, departments and cost centers', M),
    ('7', 'Configuration of budgets and reporting dimensions', M),
    ('7', 'Setup of users, roles and approval workflows', M),
    ('7', 'Migration of opening balances and relevant historical data', M),
    ('7', 'System testing and financial validation', M),
    ('7', 'User Acceptance Testing (UAT)', M),
    ('7', 'Correction of configuration or functional defects', M),
    ('7', 'Formal commissioning and system handover', M),
    ('7', 'Training and post-deployment support', M),
    ('7', 'Implementation plan: activities, personnel, milestones, '
        'dependencies, dates', M),
    ('8', 'Training: finance & accounting personnel', M),
    ('8', 'Training: finance management and supervisors', M),
    ('8', 'Training: budget holders and project managers', M),
    ('8', 'Training: authorized approving officers', M),
    ('8', 'Training: system administrators', M),
    ('8', 'Training: senior management and designated users', M),
    ('8', 'Training covers actual workflows (posting, budget, recon, donor '
        'reports, advances, assets, payroll, statements)', M),
    ('8', 'Training materials', M), ('8', 'User manuals', M),
    ('8', 'System administration manuals', M),
    ('8', 'Practical exercises and demonstrations', M),
    ('8', 'Training attendance records', M),
    ('8', 'Post-training user support', M),
    ('8', 'Training recordings / learning resources where available', P),
    ('8', 'State number of training sessions and participants', M),
    ('9', 'Support channels', M), ('9', 'Support hours and time zone', M),
    ('9', 'Emergency support arrangements', M),
    ('9', 'Software maintenance and updates', M),
    ('9', 'Bug fixing and security patches', M),
    ('9', 'User assistance and troubleshooting', M),
    ('9', 'System uptime commitment', M),
    ('9', 'Incident escalation procedures', M),
    ('9', 'Service availability reporting', M),
    ('9', 'Data recovery support', M),
    ('9', 'SLA with response and resolution targets (Critical 1h, High 4 '
        'wh, Medium 1 wd, Low 2 wd)', M),
    ('9', 'State whether updates/upgrades/patches/support included', M),
    ('10', 'Legal registration and authority to conduct business', M),
    ('10', 'Ownership of or authorized commercial rights to supply software',
        M),
    ('10', 'Proven experience supplying financial/accounting software', M),
    ('10', 'Experience implementing cloud-based financial systems', M),
    ('10', 'Qualified technical implementation personnel', M),
    ('10', 'Capacity for training and ongoing support', M),
    ('10', 'Successful deployments for comparable organizations', M),
    ('10', 'Adequate financial and operational capacity', M),
    ('10', 'References from previous clients', M),
    ('10', 'Commitment to confidentiality, security and data protection', M),
    ('10', 'Experience with NGOs / donor-funded / multi-currency', P),
    ('10', 'Non-owner vendor: evidence of reseller/implementation/licensing '
        'rights', M),
    ('11', 'Company documentation (profile, incorporation, licence, tax, '
        'rights evidence, personnel, 3 references)', M),
    ('11', 'Technical proposal (all listed sections)', M),
    ('11', 'Requirement-by-requirement compliance matrix', M),
    ('11', 'Disclose any deviation from specifications', M),
    ('11', 'Itemized commercial quotation in USD incl. taxes, recurring and '
        'one-off costs', M),
    ('11', 'Total initial contract cost and recurring annual cost', M),
    ('11', 'Payment milestones linked to verifiable deliverables', M),
    ('12', 'Live demo: project and donor budget creation', M),
    ('12', 'Live demo: record a financial transaction', M),
    ('12', 'Live demo: accounting codes and project dimensions', M),
    ('12', 'Live demo: transaction review and approval', M),
    ('12', 'Live demo: posting to GL', M),
    ('12', 'Live demo: budget utilization and variance reporting', M),
    ('12', 'Live demo: bank reconciliation', M),
    ('12', 'Live demo: multi-currency transaction', M),
    ('12', 'Live demo: staff advance and liquidation', M),
    ('12', 'Live demo: fixed asset registration and depreciation', M),
    ('12', 'Live demo: trial balance and financial statements', M),
    ('12', 'Live demo: donor-specific financial report', M),
    ('12', 'Live demo: supporting documents and audit history', M),
    ('12', 'Live demo: user permissions and SoD controls', M),
    ('13', 'Minimum technical threshold (70%) before commercial evaluation',
        M),
    ('14', 'Licensing/subscription terms: duration, renewal, users, '
        'hosting limits, modules, support, price adjustment, termination, '
        'post-termination rights', M),
    ('15', 'Milestone-based payment schedule (20/30/30/20 indicative)', M),
    ('16', 'Confidentiality and data protection undertakings', M),
    ('16', 'Disclose security limitations, service dependencies and '
        'sub-processors before award', M),
    ('17', 'Submission formalities (letterhead, reference, signed, matrix, '
        'validity, representative, timeline) by 31 Dec 2026', M),
    ('19', 'Conflict-of-interest disclosure; anti-fraud compliance', M),
    ('20', 'Clarifications in writing by 20 Dec 2026', M),
]
DEMO_MAP = {
    'project and donor budget creation': ('D', 'R', 'T11'),
    'record a financial transaction': ('D', 'R', 'T05'),
    'accounting codes and project dimensions': ('D', 'R', 'T11'),
    'transaction review and approval': ('P', 'R', 'T01, T14'),
    'posting to GL': ('D', 'R', 'T01'),
    'budget utilization and variance reporting': ('D', 'R', 'T11'),
    'bank reconciliation': ('D', 'R', 'T06'),
    'multi-currency transaction': ('D', 'R', 'T07'),
    'staff advance and liquidation': ('W', 'R', 'demo'),
    'fixed asset registration and depreciation': ('D', 'R', 'T19'),
    'trial balance and financial statements': ('D', 'R', 'T09, T10'),
    'donor-specific financial report': ('N', 'S', ''),
    'supporting documents and audit history': ('D', 'R', 'T15, T18'),
    'user permissions and SoD controls': ('P', 'R', 'T13, T14'),
}
for sec, text, mand in SERVICE:
    if sec == '12':
        key = text.split(': ', 1)[1]
        cur, ver, t = DEMO_MAP[key]
        R(sec, text, mand, 'demo environment', 'SV', cur, ver,
            'Can be shown in ecass_demo' if cur in 'DP' else
            ('Workaround only' if cur == 'W' else 'Not available'),
            '-' if cur == 'D' else 'See related functional rows',
            'Rehearse demo script (doc 06)', 0, H, t, '')
    else:
        R(sec, text, mand, '-', 'SV', 'X', 'X', 'Vendor/commercial matter - '
            'cannot be established from source code', 'Vendor evidence',
            'See docs 15, 18, 19', 0, H if mand == M else MED, '', '')
