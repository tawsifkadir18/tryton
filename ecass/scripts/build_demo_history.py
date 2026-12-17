#!/usr/bin/env python3
"""DEMONSTRATION ONLY: enrich the E-CASS demo with a year of FICTIONAL
activity, entered through the new demo roles so that the audit trail shows
real maker-checker-approver activity, and leave open work in each role's
queue. Run after create_demo_users.py and retire_users.py.

    python build_demo_history.py -c trytond.conf -d ecass_demo_80 \
        --i-understand-this-is-a-demo

All names, amounts and rates are fictional.
"""
import argparse
import ast
import datetime as dt
import os
import sys
from decimal import Decimal as D

from trytond.pyson import PYSONEncoder
from proteus import Model, Wizard
from proteus import config as pconfig

Y = 2026
CFG = {}
LOG = []


def d(m, day):
    return dt.date(Y, m, day)


def log(msg):
    print(msg, flush=True)
    LOG.append(msg)


LOGINS = ('root', 'demo_accountant', 'demo_approver', 'demo_auditor',
    'demo_budget_officer', 'demo_field_officer', 'demo_finance_manager',
    'demo_hr', 'demo_management', 'demo_procurement', 'demo_project_manager')


def cfg(login):
    # Every proteus TrytondConfig re-initialises the trytond Pool, which
    # replaces the model classes; proxies created from an earlier config
    # then hold stale classes and on_change calls fail with a Many2One
    # AssertionError. So build every config first, before any Model.get().
    if not any(k in CFG for k in LOGINS):
        configs = {u: pconfig.TrytondConfig(CFG['_db'], user=u,
                config_file=CFG['_conf']) for u in LOGINS}
        for u, c in configs.items():
            c._context = Model.get('res.user', config=c).get_preferences(
                True, {})
            CFG[u] = c
    if login not in CFG:
        raise KeyError(f'login {login!r} not in LOGINS')
    return CFG[login]


def M(name, login='root'):
    return Model.get(name, config=cfg(login))


def one(name, domain, login='root'):
    res = M(name, login).find(domain)
    assert len(res) == 1, (name, domain, len(res))
    return res[0]


ACC, FM, APP = 'demo_accountant', 'demo_finance_manager', 'demo_approver'
DIMS = {'PRJ': {'A1': 'GR-FCF-01/BL1', 'A2': 'GR-FCF-01/BL2',
        'A3': 'GR-FCF-01/BL3', 'B1': 'GR-GHF-02/BL1', 'B2': 'GR-GHF-02/BL2',
        'B3': 'GR-GHF-02/BL3', 'C1': 'CORE/ADM', 'AI': 'GR-FCF-01/INC',
        'BI': 'GR-GHF-02/INC'},
    'ACT': {'A11': 'A1.1', 'A12': 'A1.2', 'A21': 'A2.1', 'SUP': 'SUP'},
    'FND': {'RD': 'R-DIR', 'RI': 'R-IND', 'UN': 'UNR'}}


def acode(root, key):
    return DIMS.get(root, {}).get(key, key)


def analytic(login, code):
    return one('analytic_account.account', [('code', '=', code)], login)


def tag_entries(entries, login, prj, don, loc, dep, act, fnd):
    want = {'PRJ': acode('PRJ', prj), 'DON': don, 'LOC': loc, 'DEP': dep,
        'ACT': acode('ACT', act), 'FND': acode('FND', fnd)}
    for e in entries:
        e.account = analytic(login, want[e.root.code])


def approve(model, rid, amount=None):
    """Second (FM) and, for large invoices, third (Approver) signature."""
    M(model, FM)(rid).click('post')
    rec = M(model)(rid)
    if rec.state != 'posted' and model == 'account.invoice':
        M(model, APP)(rid).click('post')
        rec = M(model)(rid)
    return rec.state


def supplier_invoice(party_like, ref, date, prod_name, qty, price, dims,
        currency='USD', submit_only=False):
    Inv = M('account.invoice', ACC)
    party = one('party.party', [('name', 'like', party_like + '%')], ACC)
    cur = one('currency.currency', [('code', '=', currency)], ACC)
    prod = one('product.product', [('name', '=', prod_name)], ACC)
    inv = Inv(type='in')
    inv.party = party
    inv.currency = cur
    inv.invoice_date = date
    inv.reference = ref
    line = inv.lines.new()
    line.product = prod
    line.quantity = qty
    line.unit_price = D(price)
    tag_entries(line.analytic_accounts, ACC, *dims)
    inv.save()
    inv.click('validate_invoice')
    inv.click('post')                      # maker submits (1st signature)
    if submit_only:
        return M('account.invoice')(inv.id)
    approve('account.invoice', inv.id)
    return M('account.invoice')(inv.id)


