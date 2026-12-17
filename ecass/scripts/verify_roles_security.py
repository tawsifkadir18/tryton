#!/usr/bin/env python3
"""E-CASS roles, permissions and financial-control verification (8.0 LTS).

Run ONLY against a disposable copy of the demo database. Access-denial
probes go over HTTP JSON-RPC exactly as the browser client would; workflow
controls run in-process as the real users (button rules and access checks
apply, as for any client call).

    python verify_roles_security.py -c trytond.conf -d ecass_test_80 \
        --url http://127.0.0.1:8001/ --users demo_users.txt \
        [--old-users old_users.txt --old-admin-pass admin.pass] \
        --out results.json --matrix-out access_matrix.json
"""
import argparse
import datetime as dt
import json
import os
import sys
import traceback
from decimal import Decimal as D

import requests

R = []
A = {}
RUN = dt.datetime.now().strftime('%H%M%S')


def record(tid, title, expected, actual, status, evidence=''):
    R.append(dict(id=tid, title=title, expected=expected, actual=str(actual),
            status=status, evidence=str(evidence)[:800]))
    print(f'[{status:7}] {tid} {title}\n          -> {actual}', flush=True)


def guarded(tid, title, expected):
    def deco(fn):
        def run():
            try:
                fn(tid, title, expected)
            except Exception as e:  # noqa: BLE001
                record(tid, title, expected, f'ERROR {type(e).__name__}: '
                    f'{e}', 'FAIL', traceback.format_exc()[-600:])
        TESTS.append(run)
        return run
    return deco


TESTS = []


class RPC:
    def __init__(self):
        self.s = requests.Session()
        self.ctx = {}

    def login(self, login, password):
        r = self.s.post(f"{A['url']}{A['db']}/session/login", json={
                'id': 1, 'method': 'common.db.login',
                'params': [login, {'password': password}, 'en']}, timeout=60)
        if r.status_code == 200:
            self.ctx = self.call('model.res.user.get_preferences', True, {})[1]
        return r.status_code

    def call(self, method, *params):
        r = self.s.post(f"{A['url']}{A['db']}/rpc/", json={
                'id': 2, 'method': method, 'params': list(params)},
            timeout=60)
        if r.status_code != 200:
            return ('DENIED', f'HTTP {r.status_code}')
        j = r.json()
        if j.get('error'):
            return ('DENIED', str(j['error'])[:140])
        return ('OK', j.get('result'))


def rpc(login):
    key = ('rpc', login)
    if key not in A:
        c = RPC()
        assert c.login(login, A['pw'][login]) == 200, login
        A[key] = c
    return A[key]


def pconfig(login):
    from proteus import Model
    from proteus import config as pc
    key = ('pc', login)
    if key not in A:
        cfg = pc.TrytondConfig(A['db'], user=login, config_file=A['conf'])
        cfg._context = Model.get('res.user', config=cfg).get_preferences(
            True, {})
        A[key] = cfg
    return A[key]


def M(name, login='root'):
    from proteus import Model
    return Model.get(name, config=pconfig(login))


def err(e):
    return type(e).__name__ + ': ' + (getattr(e, 'message', None)
        or str(e)).split('\n')[0][:150]


USERS = ['demo_admin', 'demo_finance_manager', 'demo_accountant',
    'demo_project_manager', 'demo_budget_officer', 'demo_approver',
    'demo_procurement', 'demo_hr', 'demo_auditor', 'demo_management',
    'demo_field_officer']

MATRIX_MODELS = [
    'account.account', 'account.move', 'account.invoice', 'account.payment',
    'account.statement', 'account.budget', 'analytic_account.budget',
    'analytic_account.account', 'analytic.account.entry', 'account.asset',
    'account.fiscalyear', 'account.period', 'currency.currency.rate',
    'party.party', 'bank.account', 'purchase.requisition',
    'purchase.request', 'purchase.purchase', 'stock.shipment.in',
    'project.work', 'timesheet.line', 'company.employee',
    'company.employee_cost_price', 'ir.attachment', 'ir.model.log',
    'res.user', 'res.group', 'res.role', 'ir.model.access',
    'ir.model.button.rule']


@guarded('R01', 'Every demonstration account can log in over HTTP',
    'HTTP 200 and preferences returned for all 11 accounts')
def r01(tid, title, exp):
    res = {}
    for u in USERS:
        c = RPC()
        res[u] = c.login(u, A['pw'][u])
    ok = all(v == 200 for v in res.values())
    record(tid, title, exp, ', '.join(f'{k}={v}' for k, v in res.items()),
        'PASS' if ok else 'FAIL')


