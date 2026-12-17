#!/usr/bin/env python3
"""Build a FICTIONAL NGO demonstration dataset in a Tryton database.

Organisation: "Nile Basin Resilience Initiative (NBRI) - FICTIONAL DEMO".
Every name, amount and exchange rate below is invented for demonstration.
Nothing here represents E-CASS or any real organisation, donor or supplier.

Only standard Tryton features are used. Where a requirement has no standard
feature, the script either skips it or uses a clearly labelled WORKAROUND
(see the WORKAROUND comments and docs/ecass-assessment/06_*.md).

Usage (server config and DB name are arguments, no secrets in this file):
    python build_ngo_demo.py -c ~/tryton-dev/etc/trytond.conf -d ecass_demo \
        --users-file ~/tryton-dev/etc/demo_users.txt
"""
import argparse
import datetime as dt
import os
import secrets
import sys
from decimal import Decimal as D

from proteus import Model, Wizard
from proteus import config as pconfig

Y = 2026
d = lambda m, day: dt.date(Y, m, day)  # noqa: E731
LOG = []


def log(msg):
    print(msg, flush=True)
    LOG.append(msg)


def one(model, domain):
    res = Model.get(model).find(domain)
    assert len(res) == 1, (model, domain, len(res))
    return res[0]


# --------------------------------------------------------------------------
# 1. Company, currencies, exchange rates
# --------------------------------------------------------------------------
def setup_company(cfg):
    from trytond.modules.company.tests.tools import create_company
    Party = Model.get('party.party')
    Currency = Model.get('currency.currency')
    Company = Model.get('company.company')
    if Company.find([]):
        sys.exit('A company already exists in this database: refusing to '
            'build the demo twice. Restore the clean dump first.')
    usd, = Currency.find([('code', '=', 'USD')])
    party = Party(name='Nile Basin Resilience Initiative (NBRI) - FICTIONAL DEMO')
    party.code = 'NBRI'
    addr = party.addresses[0]
    addr.street = 'Plot 0, Fictional Road, Hai Demo'
    addr.city = 'Juba'
    ss = Model.get('country.country').find([('code', '=', 'SS')])
    if ss:
        addr.country = ss[0]
    party.save()
    create_company(party=party, currency=usd)
    company = Company.find([])[0]
    company.timezone = 'Africa/Juba'
    company.save()
    log(f'Company: {party.name} (functional currency USD, tz Africa/Juba)')
    return company


def setup_rates():
    """USD is the company (functional) currency. Tryton converts
    A->B as amount * rate(B) / rate(A) using the rate valid on the
    transaction date. SSP rates below are FICTIONAL."""
    Currency = Model.get('currency.currency')
    Rate = Model.get('currency.currency.rate')
    usd, = Currency.find([('code', '=', 'USD')])
    rates = {
        'USD': [(d(1, 1), D('1'))],
        'SSP': [(d(1, 1), D('4000')), (d(3, 1), D('4150')),
            (d(5, 1), D('4300')), (d(7, 1), D('4600')),
            (d(9, 1), D('4800')), (d(11, 1), D('5000')),
            (d(12, 1), D('5200'))],
        'EUR': [(d(1, 1), D('0.92')), (d(7, 1), D('0.90'))],
        'KES': [(d(1, 1), D('129')), (d(7, 1), D('130'))],
        }
    for code, values in rates.items():
        cur, = Currency.find([('code', '=', code)])
        for date, rate in values:
            Rate(currency=cur, date=date, rate=rate).save()
    log('Exchange rates (FICTIONAL): SSP per USD '
        + ', '.join(f'{x[0]:%d %b}={x[1]}' for x in rates['SSP']))
    return usd


