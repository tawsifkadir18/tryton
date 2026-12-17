#!/usr/bin/env python3
"""Generate 16_EFFORT_AND_COST_ESTIMATION.xlsx (live formulas)."""
import os

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

DOCS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HDR = PatternFill('solid', fgColor='1F3864')
INP = PatternFill('solid', fgColor='FFF2CC')
WRAP = Alignment(wrap_text=True, vertical='top')

# (code, name, optimistic, realistic, conservative, phase, rfq sections)
CUSTOM = [
    ('CM-01', 'ecass_grant: donors, grant agreements, ceilings, tranches, '
        'eligibility, closure, mandatory dimension checks', 22, 30, 45, 'P3',
        '5.2, 5.3, 5.6'),
    ('CM-02', 'ecass_fund: restricted/unrestricted funds, releases from '
        'restriction, net-asset statement', 12, 18, 28, 'P3', '5.1, 5.6, '
        '5.15'),
    ('CM-03', 'ecass_budget_control: versions/revisions/transfers, '
        'commitments (PO), hard/soft checks with override log, alerts',
        25, 35, 50, 'P4', '5.4, 5.3'),
    ('CM-04', 'ecass_approval: maker-checker-authoriser stages, creator != '
        'approver, company-currency limits, delegation, reversal approval',
        18, 25, 38, 'P4', '5.1, 5.14'),
    ('CM-09', 'ecass_audit: value history, evidence locking, rate history, '
        'reopen reasons, activity reports', 12, 18, 28, 'P4', '5.8, 5.13, '
        '5.14'),
    ('CM-05', 'ecass_advance: advances, liquidations, clearing, ageing, '
        'overdue alerts', 14, 20, 30, 'P5', '5.11, 5.7'),
    ('CM-13', 'ecass_ap_ext: WHT at payment, payment vouchers, AP '
        'statements', 7, 10, 16, 'P5', '5.5'),
    ('CM-12', 'ecass_treasury: transfers, petty-cash imprest, cash '
        'position & forecast', 10, 15, 22, 'P5', '5.4, 5.7'),
    ('CM-10', 'ecass_asset_ext: custodian, location, serial, donor, '
        'transfers, verification, reducing balance', 8, 12, 18, 'P5',
        '5.10'),
    ('CM-06', 'ecass_payroll: payroll runs, components, statutory '
        'deductions, payslips, GL posting (alt.: integrate external '
        'payroll, ~15 pd)', 30, 45, 70, 'P5', '5.9'),
    ('CM-07', 'ecass_reports: cash flow, net assets, donor/grant reports, '
        'BvA by period, FX, cashbook, XLSX templates', 25, 35, 55, 'P6',
        '5.1, 5.3, 5.12'),
    ('CM-08', 'ecass_dashboard: KPI boards', 8, 12, 20, 'P6', '5.12'),
    ('CM-11', 'ecass_security: TOTP MFA, password complexity/expiry, '
        'session token hashing, login alerts', 8, 12, 20, 'P7', '6.2'),
]
OTHER = [
    ('Configuration', 'CoA design & load, account types, journals, banks, '
        'currencies, dimensions, budgets, users/roles/rules', 20, 30, 45,
        'P2'),
    ('Integration', 'Bank statement formats, SMS/e-mail, FX rate feed, '
        'object storage for backups', 8, 14, 25, 'P5'),
    ('Testing', 'Automated tests for custom modules, regression, security '
        'tests, UAT support', 55, 85, 120, 'P10'),
    ('Infrastructure & DevOps', 'Cloud build, TLS proxy, backups, '
        'monitoring, CI/CD, staging, DR test', 15, 25, 40, 'P8'),
    ('Documentation & training', 'User/admin manuals, 6 audiences, '
        'exercises, recordings', 20, 30, 45, 'P11'),
    ('Data migration', 'Opening balances, open items, assets, grants, '
        'validation & sign-off', 12, 20, 35, 'P9'),
    ('Project management & BA', 'Needs assessment, design sign-offs, '
        'governance (~15%)', 50, 75, 110, 'all'),
]
PHASES = [
    ('P1', 'Assessment & local deployment (this work)', 'Done locally; '
        'confirm with E-CASS', 0.5),
    ('P2', 'Standard module activation & financial configuration', '', 1.0),
    ('P3', 'Grant, donor & fund accounting', 'CM-01, CM-02', 1.5),
    ('P4', 'Budget control, approvals/SoD, audit', 'CM-03, CM-04, CM-09',
        2.0),
    ('P5', 'Advances, AP, treasury, assets, payroll, integrations',
        'CM-05, 13, 12, 10, 06', 2.5),
    ('P6', 'Reports & dashboards', 'CM-07, CM-08', 1.5),
    ('P7', 'Security enhancement', 'CM-11 + hardening', 0.5),
    ('P8', 'Cloud infrastructure', '', 1.0),
    ('P9', 'Data migration & financial validation', '', 1.0),
    ('P10', 'System testing & UAT', '', 1.5),
    ('P11', 'Training, documentation, handover', '', 1.0),
]
RECURRING = [
    ('Cloud VM 8 vCPU / 16-32 GB / 200 GB SSD (primary)', 1440, 2400),
    ('Off-site encrypted backup storage (S3-compatible, 30-90 days)', 120,
        360),
    ('Standby / DR capacity (cold standby VM or snapshot restore)', 300,
        900),
    ('Monitoring, uptime checks, log retention', 0, 600),
    ('Domain, TLS (Let\'s Encrypt = 0), e-mail relay', 50, 300),
    ('SMS gateway for MFA (usage-based, if SMS chosen)', 100, 600),
    ('Maintenance & support retainer (patches, upgrades, SLA) person-days '
        '/ year x day rate', None, None),
]