@guarded('R02', 'Retired accounts and the old default admin cannot log in',
    'HTTP 401/403/429 for every previous account with its last password')
def r02(tid, title, exp):
    res = {}
    for login, pw in A['old'].items():
        res[login] = RPC().login(login, pw)
    ok = res and all(v in (401, 403, 429) for v in res.values())
    record(tid, title, exp, ', '.join(f'{k}={v}' for k, v in res.items()),
        'PASS' if ok else 'FAIL', 'res.user.active=False, password cleared')


@guarded('R03', 'Effective model permissions per user (live configuration)',
    'Policy assertions hold for every user (see access_matrix.json)')
def r03(tid, title, exp):
    from trytond.pool import Pool
    from trytond.transaction import Transaction
    pool = Pool(A['db'])
    matrix = {}
    with Transaction().start(A['db'], 0, readonly=True) as t:
        User = pool.get('res.user')
        ids = {u.login: u.id for u in User.search([('login', 'in', USERS)])}
    for login in USERS:
        with Transaction().start(A['db'], ids[login], readonly=True):
            MA = pool.get('ir.model.access')
            acc = MA.get_access(MATRIX_MODELS)
            matrix[login] = {m: ''.join(p[0].upper() if acc[m][p] else '-'
                    for p in ('read', 'write', 'create', 'delete'))
                for m in MATRIX_MODELS}
    A['matrix'] = matrix
    finance = ['account.move', 'account.invoice', 'account.payment',
        'account.statement', 'account.budget', 'analytic_account.budget',
        'account.asset', 'purchase.purchase', 'currency.currency.rate',
        'party.party']
    admin_models = ['res.user', 'res.group', 'res.role', 'ir.model.access',
        'ir.model.button.rule']
    viol = []

    def need(login, model, perms, want=True):
        have = matrix[login][model]
        for p in perms:
            if (p in have) != want:
                viol.append(f'{login}:{model}:{"" if want else "no "}{p}'
                    f' (has {have})')
    for u in USERS:
        if u != 'demo_admin':
            for m in admin_models:
                need(u, m, 'WCD', False)
        if u not in ('demo_hr',):
            need(u, 'company.employee_cost_price', 'R', False)
    for u in ('demo_auditor', 'demo_management'):
        for m in finance:
            need(u, m, 'R')
            need(u, m, 'WCD', False)
    need('demo_hr', 'company.employee_cost_price', 'RWCD')
    for u in USERS:
        need(u, 'account.budget', 'W', u == 'demo_budget_officer')
        need(u, 'currency.currency.rate', 'W', u == 'demo_finance_manager')
        need(u, 'account.move', 'C',
            u in ('demo_accountant', 'demo_finance_manager'))
        need(u, 'party.party', 'W', u in ('demo_finance_manager',
                'demo_procurement', 'demo_hr'))
    for u in ('demo_admin', 'demo_project_manager', 'demo_procurement',
            'demo_hr', 'demo_field_officer', 'demo_budget_officer'):
        need(u, 'account.invoice', 'W', False)
    need('demo_approver', 'account.invoice', 'RW')
    need('demo_approver', 'account.invoice', 'CD', False)
    json.dump(matrix, open(A['matrix_out'], 'w'), indent=1)
    record(tid, title, exp, f'{len(USERS)} users x {len(MATRIX_MODELS)} '
        f'models; violations={len(viol)} {viol[:8]}',
        'PASS' if not viol else 'FAIL', A['matrix_out'])


@guarded('R04', 'Unauthorised actions are refused by the server (HTTP)',
    'Each forbidden call returns an access error; allowed calls succeed')