# --------------------------------------------------------------------------
# 2. Chart of accounts + NGO extensions + fiscal year
# --------------------------------------------------------------------------
def setup_chart(company):
    from trytond.modules.account.tests.tools import create_chart
    from trytond.modules.account_invoice.tests.tools import (
        set_fiscalyear_invoice_sequences)
    from trytond.modules.account.tests.tools import create_fiscalyear
    create_chart(company)
    Account = Model.get('account.account')
    AType = Model.get('account.account.type')
    log('Chart: Universal Chart of Accounts (English) created via wizard')

    def acct(code):
        return one('account.account', [('code', '=', code)])

    def atype(name):
        return one('account.account.type', [('name', '=', name)])

    # --- CONFIGURATION FIX (see 07_EXISTING_ISSUES_AND_FIXES.md, ISS-03):
    # Universal chart types 1.6.x as an income-statement type and 2.2.1 as
    # an income-statement 'Expenses' type. Re-type them on this instance.
    non_current = atype('Non-current Assets')
    acc_dep = AType(name='Accumulated Depreciation (contra-asset)',
        parent=non_current, statement='balance', sequence=95,
        fixed_asset=True, assets=True)
    acc_dep.save()
    to_fix = [acct(c) for c in ('1.6.0', '1.6.1', '1.6.2')]
    for a in to_fix:
        a.type = acc_dep
    Account.save(to_fix)
    liab = atype('Liabilities')
    accrued = AType(name='Accrued Liabilities (incl. payroll)', parent=liab,
        statement='balance', sequence=25)
    accrued.save()
    a = acct('2.2.1')
    a.type = accrued
    a.save()
    log('Fix ISS-03 applied as configuration: 1.6.0-1.6.2 -> balance-sheet '
        'contra-asset type; 2.2.1 -> balance-sheet accrued-liability type')

    # --- Net assets (fund) types for NGO reporting
    equity = atype('Equity / capital')
    t_unres = AType(name='Unrestricted Net Assets', parent=equity,
        statement='balance', sequence=5)
    t_unres.save()
    t_res = AType(name='Restricted (Donor) Net Assets', parent=equity,
        statement='balance', sequence=6)
    t_res.save()
    revenue_t = atype('Revenue')
    t_grant = AType(name='Grant and Donation Income', parent=revenue_t,
        statement='income', revenue=True, sequence=1)
    t_grant.save()
    t_prog = AType(name='Programme Expenditure', parent=atype('Expenses'),
        statement='income', expense=True, sequence=1)
    t_prog.save()
    t_supp = AType(name='Support / Indirect Expenditure',
        parent=atype('Expenses'), statement='income', expense=True,
        sequence=2)
    t_supp.save()

    Currency = Model.get('currency.currency')
    ssp, = Currency.find([('code', '=', 'SSP')])
    cash_t = atype('Cash and Cash Equivalents')
    recv_t = atype('Accounts receivable')
    tax_t = atype('Liabilities and assets for current tax')
    unearned_t = one('account.account.type',
        [('name', 'like', 'Unearned revenue%')])

    def new(code, name, parent, type_, **kw):
        a = Account(code=code, name=name, parent=parent, type=type_, **kw)
        a.save()
        return a

    p_cash = acct('1.1.1')
    new_accts = {
        'bank_usd': new('1.1.1.10', 'Bank - USD Operating (Fictional Bank)',
            p_cash, cash_t, reconcile=False),
        'bank_ssp': new('1.1.1.11', 'Bank - SSP Operating (Fictional Bank)',
            p_cash, cash_t, second_currency=ssp),
        'petty_juba': new('1.1.1.20', 'Petty Cash - Juba HQ (USD)', p_cash,
            cash_t),
        'petty_bor': new('1.1.1.21', 'Petty Cash - Bor Field Office (SSP)',
            p_cash, cash_t, second_currency=ssp),
        'transfer': new('1.1.1.90', 'Cash in Transit / Inter-office Transfers',
            p_cash, cash_t, reconcile=True),
        'staff_adv': new('1.2.3.10', 'Staff Advances (operational & travel)',
            acct('1.2.3'), recv_t, reconcile=True, party_required=True),
        'grant_recv': new('1.2.1.10', 'Grants Receivable (donor pledges)',
            acct('1.2.1'), recv_t, reconcile=True, party_required=True),
        }
    stat = Account(code='2.5', name='Statutory Deductions Payable (NGO)',
        parent=acct('2.2.3').parent.parent)
    stat.save()
    new_accts.update({
        'wht': new('2.5.1', 'Withholding Tax Payable (statutory)',
            stat, tax_t),
        'paye': new('2.5.2', 'PAYE / Personal Income Tax Payable',
            stat, tax_t),
        'pension': new('2.5.3', 'Pension / Social Security Payable',
            stat, tax_t),
        'salaries_payable': new('2.2.1.10', 'Net Salaries Payable',
            acct('2.2.1'), accrued),
        'deferred_grant': new('2.2.2.10', 'Deferred Grant Income (received '
            'in advance)', acct('2.2.2'), unearned_t),
        })
    p_eq = acct('3.2.0').parent
    na = Account(code='3.5', name='Net Assets / Fund Balances (NGO)',
        parent=p_eq)
    na.save()
    new_accts['na_unres'] = new('3.5.1', 'Unrestricted Net Assets', na,
        t_unres)
    new_accts['na_res'] = new('3.5.2', 'Restricted Net Assets (donor)', na,
        t_res)
    p_rev = acct('4.1.1').parent.parent
    gi = Account(code='4.4', name='Grants and Donations (NGO)', parent=p_rev)
    gi.save()
    new_accts['grant_res'] = new('4.4.1', 'Grant Income - Restricted', gi,
        t_grant)
    new_accts['grant_unres'] = new('4.4.2', 'Grant & Donation Income - '
        'Unrestricted', gi, t_grant)
    p_exp = acct('5.1.1').parent.parent
    pe = Account(code='5.3', name='Programme & Support Costs (NGO)',
        parent=p_exp)
    pe.save()
    for code, key, name, t in [
            ('5.3.01', 'exp_salaries', 'Staff Salaries & Benefits', t_prog),
            ('5.3.02', 'exp_travel', 'Travel, Per Diem & Accommodation',
                t_prog),
            ('5.3.03', 'exp_training', 'Community Training & Workshops',
                t_prog),
            ('5.3.04', 'exp_materials', 'Seedlings & Restoration Materials',
                t_prog),
            ('5.3.05', 'exp_rent', 'Office Rent & Utilities', t_supp),
            ('5.3.06', 'exp_fuel', 'Fuel & Vehicle Running Costs', t_prog),
            ('5.3.07', 'exp_bank', 'Bank Charges', t_supp),
            ('5.3.08', 'exp_stationery', 'Office Supplies & Stationery',
                t_supp),
            ('5.3.09', 'exp_depr', 'Depreciation Expense', t_supp),
            ('5.3.10', 'exp_audit', 'Audit & Professional Fees', t_supp),
            ]:
        new_accts[key] = new(code, name, pe, t)
    log(f'NGO accounts added: {len(new_accts)} postable accounts '
        '(banks USD/SSP, petty cash, staff advances, grants receivable, '
        'WHT/PAYE/pension payables, net assets, grant income, programme '
        'and support costs)')

    # Fiscal year 2026, monthly periods
    fy = set_fiscalyear_invoice_sequences(
        create_fiscalyear(company, today=(d(1, 1), d(12, 31))))
    fy.name = 'FY2026'
    fy.save()
    fy.click('create_period')
    log(f'Fiscal year FY2026 with {len(fy.periods)} periods')

    # Currency exchange (realised FX) configuration
    Conf = Model.get('account.configuration')
    conf = Conf(1)
    fx = acct('6.2.1')
    conf.currency_exchange_credit_account = fx
    conf.currency_exchange_debit_account = fx
    Journal = Model.get('account.journal')
    jfx = Journal(name='Currency Exchange', code='FX', type='write-off')
    jfx.save()
    conf.currency_exchange_journal = jfx
    conf.save()
    log('Realised FX gain/loss account 6.2.1 + FX journal configured')
    return fy, new_accts