def pay(inv_id, method_name, date):
    inv = M('account.invoice', FM)(inv_id)
    method = one('account.invoice.payment.method',
        [('name', '=', method_name)], FM)
    w = Wizard('account.invoice.pay', [inv], config=cfg(FM))
    w.form.payment_method = method
    w.form.date = date
    w.form.amount = inv.amount_to_pay
    w.execute('choice')
    return M('account.invoice')(inv_id).state


def journal_entry(date, description, lines, journal='MISC', post=True):
    """lines: (account code, debit, credit, party_like|None, dims|None)."""
    Move = M('account.move', ACC)
    m = Move(journal=one('account.journal', [('code', '=', journal)], ACC),
        date=date, description=description)
    for code, debit, credit, party_like, dims in lines:
        line = m.lines.new(account=one('account.account',
                [('code', '=', code)], ACC))
        line.debit = D(debit)
        line.credit = D(credit)
        if party_like:
            line.party = one('party.party',
                [('name', 'like', party_like + '%')], ACC)
        if dims:
            amount = D(debit) or D(credit)
            prj, don, loc, dep, act, fnd = dims
            for code_ in (acode('PRJ', prj), don, loc, dep,
                    acode('ACT', act), acode('FND', fnd)):
                al = line.analytic_lines.new()
                al.account = analytic(ACC, code_)
                if D(debit):
                    al.debit = amount
                else:
                    al.credit = amount
    m.save()
    m.click('post')                        # maker
    if post:
        M('account.move', FM)(m.id).click('post')   # checker
    return M('account.move')(m.id)


def rates():
    Rate = M('currency.currency.rate', FM)
    ssp = one('currency.currency', [('code', '=', 'SSP')], FM)
    added = []
    for date, value in ((d(2, 1), '4080'), (d(6, 1), '4450'),
            (d(8, 1), '4700'), (d(10, 1), '4900')):
        if not Rate.find([('currency', '=', ssp.id), ('date', '=', date)]):
            Rate(currency=ssp, date=date, rate=D(value)).save()
            added.append(f'{date:%d %b}={value}')
    log(f'SSP rates added by Finance Manager (FICTIONAL): {added}')