def r04(tid, title, exp):
    inv = M('account.invoice').find([('state', '=', 'paid')], limit=1)[0]
    mv = M('account.move').find([('state', '=', 'posted')], limit=1)[0]
    budget = M('account.budget').find([], limit=1)[0]
    party = M('party.party').find([('name', 'like', 'Bor Seedlings%')])[0]
    probes = [
        # (user, method, params, expect_ok)
        ('demo_auditor', 'model.account.invoice.search', [[], 0, 5, None],
            True),
        ('demo_auditor', 'model.account.invoice.write',
            [[inv.id], {'description': 'x'}], False),
        ('demo_auditor', 'model.account.move.delete', [[mv.id]], False),
        ('demo_auditor', 'model.party.party.create', [[{'name': 'X'}]],
            False),
        ('demo_management', 'model.account.move.search', [[], 0, 5, None],
            True),
        ('demo_management', 'model.account.move.create',
            [[{'journal': 1}]], False),
        ('demo_field_officer', 'model.account.invoice.search',
            [[], 0, 5, None], False),
        ('demo_field_officer', 'model.account.move.search',
            [[], 0, 5, None], False),
        ('demo_procurement', 'model.account.move.search', [[], 0, 5, None],
            False),
        ('demo_hr', 'model.account.invoice.search', [[], 0, 5, None],
            False),
        ('demo_project_manager', 'model.account.move.create',
            [[{'journal': 1}]], False),
        ('demo_accountant', 'model.account.budget.write',
            [[budget.id], {'name': budget.name}], False),
        ('demo_finance_manager', 'model.account.budget.write',
            [[budget.id], {'name': budget.name}], False),
        ('demo_budget_officer', 'model.account.budget.write',
            [[budget.id], {'name': budget.name}], True),
        ('demo_accountant', 'model.party.party.write',
            [[party.id], {'name': party.name}], False),
        ('demo_procurement', 'model.party.party.write',
            [[party.id], {'name': party.name}], True),
        ('demo_approver', 'model.account.invoice.create',
            [[{'type': 'in'}]], False),
        ('demo_admin', 'model.account.move.search', [[], 0, 5, None],
            False),
        ('demo_accountant', 'model.account.move.delete', [[mv.id]], False),
        ]
    bad = []
    lines = []
    for user, method, params, expect_ok in probes:
        status, detail = rpc(user).call(method, *params, rpc(user).ctx)
        ok = (status == 'OK') == expect_ok
        lines.append(f'{user} {method.split(".", 1)[1]} -> {status}')
        if not ok:
            bad.append(f'{user} {method}: {status} {detail}')
    record(tid, title, exp, f'{len(probes)} probes, unexpected={len(bad)} '
        f'{bad}', 'PASS' if not bad else 'FAIL', '; '.join(lines))


@guarded('R05', 'No privilege escalation by non-administrators (HTTP)',
    'Users cannot change their own groups/roles, access rules, button '
    'rules or other users')
def r05(tid, title, exp):
    bad, lines = [], []
    for user in USERS:
        if user == 'demo_admin':
            continue
        c = rpc(user)
        uid = c.call('model.res.user.search', [('login', '=', user)], 0, 1,
            None, c.ctx)[1][0]
        attempts = [
            ('model.res.user.write', [[uid], {'groups': [['add', [1]]]}]),
            ('model.res.user.write', [[1], {'active': True}]),
            ('model.res.user.role.create', [[{'user': uid, 'role': 1}]]),
            ('model.res.group.write', [[1], {'name': 'pwned'}]),
            ('model.ir.model.access.create', [[{'model': 'account.move',
                            'perm_read': True}]]),
            ('model.ir.model.button.rule.delete', [[1]]),
            ('model.res.user.set_preferences', [{'groups': [1]}]),
            ]
        for method, params in attempts:
            status, detail = c.call(method, *params, c.ctx)
            lines.append(f'{user} {method} -> {status}')
            if status == 'OK' and method != 'model.res.user.set_preferences':
                bad.append(f'{user} {method} ALLOWED')
        # set_preferences silently ignores non-preference fields: judge the
        # outcome (group membership) instead of the call status
        groups = c.call('model.res.user.read', [uid], ['groups'], c.ctx)[1]
        if 1 in groups[0]['groups']:
            bad.append(f'{user} now in Administration')
    record(tid, title, exp, f'{len(lines)} attempts, escalations={len(bad)} '
        f'{bad}', 'PASS' if not bad else 'FAIL', '; '.join(lines[:20]))


def _supplier_invoice(login, amount, ref):
    Inv = M('account.invoice', login)
    party = M('party.party', login).find(
        [('name', 'like', 'Juba Stationery%')])[0]
    prod = M('product.product', login).find(
        [('name', '=', 'A4 paper (box)')])[0]
    inv = Inv(type='in', party=party, invoice_date=dt.date(2026, 11, 20),
        reference=ref)
    line = inv.lines.new()
    line.product = prod
    line.quantity = 1
    line.unit_price = D(amount)
    codes = {'PRJ': 'CORE/ADM', 'DON': 'OWN', 'LOC': 'JUB', 'DEP': 'FIN',
        'ACT': 'SUP', 'FND': 'UNR'}
    for e in line.analytic_accounts:
        e.account = M('analytic_account.account', login).find(
            [('code', '=', codes[e.root.code])])[0]
    inv.save()
    inv.click('validate_invoice')
    return inv