# --------------------------------------------------------------------------
# 3. Analytic dimensions
# --------------------------------------------------------------------------
def setup_analytic(company):
    AA = Model.get('analytic_account.account')
    dims = {}

    def root(code, name):
        r = AA(type='root', name=name, code=code)
        r.save()
        return r

    def node(r, parent, code, name, type_='normal'):
        a = AA(root=r, parent=parent, code=code, name=name, type=type_)
        a.save()
        return a

    # Project / grant with donor budget lines as children
    prj = root('PRJ', 'Project / Grant & Budget Line')
    gA = node(prj, prj, 'GR-FCF-01', 'Grant FCF-01 Wetland Restoration '
        '(FICTIONAL)', 'view')
    gB = node(prj, prj, 'GR-GHF-02', 'Grant GHF-02 Climate-Smart '
        'Agriculture (FICTIONAL)', 'view')
    core = node(prj, prj, 'CORE', 'Core / Unrestricted', 'view')
    bl = {}
    for g, pre in ((gA, 'A'), (gB, 'B')):
        for k, name in (('1', 'Personnel'), ('2', 'Travel & Transport'),
                ('3', 'Programme Activities'), ('4', 'Equipment'),
                ('5', 'Indirect Cost Recovery (7%)')):
            bl[pre + k] = node(prj, g, f'{g.code}/BL{k}', f'BL{k} {name}')
        bl[pre + 'I'] = node(prj, g, f'{g.code}/INC',
            'Grant income (not a budget line)')
    bl['C1'] = node(prj, core, 'CORE/ADM', 'Core administration')
    dims['PRJ'] = (prj, bl)

    don = root('DON', 'Donor / Funding Source')
    dims['DON'] = (don, {
        'FCF': node(don, don, 'FCF', 'Fictional Climate Fund'),
        'GHF': node(don, don, 'GHF', 'Green Horizons Foundation (FICTIONAL)'),
        'OWN': node(don, don, 'OWN', 'Own / Unrestricted funds'),
        })
    loc = root('LOC', 'Location / Field Office')
    dims['LOC'] = (loc, {
        'JUB': node(loc, loc, 'JUB', 'Juba HQ (Central Equatoria)'),
        'BOR': node(loc, loc, 'BOR', 'Bor Field Office (Jonglei)'),
        'YAM': node(loc, loc, 'YAM', 'Yambio Field Office (W. Equatoria)'),
        })
    dep = root('DEP', 'Department / Cost Centre')
    dims['DEP'] = (dep, {
        'FIN': node(dep, dep, 'FIN', 'Finance & Administration'),
        'PRG': node(dep, dep, 'PRG', 'Programmes'),
        'LOG': node(dep, dep, 'LOG', 'Logistics & Procurement'),
        'EXE': node(dep, dep, 'EXE', 'Executive Office'),
        })
    act = root('ACT', 'Activity / Output')
    o1 = node(act, act, 'OUT1', 'Output 1 - Wetlands restored', 'view')
    o2 = node(act, act, 'OUT2', 'Output 2 - Climate-smart farming', 'view')
    dims['ACT'] = (act, {
        'A11': node(act, o1, 'A1.1', 'A1.1 Community seedling nurseries'),
        'A12': node(act, o1, 'A1.2', 'A1.2 Restoration trainings'),
        'A21': node(act, o2, 'A2.1', 'A2.1 Farmer field schools'),
        'SUP': node(act, act, 'SUP', 'Support costs (non-activity)'),
        })
    cls = root('FND', 'Fund Restriction & Cost Type')
    dims['FND'] = (cls, {
        'RD': node(cls, cls, 'R-DIR', 'Restricted - Direct cost'),
        'RI': node(cls, cls, 'R-IND', 'Restricted - Indirect cost'),
        'UN': node(cls, cls, 'UNR', 'Unrestricted'),
        })
    log('Analytic dimensions (6 roots): PRJ grant+budget line, DON donor, '
        'LOC field office, DEP department/cost centre, ACT activity/output, '
        'FND restricted/unrestricted + direct/indirect')
    return dims