def history():
    usd_bank, petty, ssp_bank = ('Pay from Bank USD',
        'Pay from Petty Cash Juba', 'Pay from Bank SSP')
    core = ('C1', 'OWN', 'JUB', 'FIN', 'SUP', 'UN')
    plan = [
        ('Hai Demo', 'RENT-Q1-2026', d(1, 5), 'Office rent (month)', 3,
            '2400', core, 'USD', (usd_bank, d(1, 8))),
        ('Nile Motors', 'NM-USD-0120', d(1, 20), 'Diesel (litre)', 900,
            '1.6', ('B2', 'GHF', 'BOR', 'PRG', 'A21', 'RD'), 'USD',
            (usd_bank, d(1, 25))),
        ('Juba Stationery', 'JSS-7702', d(2, 14), 'A4 paper (box)', 30,
            '25', core, 'USD', (petty, d(2, 20))),
        ('Sunrise Guest', 'SGH-512', d(2, 26), 'Accommodation (night)', 10,
            '60', ('A2', 'FCF', 'BOR', 'PRG', 'A12', 'RD'), 'USD',
            (usd_bank, d(3, 2))),
        ('Sunrise Guest', 'SGH-WS-0318', d(3, 18),
            'Community workshop costs', 1, '3200',
            ('A3', 'FCF', 'BOR', 'PRG', 'A12', 'RD'), 'USD',
            (usd_bank, d(3, 25))),
        ('Sunrise Guest', 'SGH-WS-0512', d(5, 12),
            'Community workshop costs', 1, '2800',
            ('B3', 'GHF', 'YAM', 'PRG', 'A21', 'RD'), 'USD',
            (usd_bank, d(5, 20))),
        ('Bor Seedlings', 'BSC-2026-041', d(6, 10),
            'Indigenous tree seedlings', 15000, '0.45',
            ('A3', 'FCF', 'BOR', 'PRG', 'A11', 'RD'), 'USD',
            (usd_bank, d(6, 18))),
        ('Hai Demo', 'RENT-Q3-2026', d(7, 1), 'Office rent (month)', 3,
            '2400', core, 'USD', (usd_bank, d(7, 3))),
        ('Nile Motors', 'NM-USD-0722', d(7, 22), 'Diesel (litre)', 1100,
            '1.6', ('A2', 'FCF', 'BOR', 'PRG', 'A12', 'RD'), 'USD',
            (usd_bank, d(7, 30))),
        ('Sunrise Guest', 'SGH-640', d(8, 18), 'Accommodation (night)', 14,
            '60', ('B2', 'GHF', 'YAM', 'PRG', 'A21', 'RD'), 'USD',
            (usd_bank, d(8, 25))),
        ('Nile Motors', 'NM-SSP-0915', d(9, 15), 'Diesel (litre)', 2000,
            '7900', ('B2', 'GHF', 'BOR', 'PRG', 'A21', 'RD'), 'SSP',
            (ssp_bank, d(10, 20))),
        ('Sunrise Guest', 'SGH-WS-0930', d(9, 30),
            'Community workshop costs', 1, '4100',
            ('A3', 'FCF', 'BOR', 'PRG', 'A12', 'RD'), 'USD',
            (usd_bank, d(10, 7))),
        ('Hai Demo', 'RENT-Q4-2026', d(10, 1), 'Office rent (month)', 3,
            '2400', core, 'USD', (usd_bank, d(10, 5))),
        ('Juba Stationery', 'JSS-7915', d(10, 25), 'A4 paper (box)', 20,
            '25', core, 'USD', (petty, d(10, 28))),
        ('Sunrise Guest', 'SGH-WS-1110', d(11, 10),
            'Community workshop costs', 1, '3600',
            ('B3', 'GHF', 'YAM', 'PRG', 'A21', 'RD'), 'USD', None),
        ('Sunrise Guest', 'SGH-702', d(11, 20), 'Accommodation (night)', 8,
            '60', ('A2', 'FCF', 'BOR', 'PRG', 'A12', 'RD'), 'USD', None),
        ]
    # Customer and supplier invoices share the fiscal-year invoice number
    # sequence, which Tryton keeps chronological: post everything in date
    # order (Tryton checks this for customer invoices, and the base demo
    # already holds a supplier invoice dated 14 Aug). Donor tranche 2 (customer invoices crediting grant income).
    donors = [
        ('Fictional Climate Fund', '126000', d(8, 17),
            'FCF-01 tranche 2 of 2 (FICTIONAL)', 'AI', d(8, 28)),
        ('Green Horizons', '60000', d(8, 20),
            'GHF-02 tranche 2 of 2 (FICTIONAL)', 'BI', None)]

    def donor_invoice(party, amount, date, desc, prj, received):
        Inv = M('account.invoice', ACC)
        if Inv.find([('type', '=', 'out'), ('description', '=', desc)]):
            log(f'  {desc} already present, skipped')
            return
        inv = Inv(type='out', party=one('party.party',
                [('name', 'like', party + '%')], ACC), invoice_date=date,
            description=desc)
        line = inv.lines.new()
        line.account = one('account.account', [('code', '=', '4.4.1')], ACC)
        line.description = desc
        line.quantity = 1
        line.unit_price = D(amount)
        donor = 'FCF' if 'Climate' in party else 'GHF'
        tag_entries(line.analytic_accounts, ACC, prj, donor, 'JUB', 'PRG',
            'SUP', 'RD')
        inv.save()
        inv.click('post')
        assert approve('account.invoice', inv.id) == 'posted', desc
        if received:
            assert pay(inv.id, usd_bank, received) == 'paid', desc

    n_paid = 0
    for party, ref, date, prod, qty, price, dims, cur, payment in plan:
        while donors and donors[0][2] <= date:
            donor_invoice(*donors.pop(0))
        if M('account.invoice').find([('reference', '=', ref)]):
            log(f'  {ref} already present, skipped')
            continue
        inv = supplier_invoice(party, ref, date, prod, qty, price, dims, cur)
        assert inv.state == 'posted', (ref, inv.state)
        if payment:
            assert pay(inv.id, payment[0], payment[1]) == 'paid', ref
            n_paid += 1
    for args in donors:
        donor_invoice(*args)
    log(f'{len(plan)} supplier invoices entered by accountant, approved by '
        f'FM (+ Approving Officer >= 5,000); {n_paid} paid by FM, 2 unpaid')
    log('Donor tranche 2: FCF 126,000 invoiced 17 Aug, received 28 Aug; GHF 60,000 '
        'outstanding (WORKAROUND: tranches as customer invoices)')

    # Monthly payroll summaries (WORKAROUND: payroll calculated outside)
    n = 0
    for month in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11):
        last = (dt.date(Y, month + 1, 1) - dt.timedelta(days=1)
            if month < 12 else d(12, 31))
        journal_entry(last, f'PAY-{Y}-{month:02d} payroll summary '
            '(WORKAROUND: calculated outside Tryton, FICTIONAL)', [
                ('5.3.01', '9000', '0', None,
                    ('A1', 'FCF', 'JUB', 'PRG', 'A11', 'RD')),
                ('5.3.01', '4500', '0', None,
                    ('B1', 'GHF', 'JUB', 'PRG', 'A21', 'RD')),
                ('5.3.01', '3500', '0', None, core),
                ('2.5.2', '0', '1700', None, None),
                ('2.5.3', '0', '1360', None, None),
                ('2.2.1.10', '0', '13940', None, None),
                ])
        journal_entry(last, f'NET-{Y}-{month:02d} net salaries paid '
            '(FICTIONAL)', [
                ('2.2.1.10', '13940', '0', None, None),
                ('1.1.1.10', '0', '13940', None, None),
                ], journal='BANK_USD')
        n += 2
    log(f'{n} payroll journal entries (summary + net pay) entered by '
        'accountant and checked by FM')