def hdr(ws, row):
    for c in ws[row]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = HDR
        c.alignment = WRAP


def main():
    wb = Workbook()
    wi = wb.active
    wi.title = 'Inputs'
    inputs = [
        ('Blended day rate - optimistic (USD)', 250),
        ('Blended day rate - realistic (USD)', 320),
        ('Blended day rate - conservative (USD)', 450),
        ('Team FTE delivering in parallel', 4.5),
        ('Working days per month per FTE', 18),
        ('Contingency on realistic (%)', 15),
        ('Annual maintenance person-days (realistic)', 48),
    ]
    wi.append(['Input (edit yellow cells)', 'Value'])
    hdr(wi, 1)
    for k, v in inputs:
        wi.append([k, v])
        wi.cell(wi.max_row, 2).fill = INP
    wi.append([])
    wi.append(['All figures are assumptions for budgeting discussion, not a '
        'quotation. Rates vary strongly by supplier location; replace '
        'with actual rates.'])
    wi.column_dimensions['A'].width = 60
    wi.column_dimensions['B'].width = 14

    we = wb.create_sheet('Effort')
    we.append(['Code', 'Work package', 'Phase', 'RFQ sections',
            'Optimistic pd', 'Realistic pd', 'Conservative pd',
            'Cost optimistic', 'Cost realistic', 'Cost conservative'])
    hdr(we, 1)
    for code, name, o, r, c, ph, sec in CUSTOM:
        we.append([code, name, ph, sec, o, r, c])
    for cat, name, o, r, c, ph in OTHER:
        we.append([cat, name, ph, '', o, r, c])
    last = we.max_row
    for i in range(2, last + 1):
        we.cell(i, 8, f'=E{i}*Inputs!$B$2')
        we.cell(i, 9, f'=F{i}*Inputs!$B$3')
        we.cell(i, 10, f'=G{i}*Inputs!$B$4')
    t = last + 1
    we.cell(t, 2, 'TOTAL').font = Font(bold=True)
    for col in 'EFGHIJ':
        we[f'{col}{t}'] = f'=SUM({col}2:{col}{last})'
        we[f'{col}{t}'].font = Font(bold=True)
    we.cell(t + 1, 2, 'Realistic incl. contingency')
    we[f'F{t + 1}'] = f'=F{t}*(1+Inputs!$B$7/100)'
    we[f'I{t + 1}'] = f'=I{t}*(1+Inputs!$B$7/100)'
    we.cell(t + 2, 2, 'Of which custom development (CM-xx)')
    n_cm = len(CUSTOM) + 1
    for col in 'EFG':
        we[f'{col}{t + 2}'] = f'=SUM({col}2:{col}{n_cm})'
    we.cell(t + 3, 2, 'Calendar months = pd / (FTE x days per month)')
    for col in 'EFG':
        we[f'{col}{t + 3}'] = (f'=ROUND({col}{t}/(Inputs!$B$5*Inputs!$B$6),'
            '1)')
    widths = [11, 70, 7, 14, 12, 12, 13, 14, 14, 16]
    for i, w in enumerate(widths, 1):
        we.column_dimensions[chr(64 + i)].width = w
    for row in we.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    for col in 'HIJ':
        for i in range(2, t + 2):
            we[f'{col}{i}'].number_format = '#,##0'
    we.auto_filter.ref = f'A1:J{last}'
    ch = BarChart()
    ch.type = 'bar'
    ch.title = 'Realistic person-days by work package'
    ch.add_data(Reference(we, min_col=6, min_row=1, max_row=last),
        titles_from_data=True)
    ch.set_categories(Reference(we, min_col=1, min_row=2, max_row=last))
    ch.height, ch.width = 12, 18
    we.add_chart(ch, 'L2')

    wp = wb.create_sheet('Phases')
    wp.append(['Phase', 'Name', 'Custom modules', 'Indicative duration '
            '(months, realistic, overlapping allowed)'])
    hdr(wp, 1)
    for p in PHASES:
        wp.append(list(p))
    wp.column_dimensions['B'].width = 55
    wp.column_dimensions['C'].width = 30
    wp.column_dimensions['D'].width = 30
    wp.append([])
    wp.append(['Phases P3-P7 run partly in parallel with 2 developers; '
        'P8 runs alongside P4-P6. Realistic end-to-end: ~7-8 months.'])

    wr = wb.create_sheet('Recurring (annual)')
    wr.append(['Item', 'Low USD / year', 'High USD / year'])
    hdr(wr, 1)
    for item, lo, hi in RECURRING:
        wr.append([item, lo, hi])
        if lo is None:
            r = wr.max_row
            wr.cell(r, 2, '=Inputs!$B$8*0.75*Inputs!$B$2')
            wr.cell(r, 3, '=Inputs!$B$8*1.25*Inputs!$B$4')
    r = wr.max_row + 1
    wr.cell(r, 1, 'TOTAL annual operating').font = Font(bold=True)
    wr.cell(r, 2, f'=SUM(B2:B{r - 1})')
    wr.cell(r, 3, f'=SUM(C2:C{r - 1})')
    wr.cell(r + 2, 1, 'No software licence fees: Tryton is GPL-3.0-or-later '
        '(per-user cost = 0). Taxes and payment-transfer fees excluded.')
    wr.column_dimensions['A'].width = 75
    wr.column_dimensions['B'].width = 16
    wr.column_dimensions['C'].width = 16

    wa = wb.create_sheet('Assumptions')
    for line in [
        'Baseline: Tryton released LTS 8.0 (not the 8.3 development branch) '
        'with the 55 standard modules activated in the local assessment.',
        'Team: tech lead/architect (Tryton), 2 Python/Tryton developers, '
        '1 QA, part-time DevOps, part-time NGO finance specialist (ACCA/CPA)'
        ' and trainer.',
        'Estimates assume E-CASS provides CoA, donor templates, approval '
        'matrix and payroll rules within agreed turnaround (5 working days).',
        'Payroll realistic figure assumes a generic engine with South Sudan '
        'rules provided and validated by a local tax professional.',
        'Optimistic = no change requests, reuse of community code; '
        'conservative = two donor formats per donor, re-work after UAT, '
        'intermittent connectivity slowing UAT/training in Juba.',
        'Excludes: hardware, internet connectivity at field offices, '
        'travel/accommodation for on-site training, taxes.',
    ]:
        wa.append([line])
    wa.column_dimensions['A'].width = 140
    out = os.path.join(DOCS, '16_EFFORT_AND_COST_ESTIMATION.xlsx')
    wb.save(out)
    o = sum(x[2] for x in CUSTOM) + sum(x[2] for x in OTHER)
    r = sum(x[3] for x in CUSTOM) + sum(x[3] for x in OTHER)
    c = sum(x[4] for x in CUSTOM) + sum(x[4] for x in OTHER)
    cm = [sum(x[i] for x in CUSTOM) for i in (2, 3, 4)]
    print(f'total pd opt/real/cons = {o}/{r}/{c}; custom = {cm}; cost '
        f'{o * 250:,}/{r * 320:,}/{c * 450:,} USD; months '
        f'{o / 81:.1f}/{r / 81:.1f}/{c / 81:.1f}')


if __name__ == '__main__':
    main()