def tag(line_or_entries, dims, prj, don, loc, dep, act, fnd):
    """Set the 6 analytic dimensions on an invoice line's analytic entries."""
    wanted = {
        dims['PRJ'][0].id: dims['PRJ'][1][prj],
        dims['DON'][0].id: dims['DON'][1][don],
        dims['LOC'][0].id: dims['LOC'][1][loc],
        dims['DEP'][0].id: dims['DEP'][1][dep],
        dims['ACT'][0].id: dims['ACT'][1][act],
        dims['FND'][0].id: dims['FND'][1][fnd],
        }
    for entry in line_or_entries:
        entry.account = wanted[entry.root.id]


def analytic_lines(mline, dims, amount, debit, **k):
    """Add analytic lines for a manual journal (move) line."""
    for key, val in (('PRJ', k['prj']), ('DON', k['don']), ('LOC', k['loc']),
            ('DEP', k['dep']), ('ACT', k['act']), ('FND', k['fnd'])):
        al = mline.analytic_lines.new()
        al.account = dims[key][1][val]
        if debit:
            al.debit = amount
        else:
            al.credit = amount


# --------------------------------------------------------------------------
# 4. Parties, employees, users and segregation-of-duties configuration
# --------------------------------------------------------------------------
def setup_parties(company, accts):
    Party = Model.get('party.party')
    Employee = Model.get('company.employee')
    p = {}
    for key, name in [
            ('FCF', 'Fictional Climate Fund (DONOR - FICTIONAL)'),
            ('GHF', 'Green Horizons Foundation (DONOR - FICTIONAL)'),
            ('SUP_STAT', 'Juba Stationery & Supplies Ltd (FICTIONAL)'),
            ('SUP_MOTOR', 'Nile Motors Ltd (FICTIONAL)'),
            ('SUP_SEED', 'Bor Seedlings Cooperative (FICTIONAL)'),
            ('SUP_HOTEL', 'Sunrise Guest House Bor (FICTIONAL)'),
            ('SUP_LAND', 'Hai Demo Properties (landlord, FICTIONAL)'),
            ('SUP_AUDIT', 'Demo & Partners Auditors (FICTIONAL)'),
            ('TAX', 'National Revenue Authority (placeholder party)'),
            ]:
        party = Party(name=name)
        party.save()
        p[key] = party
    # Donors use the grants receivable account
    for k in ('FCF', 'GHF'):
        p[k].account_receivable = accts['grant_recv']
        p[k].save()
    staff = {}
    for key, name, title in [
            ('ED', 'Peter Wani Demo', 'Executive Director'),
            ('FM', 'Amina Lado Demo', 'Finance Manager'),
            ('FO', 'Deng Mabior Demo', 'Finance Officer'),
            ('PM', 'Grace Kiden Demo', 'Programme Manager'),
            ('LO', 'Mary Akech Demo', 'Logistics & Procurement Officer'),
            ('FB', 'Joseph Loku Demo', 'Field Officer - Bor'),
            ]:
        party = Party(name=f'{name} ({title}, FICTIONAL)')
        party.save()
        e = Employee(party=party, company=company)
        e.save()
        staff[key] = e
    log(f'Parties: 2 donors, 6 suppliers, 1 tax authority, '
        f'{len(staff)} employees')
    return p, staff