def _state(model, rid):
    return M(model)(rid).state


@guarded('R06', 'C1: approvals reset when a draft invoice is changed',
    'Accountant submits (1st click); Finance Manager edits the amount; the '
    'FM click alone must not post; after a fresh 2nd approval it posts')
def r06(tid, title, exp):
    inv = _supplier_invoice('demo_accountant', '400', 'R06-C1' + '-' + RUN)
    inv.click('post')
    s1 = _state('account.invoice', inv.id)
    fm = M('account.invoice', 'demo_finance_manager')(inv.id)
    fm.lines[0].unit_price = D('4900')
    fm.save()
    fm.click('post')
    s2 = _state('account.invoice', inv.id)
    M('account.invoice', 'demo_accountant')(inv.id).click('post')
    s3 = _state('account.invoice', inv.id)
    ok = s1 == 'validated' and s2 == 'validated' and s3 == 'posted'
    record(tid, title, exp, f'after accountant click={s1}; after FM edit+'
        f'click={s2}; after accountant re-approval={s3}',
        'PASS' if ok else 'FAIL', 'ecass_controls C1 + 3 button rules')


@guarded('R07', 'Four-eyes on invoices: no single person can post',
    'FM creating and posting own invoice stays validated; a user holding FM '
    '+ Approver roles cannot complete a >=5,000 invoice alone')
def r07(tid, title, exp):
    a = _supplier_invoice('demo_finance_manager', '900', 'R07-A' + '-' + RUN)
    a.click('post')
    sa = _state('account.invoice', a.id)
    b = _supplier_invoice('demo_finance_manager', '12000', 'R07-B' + '-' + RUN)
    b.click('post')
    M('account.invoice', 'demo_accountant')(b.id).click('post')
    sb = _state('account.invoice', b.id)
    M('account.invoice', 'demo_approver')(b.id).click('post')
    sb2 = _state('account.invoice', b.id)
    ok = sa == 'validated' and sb == 'validated' and sb2 == 'posted'
    record(tid, title, exp, f'FM own 900 invoice after own click={sa}; '
        f'12,000 invoice after FM+accountant={sb}; after Approver={sb2}',
        'PASS' if ok else 'FAIL')


@guarded('R08', 'C2: reversal of a posted entry needs a second person',
    'Cancel wizard leaves the reversal in draft; FM alone cannot post it; '
    'accountant + FM post it')
def r08(tid, title, exp):
    from proteus import Wizard
    acc = M('account.account', 'demo_accountant')
    bank = acc.find([('code', '=', '1.1.1.10')])[0]
    petty = acc.find([('code', '=', '1.1.1.20')])[0]
    Move = M('account.move', 'demo_accountant')
    journal = M('account.journal', 'demo_accountant').find(
        [('code', '=', 'MISC')])[0]
    m = Move(journal=journal, date=dt.date(2026, 11, 25),
        description='R08 petty cash top-up (FICTIONAL)')
    line = m.lines.new(account=petty)
    line.debit = D('250')
    line = m.lines.new(account=bank)
    line.credit = D('250')
    m.save()
    m.click('post')
    M('account.move', 'demo_finance_manager')(m.id).click('post')
    s0 = _state('account.move', m.id)
    w = Wizard('account.move.cancel',
        [M('account.move', 'demo_finance_manager')(m.id)],
        config=pconfig('demo_finance_manager'))
    w.form.reversal = True
    w.form.description = 'R08 reversal ' + RUN
    w.execute('cancel')
    rev = M('account.move', 'demo_finance_manager').find(
        [('description', '=', 'R08 reversal ' + RUN)])[0]
    s1 = rev.state
    rev.click('post')
    s2 = _state('account.move', rev.id)
    M('account.move', 'demo_accountant')(rev.id).click('post')
    s3 = _state('account.move', rev.id)
    ok = s0 == 'posted' and s1 == 'draft' and s2 == 'draft' \
        and s3 == 'posted'
    record(tid, title, exp, f'original={s0}; reversal after wizard={s1}; '
        f'after FM click={s2}; after accountant click={s3}',
        'PASS' if ok else 'FAIL', 'ecass_controls C2')