def pending():
    # 1. Invoices waiting for approval
    a = supplier_invoice('Demo & Partners', 'DPA-2026-FY-AUDIT', d(12, 5),
        'External audit fee', 1, '8500',
        ('C1', 'OWN', 'JUB', 'FIN', 'SUP', 'UN'), submit_only=True)
    b = supplier_invoice('Juba Stationery', 'JSS-8011', d(12, 9),
        'A4 paper (box)', 14, '25', ('C1', 'OWN', 'JUB', 'FIN', 'SUP', 'UN'),
        submit_only=True)
    log(f'Awaiting approval: audit fee 8,500 (FM + Approving Officer) and '
        f'stationery 350 (FM) - submitted by accountant, state={a.state}/'
        f'{b.state}')
    # 2. Journal entry waiting for the checker
    m = journal_entry(d(12, 10), 'ADV-002 Travel advance, Yambio '
        'monitoring visit (WORKAROUND: no advance module, FICTIONAL)', [
            ('1.2.3.10', '1200', '0', 'Joseph Loku', None),
            ('1.1.1.10', '0', '1200', None, None),
            ], journal='BANK_USD', post=False)
    log(f'Awaiting FM check: ADV-002 journal entry (state={m.state})')
    # 3. Purchase requisitions waiting for the Approving Officer
    for login, desc, prod, qty, price in (
            ('demo_field_officer', 'Fuel for Bor field monitoring, December '
                '(FICTIONAL)', 'Diesel (litre)', 300, '1.6'),
            ('demo_project_manager', 'Seedlings for FCF-01 dry-season '
                'nursery (FICTIONAL)', 'Indigenous tree seedlings', 6000,
                '0.45')):
        Req = M('purchase.requisition', login)
        emp = one('res.user', [('login', '=', login)], login).employee
        req = Req(description=desc, employee=emp, supply_date=d(12, 22),
            warehouse=one('stock.location', [('code', '=', 'WH')], login))
        line = req.lines.new()
        line.product = one('product.product', [('name', '=', prod)], login)
        line.quantity = qty
        line.unit_price = D(price)
        req.save()
        req.click('wait')
    log('Awaiting Approving Officer: 2 purchase requisitions (field officer, '
        'project manager)')
    # 4. Confidential staff cost rates (HR only)
    Cost = M('company.employee_cost_price', 'demo_hr')
    for name, rate in (('Amina Lado', '24'), ('Deng Mabior', '15'),
            ('Grace Kiden', '22'), ('Peter Wani', '35'), ('Mary Akech', '14'),
            ('Joseph Loku', '11'), ('Rebecca Ajak', '16'),
            ('Samuel Garang', '15'), ('Esther Nyandeng', '30')):
        emp = one('company.employee', [('party.name', 'like', name + '%')],
            'demo_hr')
        if not Cost.find([('employee', '=', emp.id)]):
            Cost(employee=emp, date=d(1, 1), cost_price=D(rate)).save()
    log('HR: hourly staff cost rates recorded for 9 employees '
        '(confidential: HR only, FICTIONAL)')