def setup_users(company, staff, users_file):
    User = Model.get('res.user')
    Group = Model.get('res.group')

    def g(*names):
        return [one('res.group', [('name', '=', n)]) for n in names]

    plan = [
        ('fin.officer', 'FO', 'Finance Officer (maker)',
            ['Accounting', 'Statement', 'Payment', 'Purchase',
                'Purchase Request', 'Account Budget']),
        ('fin.manager', 'FM', 'Finance Manager (checker / poster)',
            ['Accounting', 'Accounting Administration', 'Statement',
                'Payment', 'Payment Approval', 'Account Budget',
                'Analytic Administration', 'Purchase']),
        ('exec.director', 'ED', 'Executive Director (authoriser)',
            ['Accounting', 'Payment Approval',
                'Purchase Requisition Approval', 'Purchase']),
        ('prog.manager', 'PM', 'Programme Manager (budget holder)',
            ['Purchase Requisition', 'Project Administration',
                'Timesheet Administration']),
        ('logistics', 'LO', 'Logistics & Procurement Officer',
            ['Purchase', 'Purchase Request', 'Purchase Requisition',
                'Stock']),
        ('auditor', None, 'Auditor (read-only, no groups)', []),
        ]
    lines = ['# FICTIONAL demo users for ecass_demo (local dev only). '
        'Delete or rotate after the demo.']
    for login, emp, label, groups in plan:
        pw = secrets.token_urlsafe(12)
        u = User(login=login, name=f'{label}')
        u.password = pw
        u.companies.append(Model.get('company.company')(company.id))
        u.company = company
        if emp:
            u.employees.append(Model.get('company.employee')(staff[emp].id))
            u.employee = staff[emp]
        u.groups.extend(g(*groups))
        u.save()
        lines.append(f'{login}\t{pw}\t{label}')
    old = os.umask(0o077)
    try:
        with open(users_file, 'w') as fh:
            fh.write('\n'.join(lines) + '\n')
    finally:
        os.umask(old)
    log(f'Users: {", ".join(p[0] for p in plan)} '
        f'(passwords written to {users_file}, mode 600)')


def setup_controls(company):
    """Segregation of duties via standard ir.model.button.rule (server-side
    enforced in ModelView.button). Amount-based multi-level approval."""
    Button = Model.get('ir.model.button')
    Rule = Model.get('ir.model.button.rule')
    fm_group = one('res.group', [('name', '=', 'Accounting Administration')])
    ed_group = one('res.group', [('name', '=', 'Purchase Requisition Approval')])
    inv_post, = Button.find([('model', '=', 'account.invoice'),
            ('name', '=', 'post')])
    # Any supplier invoice: must be posted by a Finance Manager click
    Rule(button=inv_post, description='SoD: supplier invoice posting needs '
        'Accounting Administration (Finance Manager)', number_user=1,
        group=fm_group, condition='{"__class__": "Equal", "s1": '
        '{"__class__": "Get", "v": {"__class__": "Eval", "v": "self", '
        '"d": {}}, "k": "type", "d": ""}, "s2": "in"}').save()
    # >= 5,000 (invoice currency): also Executive Director
    Rule(button=inv_post, description='Approval limit: invoices >= 5,000 '
        '(invoice currency) also need Executive Director',
        number_user=1, group=ed_group,
        condition='{"__class__": "Greater", "s1": {"__class__": "Get", '
        '"v": {"__class__": "Eval", "v": "self", "d": {}}, '
        '"k": "total_amount", "d": 0}, "s2": 5000, "e": true}').save()
    mv_post, = Button.find([('model', '=', 'account.move'),
            ('name', '=', 'post')])
    Rule(button=mv_post, description='Maker-checker: manual journal entries '
        'need 2 different users', number_user=2).save()
    log('Controls: button rules on account.invoice/post (FM group; ED '
        'group for >= 5,000) and account.move/post (2 distinct users)')


# --------------------------------------------------------------------------
# 5. Journals, payment methods, statement journals
# --------------------------------------------------------------------------
def setup_cash(accts):
    Journal = Model.get('account.journal')
    PM = Model.get('account.invoice.payment.method')
    SJ = Model.get('account.statement.journal')
    Currency = Model.get('currency.currency')
    usd, = Currency.find([('code', '=', 'USD')])
    ssp, = Currency.find([('code', '=', 'SSP')])
    jcash, = Journal.find([('code', '=', 'CASH')])
    out = {}
    for key, name, cur in (('bank_usd', 'Bank USD', usd),
            ('bank_ssp', 'Bank SSP', ssp),
            ('petty_juba', 'Petty Cash Juba', usd),
            ('petty_bor', 'Petty Cash Bor (SSP)', ssp)):
        j = Journal(name=name, code=key.upper()[:10], type='cash')
        j.save()
        pm = PM(name=f'Pay from {name}', journal=j,
            credit_account=accts[key], debit_account=accts[key])
        pm.save()
        js = Journal(name=f'{name} statements', code=('S' + key.upper())[:10],
            type='statement')
        js.save()
        sj = SJ(name=f'Statement - {name}', journal=js, account=accts[key],
            currency=cur, validation='balance')
        sj.save()
        out[key] = (j, pm, sj)
    log('Cash/bank journals, invoice payment methods and statement journals '
        'for Bank USD, Bank SSP, Petty Cash Juba, Petty Cash Bor (SSP)')
    return out