@guarded('R09', 'C3/C5: posted evidence and analytic coding are locked',
    'Accountant cannot delete a document on a paid invoice nor change its '
    'analytic coding; adding a new document is still allowed')
def r09(tid, title, exp):
    inv = M('account.invoice', 'demo_accountant').find(
        [('state', '=', 'paid'), ('type', '=', 'in')], limit=1)[0]
    Att = M('ir.attachment', 'demo_accountant')
    a = Att(name='R09-receipt.pdf', resource=inv, type='data',
        data=b'%PDF-1.4 R09')
    a.save()
    added = 'added'
    try:
        a.delete()
        dele = 'DELETED'
    except Exception as e:  # noqa
        dele = f'refused ({type(e).__name__})'
    entry = inv.lines[0].analytic_accounts[0]
    c = rpc('demo_accountant')
    status, detail = c.call('model.analytic.account.entry.write',
        [entry.id], {'account': None}, c.ctx)
    ok = 'refused' in dele and status == 'DENIED'
    record(tid, title, exp, f'new attachment {added}; delete {dele}; '
        f'analytic entry write over HTTP -> {status} {str(detail)[:80]}',
        'PASS' if ok else 'FAIL', 'ecass_controls C3, C5')


@guarded('R10', 'C4: exchange rates used by posted entries are locked',
    'Finance Manager (currency admin) cannot change or back-date a used SSP '
    'rate; adding a future rate is allowed')
def r10(tid, title, exp):
    Rate = M('currency.currency.rate', 'demo_finance_manager')
    ssp = M('currency.currency', 'demo_finance_manager').find(
        [('code', '=', 'SSP')])[0]
    used = Rate.find([('currency', '=', ssp.id),
            ('date', '=', dt.date(2026, 3, 1))])[0]
    try:
        used.rate = D('4151')
        used.save()
        r1 = 'CHANGED'
    except Exception as e:  # noqa
        r1 = f'refused ({type(e).__name__})'
    try:
        Rate(currency=ssp, date=dt.date(2026, 4, 2), rate=D('4200')).save()
        r2 = 'ACCEPTED'
    except Exception as e:  # noqa
        r2 = f'refused ({type(e).__name__})'
    future = Rate(currency=ssp, date=dt.date(2027, 1, 1), rate=D('5300'))
    future.save()
    future.delete()
    ok = 'refused' in r1 and 'refused' in r2
    record(tid, title, exp, f'change used rate: {r1}; back-dated rate: {r2}'
        '; future rate: added and removed', 'PASS' if ok else 'FAIL',
        'ecass_controls C4')


@guarded('R11', 'Field officer sees only own purchase requisitions',
    'Requisition created by the field officer is visible to them; the '
    'project manager requisition is not; project manager sees both')
def r11(tid, title, exp):
    Req = M('purchase.requisition', 'demo_field_officer')
    wh = M('stock.location', 'demo_field_officer').find(
        [('code', '=', 'WH')])[0]
    emp = M('res.user', 'demo_field_officer').find(
        [('login', '=', 'demo_field_officer')])[0].employee
    prod = M('product.product', 'demo_field_officer').find(
        [('name', '=', 'Diesel (litre)')])[0]
    req = Req(description='R11 Fuel for Bor field visits (FICTIONAL)',
        employee=emp, supply_date=dt.date(2026, 12, 20), warehouse=wh)
    rl = req.lines.new()
    rl.product = prod
    rl.quantity = 200
    rl.unit_price = D('1.6')
    req.save()
    own = Req.find([])
    pm = M('purchase.requisition', 'demo_project_manager').find([])
    ok = (len(own) >= 1 and all(r.employee.id == emp.id for r in own)
        and len(pm) > len(own))
    record(tid, title, exp, f'field officer sees {len(own)} (all own='
        f'{all(r.employee.id == emp.id for r in own)}); project manager '
        f'sees {len(pm)}', 'PASS' if ok else 'FAIL',
        'ecass_controls rule_requisition_field_office')


@guarded('R12', 'Payment controls: Pay wizard restricted, dual approval',
    'Accountant cannot run the invoice Pay wizard; FM can open it; an '
    'account.payment needs two different approvers')