def reporting():
    """Balance sheet presentation: Tryton shows a balance-sheet type as a
    positive asset amount only when its "assets" flag is set; the chart
    template leaves it unset on Assets, Current Assets, Cash... so those
    totals were displayed with a negative sign. Configuration only (no
    ledger data changes); template_override keeps it on chart updates."""
    Type = M('account.account.type', FM)
    root = one('account.account.type', [('name', '=', 'Assets'),
            ('statement', '=', 'balance'), ('parent.parent', '=', None)], FM)
    fix = Type.find([('parent', 'child_of', [root.id]),
            ('assets', '=', False)])
    for t in fix:
        t.assets = True
        t.template_override = True
    Type.save(fix)
    log(f'Balance sheet: "assets" display flag set on {len(fix)} asset '
        'account types by Finance Manager')


def dashboards():
    Act = M('ir.action.act_window')
    Dash = M('dashboard.action')
    User = M('res.user')
    defs = {
        'inv_wait': ('Supplier invoices awaiting approval', 'account.invoice',
            "[('type', '=', 'in'), ('state', '=', 'validated')]"),
        'move_wait': ('Journal entries awaiting approval', 'account.move',
            "[('state', '=', 'draft')]"),
        'inv_unpaid': ('Posted supplier invoices to pay', 'account.invoice',
            "[('type', '=', 'in'), ('state', '=', 'posted')]"),
        'req_wait': ('Purchase requisitions awaiting approval',
            'purchase.requisition', "[('state', '=', 'waiting')]"),
        'req_mine': ('My purchase requisitions', 'purchase.requisition',
            "[]"),
        'budgets': ('Grant budgets (analytic)', 'analytic_account.budget',
            "[]"),
        'receivable': ('Donor receivables outstanding', 'account.invoice',
            "[('type', '=', 'out'), ('state', '=', 'posted')]"),
        'po': ('Purchase orders', 'purchase.purchase', "[]"),
        'logs': ('Audit log (latest changes)', 'ir.model.log', "[]"),
        }
    acts = {}
    for key, (name, model, domain) in defs.items():
        found = Act.find([('name', '=', name)])
        domain = PYSONEncoder().encode(ast.literal_eval(domain))
        act = found[0] if found else Act(name=name, res_model=model)
        act.domain = domain
        # Sao 8.0 dashboards ignore the action domain (upstream bug: board.js
        # never passes it to the Screen; the desktop client does), but they
        # apply search_value, so the same filter is set there too.
        act.search_value = domain
        act.usage = 'dashboard'
        act.save()
        acts[key] = act
    layout = {
        'demo_finance_manager': ['inv_wait', 'move_wait', 'inv_unpaid',
            'receivable'],
        'demo_accountant': ['inv_unpaid', 'move_wait', 'receivable'],
        'demo_approver': ['inv_wait', 'req_wait'],
        'demo_project_manager': ['budgets', 'req_mine'],
        'demo_budget_officer': ['budgets'],
        'demo_procurement': ['po', 'req_wait'],
        'demo_field_officer': ['req_mine'],
        'demo_management': ['budgets', 'receivable', 'inv_wait', 'inv_unpaid'],
        'demo_auditor': ['logs', 'inv_unpaid'],
        }
    for login, keys in layout.items():
        user = one('res.user', [('login', '=', login)])
        for old in Dash.find([('user', '=', user.id)]):
            old.delete()
        for seq, key in enumerate(keys):
            Dash(user=user, act_window=acts[key], sequence=seq).save()
        user = User(user.id)
        user.dashboard_layout = 'stack_top'
        user.save()
    log(f'Dashboards configured for {len(layout)} demo users '
        f'({len(defs)} saved views)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', dest='config', required=True)
    ap.add_argument('-d', dest='database', required=True)
    ap.add_argument('--i-understand-this-is-a-demo', action='store_true')
    ap.add_argument('--only', choices=['rates', 'history', 'pending',
            'reporting', 'dashboards'])
    a = ap.parse_args()
    if not a.i_understand_this_is_a_demo or 'prod' in a.database.lower():
        sys.exit('Refusing: demonstration data only.')
    CFG.update(_db=a.database, _conf=os.path.expanduser(a.config))
    cfg('root')                      # builds every user's config at once
    pconfig._CONFIG.current = CFG['root']  # default config = root
    steps = {'rates': rates, 'history': history, 'pending': pending,
        'reporting': reporting, 'dashboards': dashboards}
    for name, fn in steps.items():
        if a.only in (None, name):
            fn()


if __name__ == '__main__':
    main()