# --------------------------------------------------------------------------
# 6. Products (expense categories) and asset category
# --------------------------------------------------------------------------
def setup_products(accts):
    Cat = Model.get('product.category')
    Tmpl = Model.get('product.template')
    Uom = Model.get('product.uom')
    unit, = Uom.find([('name', '=', 'Unit')])
    prods = {}

    def cat(name, expense, **kw):
        c = Cat(name=name, accounting=True)
        c.account_expense = expense
        c.account_revenue = accts['grant_unres']
        for k, v in kw.items():
            setattr(c, k, v)
        c.save()
        return c

    def prod(key, name, category, type_='service', price=D('0'), **kw):
        t = Tmpl(name=name, default_uom=unit, type=type_, list_price=price,
            account_category=category, purchasable=True)
        for k, v in kw.items():
            setattr(t, k, v)
        t.save()
        prods[key] = t.products[0]

    c_stat = cat('Office supplies', accts['exp_stationery'])
    c_seed = cat('Restoration materials', accts['exp_materials'])
    c_trav = cat('Travel & accommodation', accts['exp_travel'])
    c_train = cat('Training & workshops', accts['exp_training'])
    c_rent = cat('Rent & utilities', accts['exp_rent'])
    c_fuel = cat('Fuel & vehicle running', accts['exp_fuel'])
    c_audit = cat('Audit & professional fees', accts['exp_audit'])
    asset_acc = one('account.account', [('code', '=', '1.5.3')])
    dep_acc = one('account.account', [('code', '=', '1.6.2')])
    c_asset = cat('Vehicles & equipment (capitalised)', accts['exp_depr'],
        account_asset=asset_acc, account_depreciation=dep_acc)
    prod('paper', 'A4 paper (box)', c_stat, 'goods', D('25'))
    prod('seedlings', 'Indigenous tree seedlings', c_seed, 'goods', D('0.5'))
    prod('hotel', 'Accommodation (night)', c_trav)
    prod('workshop', 'Community workshop costs', c_train)
    prod('rent', 'Office rent (month)', c_rent)
    prod('fuel', 'Diesel (litre)', c_fuel, 'goods', D('1.6'))
    prod('audit', 'External audit fee', c_audit)
    prod('vehicle', 'Field vehicle 4x4 (capital asset)', c_asset, 'assets',
        D('0'), depreciable=True, depreciation_duration=60)
    prod('laptop', 'Laptop computer (capital asset)', c_asset, 'assets',
        D('0'), depreciable=True, depreciation_duration=36)
    log(f'Products/expense categories: {len(prods)} (incl. 2 depreciable '
        'asset products, 60 and 36 months straight-line)')
    return prods


# --------------------------------------------------------------------------
# 7. Budgets (GL organisational budget + analytic grant budgets)
# --------------------------------------------------------------------------
def setup_budgets(company, fy, dims, accts):
    Budget = Model.get('account.budget')
    b = Budget(name='FY2026 Organisational Budget (approved)',
        fiscalyear=fy)
    b.save()
    b.click('update_lines')
    plan = {
        '5.3.01': 210000, '5.3.02': 48000, '5.3.03': 60000,
        '5.3.04': 55000, '5.3.05': 30000, '5.3.06': 24000, '5.3.07': 2500,
        '5.3.08': 6000, '5.3.09': 12000, '5.3.10': 15000,
        '4.4.1': -360000, '4.4.2': -60000,
        }
    n = 0
    b.reload()
    for line in b.lines:
        code = line.account.code if line.account else None
        if code in plan:
            line.amount = D(plan[code])
            n += 1
    b.save()
    log(f'GL budget "FY2026 Organisational Budget": {n} account lines')

    ABudget = Model.get('analytic_account.budget')
    prj_root, bl = dims['PRJ']
    ab = ABudget(name='FY2026 Donor budgets by grant budget line',
        root=prj_root, start_date=d(1, 1), end_date=d(12, 31))
    ab.save()
    ab.click('update_lines')
    ab.reload()
    amounts = {'A1': 90000, 'A2': 30000, 'A3': 95000, 'A4': 45000,
        'A5': 16000, 'B1': 45000, 'B2': 12000, 'B3': 47000, 'B4': 8000,
        'B5': 8000, 'C1': 60000}
    code2key = {v.code: k for k, v in bl.items()}
    n = 0
    for line in ab.lines:
        key = code2key.get(line.account.code)
        if key in amounts:
            # expenses are debits: budget as negative per analytic_budget
            # convention (balance = credit - debit)
            line.amount = -D(amounts[key])
            n += 1
    ab.save()
    log(f'Analytic budget per grant budget line: {n} lines '
        '(GR-FCF-01 ceiling 276,000; GR-GHF-02 ceiling 120,000; core 60,000)')
    return b, ab


# --------------------------------------------------------------------------
# 8. Transactions
# --------------------------------------------------------------------------
def journal(code):
    return one('account.journal', [('code', '=', code)])


def period_for(date):
    return one('account.period', [('start_date', '<=', date),
            ('end_date', '>=', date), ('type', '=', 'standard')])


