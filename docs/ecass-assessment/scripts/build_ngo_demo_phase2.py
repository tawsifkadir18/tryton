#!/usr/bin/env python3
"""Phase 2 of the FICTIONAL NGO demo: fixed asset, procurement chain,
bank statement reconciliation and supporting-document attachments.

Run after build_ngo_demo.py on the same database:
    python build_ngo_demo_phase2.py -c ~/tryton-dev/etc/trytond.conf -d ecass_demo
"""
import argparse
import datetime as dt
import os
from decimal import Decimal as D

from proteus import Model, Wizard
from proteus import config as pconfig

Y = 2026
d = lambda m, day: dt.date(Y, m, day)  # noqa: E731


def one(model, domain):
    res = Model.get(model).find(domain)
    assert len(res) == 1, (model, domain, len(res))
    return res[0]


CFG = {}


def as_user(login):
    """proteus config acting as another (non-admin) user, so standard
    access rights and button rules apply as they would in the UI."""
    if login not in CFG:
        cfg = pconfig.TrytondConfig(CFG['_db'], user=login,
            config_file=CFG['_conf'])
        cfg._context = Model.get('res.user', config=cfg).get_preferences(
            True, {})
        CFG[login] = cfg
    return CFG[login]


def approve_post(inv):
    """Maker-checker: Finance Manager clicks Post; if the approval-limit
    rule still blocks it, the Executive Director clicks Post too."""
    for login in ('fin.manager', 'exec.director'):
        rec = Model.get('account.invoice', config=as_user(login))(inv.id)
        if rec.state == 'posted':
            break
        rec.click('post')
    inv.reload()
    return inv


def dims_for(entries, codes):
    """codes: analytic account codes, one per root (PRJ, DON, LOC...)."""
    AA = Model.get('analytic_account.account')
    by_root = {}
    for c in codes:
        a = one('analytic_account.account', [('code', '=', c)])
        by_root[a.root.id] = a
    for e in entries:
        e.account = by_root[e.root.id]


def fixed_asset():
    Invoice = Model.get('account.invoice')
    Asset = Model.get('account.asset')
    vehicle = one('product.product', [('name', 'like', 'Field vehicle%')])
    supplier = one('party.party', [('name', 'like', 'Nile Motors%')])
    inv = Invoice(type='in', party=supplier, invoice_date=d(3, 2),
        reference='NM-VEH-2026-003', description='Toyota-class 4x4 field '
        'vehicle for Bor field office (FICTIONAL)')
    line = inv.lines.new()
    line.product = vehicle
    line.quantity = 1
    line.unit_price = D('38000')
    dims_for(line.analytic_accounts, ['GR-FCF-01/BL4', 'FCF', 'BOR', 'LOG',
            'A1.1', 'R-DIR'])
    inv.save()
    inv.click('validate_invoice')
    approve_post(inv)
    print(f'Vehicle invoice {inv.number} after FM + ED approval: {inv.state}')
    pm = one('account.invoice.payment.method', [('name', '=',
                'Pay from Bank USD')])
    pay = inv.click('pay')
    pay.form.payment_method = pm
    pay.form.date = d(3, 5)
    pay.form.amount = inv.amount_to_pay
    pay.execute('choice')
    inv.reload()
    il, = inv.lines
    asset = Asset(product=vehicle, supplier_invoice_line=il)
    asset.residual_value = D('8000')
    asset.save()
    asset.click('create_lines')
    asset.click('run')
    asset.reload()
    print(f'Asset {asset.number}: value {asset.value}, residual '
        f'{asset.residual_value}, {len(asset.lines)} monthly lines '
        f'{asset.start_date}..{asset.end_date}, state {asset.state}, '
        f'analytic={[e.account.code for e in asset.analytic_accounts]}')
    cm = Wizard('account.asset.create_moves')
    cm.form.date = d(11, 30)
    cm.execute('create_moves')
    asset.reload()
    posted = [l for l in asset.lines if l.move]
    print(f'Depreciation moves created up to 30 Nov: {len(posted)} '
        f'(monthly {posted[0].depreciation if posted else "-"}), '
        f'accumulated {posted[-1].accumulated_depreciation if posted else 0}')
    return inv, asset