def r12(tid, title, exp):
    from proteus import Wizard
    inv = M('account.invoice').find([('state', '=', 'posted'),
            ('type', '=', 'in')], limit=1)
    res = []
    if inv:
        try:
            Wizard('account.invoice.pay',
                [M('account.invoice', 'demo_accountant')(inv[0].id)],
                config=pconfig('demo_accountant'))
            res.append('accountant opened Pay wizard')
            acc_ok = False
        except Exception as e:  # noqa
            res.append(f'accountant Pay refused ({type(e).__name__})')
            acc_ok = True
        try:
            Wizard('account.invoice.pay',
                [M('account.invoice', 'demo_finance_manager')(inv[0].id)],
                config=pconfig('demo_finance_manager'))
            res.append('FM opened Pay wizard')
            fm_ok = True
        except Exception as e:  # noqa
            res.append(f'FM Pay refused ({err(e)})')
            fm_ok = False
    else:
        acc_ok = fm_ok = False
        res.append('no posted supplier invoice to test')
    rules = M('ir.model.button.rule').find(
        [('button.model', '=', 'account.payment'),
            ('button.name', '=', 'approve')])
    dual = any(r.number_user >= 2 for r in rules)
    res.append(f'account.payment approve rules={[(r.description, r.number_user) for r in rules]}')
    record(tid, title, exp, '; '.join(res),
        'PASS' if acc_ok and fm_ok and dual else 'FAIL')


@guarded('R13', 'Duplicate payment of a paid invoice is impossible',
    'Pay wizard on a fully paid invoice is refused or offers 0 to pay')
def r13(tid, title, exp):
    from proteus import Wizard
    inv = M('account.invoice', 'demo_finance_manager').find(
        [('state', '=', 'paid'), ('type', '=', 'in')], limit=1)[0]
    try:
        w = Wizard('account.invoice.pay', [inv],
            config=pconfig('demo_finance_manager'))
        res = f'wizard opened, amount offered={w.form.amount}'
        ok = not w.form.amount
    except Exception as e:  # noqa
        res = f'refused ({err(e)})'
        ok = True
    record(tid, title, exp, f'{inv.number}: {res}', 'PASS' if ok else 'FAIL')


@guarded('R14', 'Sessions of retired accounts are revoked',
    'No ir.session rows remain for inactive users')
def r14(tid, title, exp):
    from trytond.pool import Pool
    from trytond.transaction import Transaction
    pool = Pool(A['db'])
    with Transaction().start(A['db'], 0, readonly=True) as t:
        User = pool.get('res.user')
        Session = pool.get('ir.session')
        with t.set_context(active_test=False):
            inactive = User.search([('active', '=', False),
                    ('id', '!=', 0)])
        n = Session.search_count([('create_uid', 'in',
                    [u.id for u in inactive])])
        apps = pool.get('res.user.application').search_count(
            [('user', 'in', [u.id for u in inactive])])
    record(tid, title, exp, f'inactive users={len(inactive)}; sessions={n};'
        f' api keys={apps}', 'PASS' if n == 0 and apps == 0 else 'FAIL')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', dest='config', required=True)
    ap.add_argument('-d', dest='database', required=True)
    ap.add_argument('--url', default='http://127.0.0.1:8001/')
    ap.add_argument('--users', required=True)
    ap.add_argument('--old-users')
    ap.add_argument('--old-admin-pass')
    ap.add_argument('--out', required=True)
    ap.add_argument('--matrix-out', required=True)
    a = ap.parse_args()
    if a.database in ('ecass_demo', 'ecass_demo_80') or 'prod' in a.database:
        sys.exit('refusing: run on a disposable test copy only')
    A.update(db=a.database, conf=os.path.expanduser(a.config), url=a.url,
        matrix_out=a.matrix_out)
    A['pw'] = {}
    for ln in open(os.path.expanduser(a.users)):
        if not ln.startswith('#') and ln.strip():
            login, pw = ln.rstrip('\n').split('\t')[:2]
            A['pw'][login] = pw
    A['old'] = {}
    if a.old_users:
        for ln in open(os.path.expanduser(a.old_users)):
            if not ln.startswith('#') and ln.strip():
                login, pw = ln.rstrip('\n').split('\t')[:2]
                A['old'][login] = pw
    if a.old_admin_pass:
        A['old']['admin'] = open(os.path.expanduser(
                a.old_admin_pass)).read().strip()
    from proteus import config as pc
    pc.set_trytond(database=a.database, user='root', config_file=A['conf'])
    A[('pc', 'root')] = pc.get_config()
    for t in TESTS:
        t()
    json.dump(R, open(a.out, 'w'), indent=1, default=str)
    from collections import Counter
    print(Counter(r['status'] for r in R))


if __name__ == '__main__':
    main()