def opening_balances(accts, dims):
    Move = Model.get('account.move')
    jgen = Model.get('account.journal').find([('type', '=', 'general')])[0]
    m = Move(journal=jgen, date=d(1, 1), period=period_for(d(1, 1)),
        description='Opening balances 1 Jan 2026 (FICTIONAL, migrated)')
    for acc, debit, credit in (
            (accts['bank_usd'], D('85000'), 0),
            (accts['petty_juba'], D('1500'), 0),
            (accts['na_unres'], 0, D('56500')),
            (accts['na_res'], 0, D('30000')),
            ):
        line = m.lines.new(account=acc)
        line.debit = D(debit)
        line.credit = D(credit)
    # SSP bank in foreign currency: 40,000,000 SSP @4000 = 10,000 USD
    line = m.lines.new(account=accts['bank_ssp'])
    line.debit = D('10000')
    line.amount_second_currency = D('40000000')
    line.second_currency = one('currency.currency', [('code', '=', 'SSP')])
    line = m.lines.new(account=accts['na_unres'])
    line.credit = D('10000')
    m.save()
    return m


def run_transactions(company, accts, dims, parties, staff, prods, cash):
    Move = Model.get('account.move')
    Invoice = Model.get('account.invoice')
    Currency = Model.get('currency.currency')
    ssp, = Currency.find([('code', '=', 'SSP')])
    usd, = Currency.find([('code', '=', 'USD')])
    results = {}

    # 8.1 Opening balances (posted)
    ob = opening_balances(accts, dims)
    ob.click('post')
    results['opening'] = ob
    log(f'Opening balance move {ob.number}: state={ob.state}')

    # 8.2 Donor grant agreements recognised as receivable (customer invoices)
    def donor_invoice(party, amount, date, desc, prj):
        inv = Invoice(type='out', party=party, invoice_date=date,
            description=desc)
        line = inv.lines.new()
        line.account = accts['grant_res']
        line.description = desc
        line.quantity = 1
        line.unit_price = D(amount)
        donor = 'FCF' if 'Climate' in party.name else 'GHF'
        tag(line.analytic_accounts, dims, prj, donor, 'JUB', 'PRG', 'SUP',
            'RD')
        inv.save()
        inv.click('post')
        return inv
    gi1 = donor_invoice(parties['FCF'], '150000', d(1, 15),
        'FCF-01 tranche 1 of 2 (grant agreement FCF-01, FICTIONAL)', 'AI')
    gi2 = donor_invoice(parties['GHF'], '60000', d(2, 10),
        'GHF-02 tranche 1 of 2 (grant agreement GHF-02, FICTIONAL)', 'BI')
    log(f'Donor receivables: {gi1.number} FCF 150,000; {gi2.number} '
        'GHF 60,000 (WORKAROUND: grant tranches as customer invoices '
        'crediting 4.4.1 Grant Income - Restricted)')

    # 8.3 Receive donor funds into USD bank (pay wizard on receivable)
    for inv, date in ((gi1, d(1, 28)), (gi2, d(2, 20))):
        pay = inv.click('pay')
        pay.form.payment_method = cash['bank_usd'][1]
        pay.form.date = date
        pay.form.amount = inv.amount_to_pay
        pay.execute('choice')
        inv.reload()
    log(f'Donor receipts into Bank USD: {gi1.number} {gi1.state}, '
        f'{gi2.number} {gi2.state}')

    # 8.4 Supplier invoices with 6 analytic dimensions
    def supplier_invoice(party, ref, date, lines, currency=usd, post=True):
        inv = Invoice(type='in', party=party, invoice_date=date,
            reference=ref, currency=currency)
        for prod, qty, price, dimset in lines:
            line = inv.lines.new()
            line.product = prods[prod]
            line.quantity = qty
            line.unit_price = D(price)
            tag(line.analytic_accounts, dims, *dimset)
        inv.save()
        if post:
            inv.click('validate_invoice')
            inv.click('post')
        return inv

    s1 = supplier_invoice(parties['SUP_SEED'], 'BSC-2026-014', d(3, 12), [
        ('seedlings', 20000, '0.45',
            ('A3', 'FCF', 'BOR', 'PRG', 'A11', 'RD'))])
    s2 = supplier_invoice(parties['SUP_HOTEL'], 'SGH-551', d(3, 20), [
        ('hotel', 12, '60', ('A2', 'FCF', 'BOR', 'PRG', 'A12', 'RD'))])
    s3 = supplier_invoice(parties['SUP_LAND'], 'RENT-Q2-2026', d(4, 1), [
        ('rent', 3, '2400', ('C1', 'OWN', 'JUB', 'FIN', 'SUP', 'UN'))])
    s4 = supplier_invoice(parties['SUP_STAT'], 'JSS-7781', d(4, 15), [
        ('paper', 20, '25', ('C1', 'OWN', 'JUB', 'FIN', 'SUP', 'UN'))])
    # SSP invoice (fuel, Bor) at April rate 4150
    s5 = supplier_invoice(parties['SUP_MOTOR'], 'NM-SSP-0412', d(4, 20), [
        ('fuel', 1500, '7200', ('B2', 'GHF', 'BOR', 'PRG', 'A21', 'RD'))],
        currency=ssp)
    results['ssp_invoice'] = s5
    log('Supplier invoices posted: ' + ', '.join(
        f'{i.number} {i.party.name.split(" (")[0]} {i.total_amount} '
        f'{i.currency.code} [{i.state}]' for i in (s1, s2, s3, s4, s5)))

    # 8.5 Pay supplier invoices (USD bank; SSP bank for SSP invoice)
    for inv, key, date in ((s1, 'bank_usd', d(3, 25)),
            (s2, 'petty_juba', d(3, 21)), (s3, 'bank_usd', d(4, 3)),
            (s5, 'bank_ssp', d(7, 10))):
        pay = inv.click('pay')
        pay.form.payment_method = cash[key][1]
        pay.form.date = date
        pay.form.amount = inv.amount_to_pay
        pay.execute('choice')
        inv.reload()
    log(f'Payments: {s1.number}={s1.state}, {s2.number}={s2.state}, '
        f'{s3.number}={s3.state}, {s5.number}={s5.state} '
        f'(SSP invoice paid in July at 4,600 SSP/USD -> realised FX)')
    results['paid'] = (s1, s2, s3, s5)
    results['unpaid'] = (s4,)

    # 8.6 Staff advance & liquidation (WORKAROUND with journal entries)
    jgen = Model.get('account.journal').find([('type', '=', 'general')])[0]
    adv_party = staff['FB'].party
    m = Move(journal=journal('BANK_USD'), date=d(5, 5),
        period=period_for(d(5, 5)),
        description='ADV-001 Field activity advance to Field Officer Bor '
        '(WORKAROUND: no advance module)')
    line = m.lines.new(account=accts['staff_adv'], party=adv_party)
    line.debit = D('3000')
    line = m.lines.new(account=accts['bank_usd'])
    line.credit = D('3000')
    m.save()
    results['advance'] = m
    liq = Move(journal=jgen, date=d(5, 25), period=period_for(d(5, 25)),
        description='LIQ-001 Liquidation of ADV-001: training costs 2,350 '
        '+ unspent cash returned 650 (WORKAROUND)')
    line = liq.lines.new(account=accts['exp_training'])
    line.debit = D('2350')
    analytic_lines(line, dims, D('2350'), True, prj='A3', don='FCF',
        loc='BOR', dep='PRG', act='A12', fnd='RD')
    line = liq.lines.new(account=accts['petty_juba'])
    line.debit = D('650')
    line = liq.lines.new(account=accts['staff_adv'], party=adv_party)
    line.credit = D('3000')
    liq.save()
    results['liquidation'] = liq
    log(f'Staff advance ADV-001 (3,000) and liquidation LIQ-001 created '
        'as draft journal entries')

    # 8.7 Payroll (WORKAROUND: no payroll module) - June salaries journal
    pr = Move(journal=jgen, date=d(6, 30), period=period_for(d(6, 30)),
        description='PAY-2026-06 June payroll journal (WORKAROUND: '
        'calculated outside Tryton, FICTIONAL)')
    for prj, don, act, fnd, amt in (('A1', 'FCF', 'A11', 'RD', '9000'),
            ('B1', 'GHF', 'A21', 'RD', '4500'),
            ('C1', 'OWN', 'SUP', 'UN', '3500')):
        line = pr.lines.new(account=accts['exp_salaries'])
        line.debit = D(amt)
        analytic_lines(line, dims, D(amt), True, prj=prj, don=don,
            loc='JUB', dep='PRG' if fnd == 'RD' else 'FIN', act=act,
            fnd=fnd)
    for acc, amt in ((accts['paye'], '1700'), (accts['pension'], '1360'),
            (accts['salaries_payable'], '13940')):
        line = pr.lines.new(account=acc)
        line.credit = D(amt)
    pr.save()
    results['payroll'] = pr
    log('June payroll journal (17,000 gross, cost split by grant) '
        'created as draft')
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', '--config', required=True)
    ap.add_argument('-d', '--database', required=True)
    ap.add_argument('--users-file', required=True)
    args = ap.parse_args()
    cfg = pconfig.set_trytond(database=args.database,
        config_file=os.path.expanduser(args.config))
    company = setup_company(cfg)
    setup_rates()
    fy, accts = setup_chart(company)
    dims = setup_analytic(company)
    parties, staff = setup_parties(company, accts)
    setup_users(company, staff, os.path.expanduser(args.users_file))
    cash = setup_cash(accts)
    prods = setup_products(accts)
    setup_budgets(company, fy, dims, accts)
    res = run_transactions(company, accts, dims, parties, staff, prods,
        cash)
    setup_controls(company)
    log('DONE. Draft items left for interactive maker-checker demo: '
        'ADV-001 advance, LIQ-001 liquidation, June payroll journal, '
        'supplier invoice JSS-7781 (posted, unpaid).')


if __name__ == '__main__':
    main()