def procurement():
    Req = Model.get('purchase.requisition')
    PR = Model.get('purchase.request')
    Purchase = Model.get('purchase.purchase')
    Shipment = Model.get('stock.shipment.in')
    Move = Model.get('stock.move')
    Invoice = Model.get('account.invoice')
    pm_emp = one('company.employee', [('party.name', 'like', 'Grace Kiden%')])
    seed = one('product.product', [('name', '=', 'Indigenous tree seedlings')])
    supplier = one('party.party', [('name', 'like', 'Bor Seedlings%')])
    wh, = Model.get('stock.location').find([('code', '=', 'WH')])
    req = Req(description='PR-2026-031 Seedlings for 2nd planting season '
        '(GR-GHF-02, FICTIONAL)', employee=pm_emp, supply_date=d(8, 15),
        warehouse=wh)
    rl = req.lines.new()
    rl.product = seed
    rl.description = 'Indigenous tree seedlings'
    rl.quantity = 8000
    rl.unit_price = D('0.45')
    rl.supplier = supplier
    req.click('wait')
    req.click('approve')
    pr, = PR.find([('state', '=', 'draft'), ('product', '=', seed.id)])
    Wizard('purchase.request.create_purchase', [pr])
    po, = Purchase.find([('state', '=', 'draft')])
    po.purchase_date = d(8, 1)
    po.invoice_method = 'fulfillment'  # invoice only for goods received
    for line in po.lines:
        dims_for(line.analytic_accounts, ['GR-GHF-02/BL3', 'GHF', 'BOR',
                'PRG', 'A2.1', 'R-DIR'])
    po.save()
    po.click('quote')
    po.click('confirm')
    po.reload()
    print(f'Requisition -> PO {po.number}: state {po.state}, '
        f'total {po.total_amount}, invoice method {po.invoice_method}')
    # Goods received note
    moves = [m for m in po.moves]
    grn = Shipment(supplier=supplier, effective_date=d(8, 12),
        reference='GRN-0812')
    for m in moves:
        incoming = Move(m.id)
        incoming.quantity = 8000
        grn.incoming_moves.append(incoming)
    grn.save()
    grn.click('receive')
    grn.click('do')
    grn.reload()
    print(f'Goods received note {grn.number}: state {grn.state}')
    po.reload()
    print(f'Invoices on PO after receipt: {len(po.invoices)}')
    inv, = po.invoices
    inv.invoice_date = d(8, 14)
    inv.reference = 'BSC-2026-077'
    inv.save()
    inv.click('validate_invoice')
    approve_post(inv)
    print(f'PO invoice {inv.number} generated from receipt: '
        f'{inv.total_amount} {inv.state}; shipment state={po.shipment_state}, '
        f'invoice state={po.invoice_state}')
    return po, grn, inv


def bank_statement():
    """Bank USD statement for March: matches 2 posted payments plus bank
    charges; validated (balance) and posted -> reconciliation."""
    Statement = Model.get('account.statement')
    SJ = Model.get('account.statement.journal')
    Line = Model.get('account.statement.line')
    Invoice = Model.get('account.invoice')
    sj, = SJ.find([('name', '=', 'Statement - Bank USD')])
    bank = sj.account
    # open invoice to settle through the statement
    jss = one('account.invoice', [('reference', '=', 'JSS-7781')])
    st = Statement(name='BANK-USD-2026-04 (FICTIONAL)', journal=sj,
        date=d(4, 30))
    st.start_balance = D('0')
    l1 = st.lines.new()
    l1.number = 'TRX-0416'
    l1.date = d(4, 16)
    l1.amount = -D('500')
    l1.party = jss.party
    l1.related_to = jss
    l2 = st.lines.new()
    l2.number = 'CHG-0430'
    l2.date = d(4, 30)
    l2.amount = -D('35')
    l2.account = one('account.account', [('code', '=', '5.3.07')])
    l2.description = 'Monthly bank charges'
    st.end_balance = D('-535')
    st.save()
    st.click('validate_statement')
    st.click('post')
    st.reload()
    jss.reload()
    print(f'Statement {st.name}: state {st.state}; JSS-7781 now {jss.state}')
    return st


def attachments():
    """Attach supporting documents (generated placeholder files)."""
    Attachment = Model.get('ir.attachment')
    targets = [
        ('account.invoice', [('reference', '=', 'NM-VEH-2026-003')],
            'supplier_invoice_NM-VEH-2026-003.pdf'),
        ('account.invoice', [('reference', '=', 'BSC-2026-077')],
            'delivery_note_GRN-0812.pdf'),
        ('account.move', [('description', 'like', 'LIQ-001%')],
            'liquidation_receipts_LIQ-001.pdf'),
        ('account.asset', [], 'vehicle_logbook_and_custodian_form.pdf'),
        ]
    n = 0
    for model, dom, fname in targets:
        rec = Model.get(model).find(dom)[0]
        body = (b'%PDF-1.4\n% FICTIONAL demo supporting document: '
            + fname.encode() + b'\n%%EOF\n')
        att = Attachment(name=fname, resource=rec, type='data', data=body,
            description='FICTIONAL supporting evidence for demo')
        att.save()
        n += 1
    print(f'Attachments created: {n}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', '--config', required=True)
    ap.add_argument('-d', '--database', required=True)
    a = ap.parse_args()
    CFG['_db'] = a.database
    CFG['_conf'] = os.path.expanduser(a.config)
    pconfig.set_trytond(database=a.database, config_file=CFG['_conf'])
    cfg = pconfig.get_config()
    cfg._context = Model.get('res.user').get_preferences(True, {})
    fixed_asset()
    procurement()
    bank_statement()
    attachments()


if __name__ == '__main__':
    main()
