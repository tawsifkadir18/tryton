#!/usr/bin/env python3
"""End-to-end verification scenarios for the E-CASS assessment.

Runs against an ISOLATED COPY of the demo database (default: ecass_test),
never against ecass_demo. Writes results to JSON and prints a table.

    python verify_scenarios.py -c ~/tryton-dev/etc/trytond.conf -d ecass_test \
        --users-file ~/tryton-dev/etc/demo_users.txt \
        --url http://127.0.0.1:8000/ --out results.json

Each test records: id, title, expected, actual, status
(PASS / FAIL / GAP-CONFIRMED / NOT-AVAILABLE / ENV), evidence.
"GAP-CONFIRMED" means the test proved a capability is missing.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import traceback
from decimal import Decimal as D

import requests
from proteus import Model, Report, Wizard
from proteus import config as pconfig

R = []
CFG = {}


def record(tid, title, expected, actual, status, evidence=''):
    R.append(dict(id=tid, title=title, expected=expected, actual=str(actual),
            status=status, evidence=str(evidence)[:600]))
    print(f'[{status:13}] {tid} {title}\n                -> {actual}')


def guard(tid, title, expected):
    def deco(fn):
        def run():
            try:
                fn(tid, title, expected)
            except Exception as e:  # noqa: BLE001
                record(tid, title, expected, f'ERROR {type(e).__name__}: {e}',
                    'FAIL', traceback.format_exc()[-500:])
        run.__name__ = fn.__name__
        TESTS.append(run)
        return run
    return deco


TESTS = []


# Business roles of the original suite -> current demo users (2026-12-16
# role model). 'admin' maps to the internal superuser 'root' and is used
# only for test SET-UP steps; every control is checked as a real user.
LOGIN_MAP = {
    'fin.officer': 'demo_accountant',
    'fin.manager': 'demo_finance_manager',
    'exec.director': 'demo_approver',
    'prog.manager': 'demo_project_manager',
    'logistics': 'demo_procurement',
    'auditor': 'demo_auditor',
    'admin': 'root',
    }


def as_user(login):
    if login not in CFG:
        cfg = pconfig.TrytondConfig(CFG['_db'],
            user=LOGIN_MAP.get(login, login),
            config_file=CFG['_conf'])
        cfg._context = Model.get('res.user', config=cfg).get_preferences(
            True, {})
        CFG[login] = cfg
    return CFG[login]


def M(name, login='admin'):
    return Model.get(name, config=as_user(login))


def one(model, domain, login='admin'):
    res = M(model, login).find(domain)
    assert len(res) == 1, (model, domain, len(res))
    return res[0]


def errtext(e):
    return (getattr(e, 'message', None) or str(e)).split('\n')[0][:200]


class RPC:
    def __init__(self, url, db):
        self.url, self.db = url, db
        self.s = requests.Session()
        self.ctx = {}

    def login(self, login, password):
        login = LOGIN_MAP.get(login, login)
        r = self.s.post(f'{self.url}{self.db}/session/login', json={
                'id': 1, 'method': 'common.db.login',
                'params': [login, {'password': password}, 'en']})
        if r.status_code == 200:
            self.ctx = self.call('model.res.user.get_preferences', True, {})
        return r

    def call(self, method, *params):
        r = self.s.post(f'{self.url}{self.db}/rpc/', json={
                'id': 2, 'method': method, 'params': list(params)})
        if r.status_code != 200:
            raise RuntimeError(f'HTTP {r.status_code}')
        j = r.json()
        if 'error' in j:
            raise RuntimeError(json.dumps(j['error'])[:300])
        return j['result']


def move_vals(period, journal, lines, desc):
    return {'period': period, 'journal': journal, 'date': None,
        'description': desc,
        'lines': [['create', lines]]}


# ---------------------------------------------------------------- GL
@guard('T01', 'Balanced manual journal: maker-checker posting',
    'Draft after the maker clicks Post (rule needs 2 distinct users); '
    'posted after a second user clicks')
def t01(tid, title, exp):
    Move = M('account.move', 'fin.officer')
    jgen, = M('account.journal', 'fin.officer').find([('code', '=', 'MISC')])
    per = one('account.period', [('start_date', '=', dt.date(2026, 6, 1)),
            ('type', '=', 'standard')], 'fin.officer')
    acc = lambda c: one('account.account', [('code', '=', c)],  # noqa
        'fin.officer')
    mv = Move(journal=jgen, period=per, date=dt.date(2026, 6, 15),
        description='T01 balanced entry')
    l1 = mv.lines.new(account=acc('5.3.08'))
    l1.debit = D('100')
    l2 = mv.lines.new(account=acc('1.1.1.20'))
    l2.credit = D('100')
    mv.save()
    mv.click('post')
    mv.reload()
    s1 = mv.state
    mv.click('post')  # same user again
    mv.reload()
    s2 = mv.state
    mv2 = M('account.move', 'fin.manager')(mv.id)
    mv2.click('post')
    mv2.reload()
    CFG['t01_move'] = mv.id
    ok = s1 == 'draft' and s2 == 'draft' and mv2.state == 'posted'
    record(tid, title, exp, f'after maker={s1}, maker again={s2}, after '
        f'checker={mv2.state}, number={mv2.number}',
        'PASS' if ok else 'FAIL', 'ir.model.button.rule number_user=2')


@guard('T02', 'Unbalanced journal entry is rejected at posting',
    'Server raises "you must balance all its lines" and move stays draft')
def t02(tid, title, exp):
    Move = M('account.move', 'fin.officer')
    jgen, = M('account.journal', 'fin.officer').find([('code', '=', 'MISC')])
    per = one('account.period', [('start_date', '=', dt.date(2026, 6, 1)),
            ('type', '=', 'standard')], 'fin.officer')
    acc = lambda c: one('account.account', [('code', '=', c)],  # noqa
        'fin.officer')
    mv = Move(journal=jgen, period=per, date=dt.date(2026, 6, 15),
        description='T02 unbalanced')
    l1 = mv.lines.new(account=acc('5.3.08'))
    l1.debit = D('100')
    l2 = mv.lines.new(account=acc('1.1.1.20'))
    l2.credit = D('90')
    mv.save()
    mv.click('post')
    try:
        M('account.move', 'fin.manager')(mv.id).click('post')
        msg = 'posted!'
    except Exception as e:  # noqa
        msg = errtext(e)
    mv.reload()
    ok = mv.state == 'draft' and 'balance' in msg
    record(tid, title, exp, f'state={mv.state}; error="{msg}"',
        'PASS' if ok else 'FAIL', 'account/move.py Move.post SUM(debit-credit)')


@guard('T03', 'Posted entries cannot be edited or deleted',
    'Write and delete on a posted move are refused by the server')
def t03(tid, title, exp):
    mv = M('account.move', 'fin.manager')(CFG['t01_move'])
    res = []
    try:
        mv.description = 'tampered'
        mv.save()
        res.append('write ALLOWED')
    except Exception as e:  # noqa
        res.append(f'write refused: {errtext(e)}')
    try:
        mv.reload()
        mv.delete()
        res.append('delete ALLOWED')
    except Exception as e:  # noqa
        res.append(f'delete refused: {errtext(e)}')
    ok = all('refused' in r for r in res)
    record(tid, title, exp, '; '.join(res), 'PASS' if ok else 'FAIL',
        'Move.check_modification')


@guard('T04', 'Reversal of a posted entry (and whether maker-checker '
    'applies to the reversal)',
    'Reversing move created and linked; ideally it should need a 2nd user')
def t04(tid, title, exp):
    cfg = as_user('fin.manager')
    mv = M('account.move', 'fin.manager')(CFG['t01_move'])
    w = Wizard('account.move.cancel', [mv], config=cfg)
    w.form.reversal = True
    w.form.description = 'T04 reversal of T01'
    w.execute('cancel')
    rev = M('account.move', 'fin.manager').find(
        [('description', '=', 'T04 reversal of T01')])
    st = rev[0].state if rev else 'none'
    ok = bool(rev)
    status = 'PASS' if ok else 'FAIL'
    note = ('reversal POSTED by a single user: maker-checker rule on '
        'account.move/post is bypassed by the cancel wizard'
        if st == 'posted' else 'reversal left in draft')
    record(tid, title, exp, f'reversal move found={bool(rev)}, state={st}; '
        f'{note}', status, 'account/move.py CancelMoves.transition_cancel')
    if st == 'posted':
        record('T04b', 'SoD gap: reversal bypasses 2-user posting rule',
            'Reversal of a posted entry should require a second user',
            note, 'GAP-CONFIRMED', 'Wizard transition calls Move.post '
            'without the button-rule path')


@guard('T05', 'Supplier invoice: create, approve (2 levels), pay',
    'Maker cannot post; FM posts <5,000; invoice paid via payment method')
def t05(tid, title, exp):
    Inv = M('account.invoice', 'fin.officer')
    party = one('party.party', [('name', 'like', 'Juba Stationery%')],
        'fin.officer')
    prod = one('product.product', [('name', '=', 'A4 paper (box)')],
        'fin.officer')
    inv = Inv(type='in', party=party, invoice_date=dt.date(2026, 6, 10),
        reference='T05-JSS-9001')
    line = inv.lines.new()
    line.product = prod
    line.quantity = 10
    line.unit_price = D('25')
    for e in line.analytic_accounts:
        code = {'PRJ': 'CORE/ADM', 'DON': 'OWN', 'LOC': 'JUB', 'DEP': 'FIN',
            'ACT': 'SUP', 'FND': 'UNR'}[e.root.code]
        e.account = one('analytic_account.account', [('code', '=', code)],
            'fin.officer')
    inv.save()
    inv.click('validate_invoice')
    inv.click('post')
    inv.reload()
    s_maker = inv.state
    fm = M('account.invoice', 'fin.manager')(inv.id)
    fm.click('post')
    fm.reload()
    pm = one('account.invoice.payment.method',
        [('name', '=', 'Pay from Bank USD')], 'fin.manager')
    pay = fm.click('pay')
    pay.form.payment_method = pm
    pay.form.date = dt.date(2026, 6, 12)
    pay.form.amount = fm.amount_to_pay
    pay.execute('choice')
    fm.reload()
    ok = s_maker == 'validated' and fm.state == 'paid'
    CFG['t05_inv'] = inv.id
    record(tid, title, exp, f'after maker post={s_maker}; after FM post+pay='
        f'{fm.state}; number={fm.number}', 'PASS' if ok else 'FAIL')


@guard('T06', 'Bank reconciliation via bank statement',
    'Posted statement reconciles the open supplier invoice')
def t06(tid, title, exp):
    st = one('account.statement', [('name', 'like', 'BANK-USD-2026-04%')])
    inv = one('account.invoice', [('reference', '=', 'JSS-7781')])
    lines = [l for l in inv.move.lines if l.account.type.payable]
    rec = all(l.reconciliation for l in lines)
    ok = st.state == 'posted' and inv.state == 'paid' and rec
    record(tid, title, exp, f'statement={st.state}, invoice={inv.state}, '
        f'payable line reconciled={rec}', 'PASS' if ok else 'FAIL',
        'account_statement')


# ---------------------------------------------------------------- FX
@guard('T07', 'Multi-currency SSP invoice: realised FX difference',
    '10,800,000 SSP booked at 4,150 (2,602.41 USD), paid at 4,600 '
    '(2,347.83 USD); difference posted to 6.2.1')
def t07(tid, title, exp):
    inv = one('account.invoice', [('reference', '=', 'NM-SSP-0412')])
    pl = [l for l in inv.move.lines if l.account.type.payable][0]
    fx = one('account.account', [('code', '=', '6.2.1')])
    fx_lines = M('account.move.line').find([('account', '=', fx.id)])
    fx_amt = sum(l.debit - l.credit for l in fx_lines)
    ok = (pl.credit == D('2602.41') and pl.amount_second_currency
        == D('-10800000') and abs(fx_amt) > 0)
    record(tid, title, exp, f'payable credit={pl.credit} USD, second '
        f'currency={pl.amount_second_currency} {pl.second_currency.code}, '
        f'FX account 6.2.1 balance (debit-credit)={fx_amt}',
        'PASS' if ok else 'FAIL', 'account.move.line second_currency')


@guard('T08', 'New exchange rate does not alter posted transactions',
    'Posted USD amounts and original SSP amounts unchanged after adding '
    'a rate on the same date')
def t08(tid, title, exp):
    inv = one('account.invoice', [('reference', '=', 'NM-SSP-0412')])
    before = [(l.id, l.debit, l.credit, l.amount_second_currency)
        for l in inv.move.lines]
    Rate = M('currency.currency.rate')
    ssp = one('currency.currency', [('code', '=', 'SSP')])
    r = Rate(currency=ssp, date=inv.invoice_date, rate=D('9999'))
    r.save()
    inv.reload()
    after = [(l.id, l.debit, l.credit, l.amount_second_currency)
        for l in M('account.invoice')(inv.id).move.lines]
    r.delete()
    ok = before == after
    record(tid, title, exp, f'lines identical={ok} ({len(before)} lines)',
        'PASS' if ok else 'FAIL', 'amounts stored on move lines at posting')


@guard('T08b', 'Rate maintenance restricted to currency administrators',
    'RFQ 5.8: historical rates must not be overwritten')
def t08b(tid, title, exp):
    Rate = M('currency.currency.rate', 'fin.officer')
    ssp = one('currency.currency', [('code', '=', 'SSP')])
    try:
        r, = Rate.find([('currency', '=', ssp.id),
                ('date', '=', dt.date(2026, 3, 1))])
        r.rate = D('4151')
        r.save()
        res = 'accountant (no currency rights) could EDIT the 1 Mar rate'
        r.rate = D('4150')
        r.save()
        status = 'GAP-CONFIRMED'
    except Exception as e:  # noqa
        res = f'edit refused for the accountant: {errtext(e)}'
        status = 'PASS'
    record(tid, 'Rate maintenance restricted to currency administrators',
        'Finance users without the Currency Administration group cannot '
        'change rates', res, status)
    # T08c runs as the Finance Manager, who HAS currency administration
    r, = M('currency.currency.rate', 'fin.manager').find([
            ('currency', '=', ssp.id), ('date', '=', dt.date(2026, 3, 1))])
    try:
        r.rate = D('4151')
        r.save()
        changed = True
        r.rate = D('4150')
        r.save()
        msg = '1 Mar SSP rate overwritten by Finance Manager (reverted)'
    except Exception as e:  # noqa
        changed = False
        msg = f'overwrite refused: {errtext(e)}'
    try:
        bd = M('currency.currency.rate', 'fin.manager')(
            currency=M('currency.currency', 'fin.manager')(ssp.id), date=dt.date(2026, 4, 1), rate=D('4200'))
        bd.save()
        bd.delete()
        back = 'back-dated 1 Apr rate ACCEPTED (removed)'
        changed = True
    except Exception as e:  # noqa
        back = f'back-dated 1 Apr rate refused ({type(e).__name__})'
    record('T08c', 'Historical rate cannot be overwritten or back-dated '
        'once used by posted entries', 'RFQ 5.8: historical rates must not '
        'be overwritten', f'{msg}; {back}',
        'GAP-CONFIRMED' if changed else 'PASS',
        'ecass_controls C4 (currency.currency.rate check_modification)')


# ---------------------------------------------------------- statements
@guard('T09', 'Trial balance and statement integrity',
    'Total debits = total credits; Assets = Liabilities + Net assets + '
    'current surplus')
def t09(tid, title, exp):
    Line = M('account.move.line')
    lines = Line.find([('move.state', '=', 'posted')])
    dr = sum(l.debit for l in lines)
    cr = sum(l.credit for l in lines)
    by = {}
    for l in lines:
        t = l.account.type
        top = t
        while top.parent and top.parent.parent:
            top = top.parent
        by.setdefault((t.statement, top.name), D(0))
        by[(t.statement, top.name)] += l.debit - l.credit
    bal = sum(v for (s, n), v in by.items() if s == 'balance')
    inc = sum(v for (s, n), v in by.items() if s == 'income')
    ok = dr == cr and bal + inc == 0
    record(tid, title, exp, f'posted debits={dr} credits={cr}; balance-sheet '
        f'net={bal}, income-statement net={inc}; groups='
        + ', '.join(f'{n}:{v}' for (s, n), v in sorted(by.items())),
        'PASS' if ok else 'FAIL')


@guard('T10', 'Generate Trial Balance / General Ledger / Balance Sheet '
    'reports (ODT) and convert to PDF/XLSX',
    'ODT always; PDF/XLSX if LibreOffice convert_command works')
def t10(tid, title, exp):
    company = one('company.company', [])
    fy = one('account.fiscalyear', [])
    ctx = {'company': company.id, 'fiscalyear': fy.id}
    out = []
    GLA = M('account.general_ledger.account')
    with as_user('admin').set_context(ctx):
        accs = GLA.find([])
    for name in ('account.trial_balance', 'account.general_ledger'):
        ext, content, _, fname = Report(name, context=ctx,
            config=as_user('admin')).execute(accs)
        out.append(f'{name}={ext}:{len(content)}B')
        path = os.path.join(CFG['_outdir'], f'{name}.{ext}')
        with open(path, 'wb') as fh:
            fh.write(content if isinstance(content, bytes)
                else bytes(content))
    Action = M('ir.action.report')
    conv = []
    for fmt in ('pdf', 'xlsx'):
        act, = Action.find([('report_name', '=', 'account.trial_balance')])
        old = act.extension
        act.extension = fmt
        act.save()
        try:
            ext, content, _, _ = Report('account.trial_balance', context=ctx,
                config=as_user('admin')).execute(accs)
            path = os.path.join(CFG['_outdir'], f'trial_balance.{ext}')
            with open(path, 'wb') as fh:
                fh.write(bytes(content))
            conv.append(f'{fmt}->{ext}:{len(content)}B')
        except Exception as e:  # noqa
            conv.append(f'{fmt} FAILED: {errtext(e)}')
        finally:
            act.extension = old
            act.save()
    ok_odt = all(':' in o for o in out)
    pdf_ok = any(c.startswith('pdf->pdf') for c in conv)
    xlsx_ok = any(c.startswith('xlsx->xlsx') for c in conv)
    status = ('PASS' if ok_odt and pdf_ok and xlsx_ok else
        'PARTIAL' if ok_odt and pdf_ok else 'FAIL')
    record(tid, title, exp, '; '.join(out + conv) + ('' if xlsx_ok else
            ' -> XLSX NOT produced: financial report templates are text '
            'documents (.fodt) which cannot be converted to a spreadsheet; '
            'Excel needs list-view CSV export or new .fods templates'),
        status, f'files in {CFG["_outdir"]}')


# ---------------------------------------------------------- projects
@guard('T11', 'Project/grant expenditure and Budget-vs-Actual by budget line',
    'Analytic balances per grant; analytic budget shows actual & %')
def t11(tid, title, exp):
    BL = M('analytic_account.budget.line')
    rows = []
    for l in BL.find([]):
        if l.amount:
            pct = (l.percentage or 0) * 100
            rows.append(f'{l.account.code}: budget {-l.amount} actual '
                f'{-l.actual_amount} ({pct:.1f}%)')
    gr = one('analytic_account.account', [('code', '=', 'GR-FCF-01')])
    record(tid, title, exp, f'GR-FCF-01 balance={gr.balance}; '
        + '; '.join(rows[:8]), 'PASS' if rows else 'FAIL',
        'analytic_budget (report only)')


@guard('T12', 'Budget enforcement: posting beyond the approved budget line',
    'RFQ 5.4: transaction should be blocked unless an override is recorded')
def t12(tid, title, exp):
    Inv = M('account.invoice', 'fin.officer')
    party = one('party.party', [('name', 'like', 'Nile Motors%')],
        'fin.officer')
    prod = one('product.product', [('name', '=', 'Diesel (litre)')],
        'fin.officer')
    inv = Inv(type='in', party=party, invoice_date=dt.date(2026, 6, 20),
        reference='T12-OVERBUDGET')
    line = inv.lines.new()
    line.product = prod
    line.quantity = 1
    line.unit_price = D('20000')
    for e in line.analytic_accounts:
        code = {'PRJ': 'GR-GHF-02/BL4', 'DON': 'GHF', 'LOC': 'BOR',
            'DEP': 'LOG', 'ACT': 'A2.1', 'FND': 'R-DIR'}[e.root.code]
        e.account = one('analytic_account.account', [('code', '=', code)],
            'fin.officer')
    inv.save()
    inv.click('validate_invoice')
    for u in ('fin.manager', 'exec.director'):
        M('account.invoice', u)(inv.id).click('post')
    inv.reload()
    bl = M('analytic_account.budget.line').find(
        [('account.code', '=', 'GR-GHF-02/BL4')])[0]
    status = 'GAP-CONFIRMED' if inv.state == 'posted' else 'PASS'
    record(tid, title, exp, f'invoice of 20,000 against BL4 budget '
        f'{-bl.amount}: state={inv.state}; utilisation now '
        f'{bl.percentage * 100:.0f}% - no block, no warning', status,
        'account_budget/analytic_budget have no posting check')


# ---------------------------------------------------------- security/SoD
@guard('T13', 'Role restrictions enforced server-side',
    'Unauthorised users are refused create/write; read-only where '
    'intended')
def t13(tid, title, exp):
    res = []
    for login, model, action in (
            ('prog.manager', 'account.move', 'create'),
            ('auditor', 'account.move', 'create'),
            ('auditor', 'account.invoice', 'write'),
            ('fin.officer', 'ir.model.access', 'write'),
            ('fin.officer', 'res.user', 'write'),
            ('logistics', 'account.fiscalyear', 'write'),
            ):
        try:
            Mo = M(model, login)
            if action == 'create':
                jgen, = M('account.journal').find([('code', '=', 'MISC')])
                Mo.create([{'journal': jgen.id,
                            'period': one('account.period', [
                                    ('start_date', '=', dt.date(2026, 6, 1)),
                                    ('type', '=', 'standard')]).id,
                            'date': dt.date(2026, 6, 2)}],
                    as_user(login).context)
                res.append(f'{login} {action} {model}: ALLOWED')
            else:
                ids = M(model).find([], limit=1)
                Mo.write([ids[0].id], {}, as_user(login).context) \
                    if model != 'res.user' else Mo.write(
                        [ids[0].id], {'name': 'x'}, as_user(login).context)
                res.append(f'{login} {action} {model}: ALLOWED')
        except Exception as e:  # noqa
            res.append(f'{login} {action} {model}: refused '
                f'({type(e).__name__})')
    reads = []
    for login in ('auditor', 'prog.manager'):
        try:
            n = len(M('account.move', login).find([]))
            reads.append(f'{login} can READ {n} journal entries')
        except Exception as e:  # noqa
            reads.append(f'{login} read refused ({type(e).__name__})')
    ok = all('refused' in r for r in res)
    record(tid, title, exp, '; '.join(res + reads), 'PASS' if ok else 'FAIL',
        'ir.model.access groups; users without accounting groups cannot '
        'even read journal entries -> an auditor role needs a custom '
        'read-only group')


@guard('T14', 'Segregation of duties: approval limits and combined roles',
    'FM alone cannot post >= 5,000; a user holding FM+ED roles should not '
    'complete both approvals alone; maker should not approve own invoice')
def t14(tid, title, exp):
    Inv = M('account.invoice', 'fin.manager')
    party = one('party.party', [('name', 'like', 'Demo & Partners%')])
    prod = one('product.product', [('name', '=', 'External audit fee')])

    def mk(login, amount, ref):
        inv = M('account.invoice', login)(type='in', party=M('party.party',
                login)(party.id), invoice_date=dt.date(2026, 6, 25),
            reference=ref)
        line = inv.lines.new()
        line.product = M('product.product', login)(prod.id)
        line.quantity = 1
        line.unit_price = D(amount)
        for e in line.analytic_accounts:
            code = {'PRJ': 'CORE/ADM', 'DON': 'OWN', 'LOC': 'JUB',
                'DEP': 'FIN', 'ACT': 'SUP', 'FND': 'UNR'}[e.root.code]
            e.account = M('analytic_account.account', login)(one(
                    'analytic_account.account', [('code', '=', code)]).id)
        inv.save()
        inv.click('validate_invoice')
        return inv
    a = mk('fin.manager', '12000', 'T14-A')
    a.click('post')
    a.reload()
    b = mk('fin.manager', '900', 'T14-B')
    b.click('post')
    b.reload()
    # fin.manager temporarily ALSO holds the Executive Director approval role
    ed_group = one('res.group', [('name', '=', 'E-CASS Invoice Approver')])
    fm_user = one('res.user', [('login', '=', LOGIN_MAP['fin.manager'])])
    fm_user.groups.append(ed_group)
    fm_user.save()
    try:
        c = mk('fin.manager', '15000', 'T14-C')
        c.click('post')
        c.reload()
    finally:
        M('res.user').write([fm_user.id],
            {'groups': [('remove', [ed_group.id])]}, as_user('admin').context)
    r1 = 'PASS' if a.state == 'validated' else 'FAIL'
    record(tid, 'Approval limit: FM alone cannot post 12,000 invoice',
        'stays validated until ED clicks', f'state={a.state}', r1)
    record('T14b', 'SoD: maker = checker (FM creates and posts own 900 '
        'invoice)', 'should be refused by SoD policy', f'state={b.state}',
        'GAP-CONFIRMED' if b.state == 'posted' else 'PASS',
        'button rules count distinct users, not creator vs approver')
    record('T14c', 'SoD: one user holding FM+ED roles completes both '
        'approval levels alone', 'should require two different people',
        f'state={c.state}',
        'GAP-CONFIRMED' if c.state == 'posted' else 'PASS',
        'each rule is evaluated independently on the same click')


@guard('T15', 'Supporting documents: upload, retrieve, access control',
    'Attachment linked to invoice is retrievable byte-for-byte; access '
    'follows the linked record')
def t15(tid, title, exp):
    Att = M('ir.attachment', 'fin.officer')
    inv = one('account.invoice', [('reference', '=', 'JSS-7781')],
        'fin.officer')
    CFG.setdefault('t05_inv', inv.id)
    data = b'%PDF-1.4\n% T15 receipt\n%%EOF\n'
    a = Att(name='T15_receipt.pdf', resource=inv, type='data', data=data)
    a.save()
    back = M('ir.attachment', 'fin.manager')(a.id).data
    try:
        M('ir.attachment', 'auditor').find([])
        glob = 'auditor global attachment search ALLOWED'
    except Exception as e:  # noqa
        glob = f'unscoped attachment search refused ({type(e).__name__})'
    try:
        n = len(M('ir.attachment', 'auditor').find(
                [('resource', '=', f'account.invoice,{inv.id}')]))
        n_aud = f'auditor scoped search -> {n} attachments'
    except Exception as e:  # noqa
        n_aud = f'auditor scoped search refused ({type(e).__name__})'
    try:
        M('ir.attachment', 'auditor')(a.id).delete()
        del_res = 'auditor could DELETE'
    except Exception as e:  # noqa
        del_res = f'auditor delete refused ({type(e).__name__})'
    try:
        a2 = M('ir.attachment', 'fin.officer')(a.id)
        a2.delete()
        own_del = 'fin.officer could delete attachment of a POSTED invoice'
    except Exception as e:  # noqa
        own_del = f'fin.officer delete refused ({type(e).__name__})'
    ok = back == data
    record(tid, title, exp, f'roundtrip identical={ok}; {glob}; {n_aud}; '
        f'{del_res}', 'PASS' if ok else 'FAIL', 'ir.attachment, filestore')
    record('T15b', 'Supporting evidence on a POSTED invoice can be deleted',
        'RFQ 5.13/5.14: evidence must remain retrievable for audit',
        own_del, 'GAP-CONFIRMED' if 'could delete' in own_del else 'PASS',
        'ir.attachment has no lock tied to the posted state of its resource')


@guard('T16', 'Duplicate supplier invoice detection',
    'Same supplier + reference raises a warning')
def t16(tid, title, exp):
    Inv = M('account.invoice', 'fin.manager')
    src = one('account.invoice', [('reference', '=', 'SGH-551')])
    inv = Inv(type='in', party=M('party.party', 'fin.manager')(src.party.id),
        invoice_date=dt.date(2026, 3, 22), reference='SGH-551')
    line = inv.lines.new()
    line.account = M('account.account', 'fin.manager')(
        src.lines[0].account.id)
    line.quantity = 1
    line.unit_price = D('720')
    line.description = 'duplicate test'
    inv.save()
    try:
        inv.click('validate_invoice')
        res, st = 'no warning - validated', 'FAIL'
    except Exception as e:  # noqa
        res, st = f'{type(e).__name__}: {errtext(e)}', 'PASS'
    record(tid, title, exp, res + ' (warning can be acknowledged and '
        'bypassed by the user; not a hard block)', st,
        'account_invoice _check_similar')


@guard('T17', 'Period close / reopen / posting into closed period',
    'Posting into a closed period refused; reopen restricted to '
    'accounting administrators')
def t17(tid, title, exp):
    per = one('account.period', [('start_date', '=', dt.date(2026, 1, 1)),
            ('type', '=', 'standard')], 'fin.manager')
    res = []
    try:
        per.click('close')
        per.reload()
        res.append(f'FM close -> {per.state}')
    except Exception as e:  # noqa
        res.append(f'close failed: {errtext(e)}')
    try:
        mv = M('account.move', 'fin.officer')(journal=M('account.journal',
                'fin.officer').find([('code', '=', 'MISC')])[0],
            period=M('account.period', 'fin.officer')(per.id),
            date=dt.date(2026, 1, 20), description='T17 into closed')
        mv.save()
        res.append('create move in CLOSED period ALLOWED')
    except Exception as e:  # noqa
        res.append(f'create in closed period refused: {errtext(e)}')
    try:
        M('account.period', 'fin.officer')(per.id).click('reopen')
        res.append('fin.officer reopen ALLOWED')
    except Exception as e:  # noqa
        res.append(f'fin.officer reopen refused ({type(e).__name__})')
    try:
        p = M('account.period', 'fin.manager')(per.id)
        p.click('reopen')
        p.reload()
        res.append(f'FM reopen -> {p.state} (no reason/approval captured)')
    except Exception as e:  # noqa
        res.append(f'FM reopen failed: {errtext(e)}')
    ok = ('refused' in res[1]) and ('refused' in res[2])
    record(tid, title, exp, '; '.join(res), 'PASS' if ok else 'FAIL',
        'account.period workflow; lock is irreversible')


@guard('T18', 'Audit trail: who did what and when',
    'ir.model.log has user + timestamp for button clicks and writes')
def t18(tid, title, exp):
    Log = M('ir.model.log')
    inv_id = CFG.get('t05_inv') or one('account.invoice',
        [('reference', '=', 'NM-VEH-2026-003')]).id
    logs = Log.find([('resource', '=', f'account.invoice,{inv_id}')])
    rows = [f'{l.create_date:%H:%M:%S} {l.user.login if l.user else "-"} '
        f'{l.event} {l.target}' for l in logs]
    clicks = M('ir.model.button.click').find(
        [('record_id', '=', inv_id), ('button.model', '=',
                'account.invoice')])
    ok = bool(logs)
    record(tid, title, exp, f'{len(logs)} log rows: ' + ' | '.join(rows[:6])
        + f'; approval clicks: {[c.user.login for c in clicks]}; NOTE: '
        'write events store field names only, not old/new values',
        'PASS' if ok else 'FAIL', 'ir.model.log')


@guard('T19', 'Fixed asset register and depreciation',
    'Running asset with depreciation posted and donor dimensions')
def t19(tid, title, exp):
    a = one('account.asset', [])
    posted = [l for l in a.lines if l.move]
    ok = a.state == 'running' and posted
    record(tid, title, exp, f'{a.number} value={a.value} posted lines='
        f'{len(posted)} accumulated={posted[-1].accumulated_depreciation} '
        f'analytic={[e.account.code for e in a.analytic_accounts]}; '
        'method options: linear only; no custodian/location/serial fields',
        'PASS' if ok else 'FAIL')


# ---------------------------------------------------------- HTTP / auth
@guard('T20', 'HTTP auth: session cookie flags, wrong password, brute force',
    '401 on bad password; HttpOnly+SameSite cookie; 429 after repeated '
    'failures')
def t20(tid, title, exp):
    url, db = CFG['_url'], CFG['_db']
    r = RPC(url, db).login('fin.officer', CFG['_pw']['fin.officer'])
    cookie = r.headers.get('Set-Cookie', '')
    flags = [f for f in ('HttpOnly', 'SameSite=Strict', 'Secure')
        if f in cookie]
    codes = []
    for i in range(7):
        codes.append(RPC(url, db).login('bruteforce.target', 'wrong-pass-%d' % i)
            .status_code)
    ok = r.status_code == 200 and 'HttpOnly' in flags and 429 in codes
    record(tid, title, exp, f'login={r.status_code}; cookie flags={flags} '
        f'(Secure absent on plain HTTP); bad-login codes={codes}',
        'PASS' if ok else 'FAIL', 'trytond/security.py LoginAttempt')


@guard('T21', 'Password policy and deactivated account',
    'Short password refused; inactive user cannot log in')
def t21(tid, title, exp):
    # run as a real administrator: Tryton skips password validation for the
    # internal superuser (user 0) by design
    User = M('res.user', 'demo_admin')
    u = User(login='t21.user', name='T21')
    try:
        u.password = 'short'
        u.save()
        r1 = 'short password ACCEPTED'
    except Exception as e:  # noqa
        r1 = f'short password refused: {errtext(e)}'
    u = User.find([('login', '=', 't21.user')]) or None
    u = u[0] if u else User(login='t21.user', name='T21')
    pw = 'T21-' + os.urandom(10).hex()
    u.password = pw
    u.save()
    ok_login = RPC(CFG['_url'], CFG['_db']).login('t21.user', pw).status_code
    u.active = False
    u.save()
    off_login = RPC(CFG['_url'], CFG['_db']).login('t21.user', pw).status_code
    ok = 'refused' in r1 and ok_login == 200 and off_login == 401
    record(tid, title, exp, f'{r1}; active login={ok_login}; deactivated '
        f'login={off_login}', 'PASS' if ok else 'FAIL', '[password] length=12')


@guard('T22', 'Injection and IDOR probes over JSON-RPC',
    'SQL injection strings treated as data; invalid field names rejected; '
    'no access to other users\' sessions/passwords')
def t22(tid, title, exp):
    c = RPC(CFG['_url'], CFG['_db'])
    c.login('auditor', CFG['_pw']['auditor'])
    res = []
    n = c.call('model.party.party.search_count',
        [['name', '=', "x' OR '1'='1"]], c.ctx)
    res.append(f"value injection -> {n} rows")
    try:
        c.call('model.party.party.search',
            [["name; DROP TABLE party_party;--", '=', 'x']], 0, 10, None,
            c.ctx)
        res.append('field-name injection ACCEPTED')
    except Exception as e:  # noqa
        res.append(f'field-name injection rejected ({str(e)[:60]})')
    try:
        r = c.call('model.res.user.read', [1, 2],
            ['login', 'password_hash'], c.ctx)
        if r and all(x.get('password_hash') is None for x in r):
            # 8.0 masks the value (res/user.py read) instead of raising
            res.append('read password_hash refused (masked: None returned '
                'although hashes exist in DB)')
        else:
            res.append(f'read password_hash -> {r}')
    except Exception as e:  # noqa
        res.append(f'read password_hash refused ({str(e)[:60]})')
    try:
        r = c.call('model.ir.session.search', [], 0, 5, None, c.ctx)
        res.append(f'ir.session search -> {r}')
    except Exception as e:  # noqa
        res.append(f'ir.session search refused ({str(e)[:50]})')
    try:
        c.call('model.res.user.write', [2], {'password': 'Hijack-123456'},
            c.ctx)
        res.append('write admin password ALLOWED')
    except Exception as e:  # noqa
        res.append(f'write admin password refused ({str(e)[:50]})')
    ok = (res[0].endswith('0 rows') and 'rejected' in res[1]
        and all('refused' in x for x in res[2:]))
    record(tid, title, exp, '; '.join(res), 'PASS' if ok else 'FAIL')


@guard('T23', 'Backup and restore of the isolated database',
    'pg_dump/pg_restore round-trip preserves row counts and trial balance')
def t23(tid, title, exp):
    db = CFG['_db']
    dump = os.path.expanduser(f'~/tryton-dev/backups/{db}_t23.dump')
    rdb = f'{db}_restore'
    q = ("select count(*), coalesce(sum(debit),0), coalesce(sum(credit),0) "
        "from account_move_line")
    run = lambda *a: subprocess.run(a, check=True, capture_output=True,  # noqa
        text=True).stdout.strip()
    run('pg_dump', '-U', 'tryton', '-Fc', '-f', dump, db)
    run('dropdb', '-U', 'tryton', '--if-exists', rdb)
    run('createdb', '-U', 'tryton', '-O', 'tryton', rdb)
    run('pg_restore', '-U', 'tryton', '--no-owner', '-d', rdb, dump)
    a = run('psql', '-U', 'tryton', '-At', '-d', db, '-c', q)
    b = run('psql', '-U', 'tryton', '-At', '-d', rdb, '-c', q)
    run('dropdb', '-U', 'tryton', rdb)
    size = os.path.getsize(dump)
    record(tid, title, exp, f'source={a} restored={b} dump={size}B; '
        'attachments in filestore must be backed up separately',
        'PASS' if a == b else 'FAIL', 'pg_dump -Fc / pg_restore')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', '--config', required=True)
    ap.add_argument('-d', '--database', required=True)
    ap.add_argument('--users-file', required=True)
    ap.add_argument('--url', default='http://127.0.0.1:8000/')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    assert a.database not in ('ecass_demo', 'ecass_demo_80'), \
        'refusing to run on a demo database'
    CFG.update(_db=a.database, _conf=os.path.expanduser(a.config),
        _url=a.url, _outdir=os.path.dirname(os.path.abspath(a.out)))
    CFG['_pw'] = {}
    for ln in open(os.path.expanduser(a.users_file)):
        if ln.startswith('#') or not ln.strip():
            continue
        login, pw = ln.split('\t')[:2]
        CFG['_pw'][login] = pw
    for old, new in LOGIN_MAP.items():
        if new in CFG['_pw']:
            CFG['_pw'][old] = CFG['_pw'][new]
    pconfig.set_trytond(database=a.database, user='root',
        config_file=CFG['_conf'])
    CFG['admin'] = pconfig.get_config()
    CFG['admin']._context = Model.get('res.user').get_preferences(True, {})
    for login in ('fin.officer', 'fin.manager', 'exec.director',
            'prog.manager', 'logistics', 'auditor'):
        as_user(login)
    for t in TESTS:
        t()
    with open(a.out, 'w') as fh:
        json.dump(R, fh, indent=1, default=str)
    from collections import Counter
    print(Counter(r['status'] for r in R))


if __name__ == '__main__':
    main()
