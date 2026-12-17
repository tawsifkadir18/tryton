#!/usr/bin/env python3
"""Production-safe, idempotent configuration of E-CASS business roles and
approval rules. Creates NO users and NO demonstration data.

    python setup_roles_and_controls.py -c trytond.conf -d DATABASE \
        [--threshold-usd 5000] [--threshold-ssp 25000000]

Requires the ecass_controls module to be activated.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trytond.pyson import And, Equal, Eval, Greater, Or, PYSONEncoder

from _tryton import transaction  # noqa: E402

ROLES = {
    'System Administrator': [
        'res.group_admin', 'company.group_company_admin'],
    'Finance Manager': [
        'account.group_account', 'account.group_account_admin',
        'account_statement.group_statement',
        'account_payment.group_payment_approval',
        'currency.group_currency_admin', 'analytic_account.group_analytic_admin',
        'party.group_party_admin', 'bank.group_bank_admin',
        'ecass_controls.group_management'],
    'Finance Officer / Accountant': [
        'account.group_account', 'account_statement.group_statement',
        'account_payment.group_payment',
        'document_incoming.group_document_incoming'],
    'Project Manager': [
        'project.group_project_admin', 'timesheet.group_timesheet_admin',
        'purchase_requisition.group_purchase_requisition',
        'ecass_controls.group_management'],
    'Budget Officer': [
        'account_budget.group_budget', 'ecass_controls.group_management'],
    'Approving Officer': [
        'ecass_controls.group_invoice_approver',
        'account_payment.group_payment_approval',
        'purchase_requisition.group_purchase_requisition_approval',
        'ecass_controls.group_management'],
    'Procurement Officer': [
        'purchase.group_purchase', 'purchase_request.group_purchase_request',
        'purchase_amendment.group_purchase_amendment', 'stock.group_stock',
        'product.group_product_admin'],
    'HR & Payroll Officer': [
        'company.group_employee_admin', 'attendance.group_attendance_admin',
        'timesheet.group_timesheet_admin'],
    'Auditor (read-only)': ['ecass_controls.group_auditor'],
    'Senior Management (read-only)': ['ecass_controls.group_management'],
    'Field Office Officer': [
        'purchase_requisition.group_purchase_requisition',
        'ecass_controls.group_field_office'],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', dest='config', required=True)
    ap.add_argument('-d', dest='database', required=True)
    ap.add_argument('--threshold-usd', default='5000')
    ap.add_argument('--threshold-ssp', default='25000000')
    a = ap.parse_args()
    with transaction(a.database, a.config) as (pool, t):
        Data = pool.get('ir.model.data')
        Role = pool.get('res.role')
        Button = pool.get('ir.model.button')
        Rule = pool.get('ir.model.button.rule')
        Currency = pool.get('currency.currency')
        gid = lambda x: Data.get_id(*x.split('.'))  # noqa: E731

        for name, groups in ROLES.items():
            ids = [gid(g) for g in groups]
            roles = Role.search([('name', '=', name)])
            if roles:
                Role.write(roles, {'groups': [('add', ids)]})
                current = {g.id for g in roles[0].groups}
                extra = current - set(ids)
                if extra:
                    Role.write(roles, {'groups': [('remove', list(extra))]})
            else:
                Role.create([{'name': name, 'groups': [('add', ids)]}])
            print(f'role {name}: {len(ids)} groups')

        fm = gid('account.group_account_admin')
        approver = gid('ecass_controls.group_invoice_approver')
        usd, = Currency.search([('code', '=', 'USD')])
        ssp = Currency.search([('code', '=', 'SSP')])
        self_ = Eval('self', {})
        big = Or(
            And(Equal(self_.get('currency', 0), usd.id),
                Greater(self_.get('total_amount', 0),
                    float(a.threshold_usd), True)),
            *([And(Equal(self_.get('currency', 0), ssp[0].id),
                    Greater(self_.get('total_amount', 0),
                        float(a.threshold_ssp), True))] if ssp else []))
        enc = PYSONEncoder().encode
        rules = {
            ('account.invoice', 'post'): [
                ('Four-eyes: two different people must press Post', 2,
                    None, None),
                ('The Finance Manager must be one of the approvers', 1, fm,
                    None),
                (f'Invoices >= {a.threshold_usd} USD / {a.threshold_ssp} SSP '
                    'also need the Approving Officer', 1, approver, enc(big)),
                ],
            ('account.invoice', 'cancel'): [
                ('Cancelling an invoice needs two different people', 2, None,
                    None),
                ('The Finance Manager must approve the cancellation', 1, fm,
                    None),
                ],
            ('account.payment', 'approve'): [
                ('Dual signatories: two different payment approvers', 2,
                    None, None),
                ],
            ('account.statement', 'post'): [
                ('Bank statement posting needs two different people', 2,
                    None, None),
                ('The Finance Manager must be one of them', 1, fm, None),
                ],
            ('account.move', 'post'): [
                ('Maker-checker: two different people must press Post', 2,
                    None, None),
                ('The Finance Manager must be one of the approvers', 1, fm,
                    None),
                ],
            }
        for (model, name), specs in rules.items():
            button, = Button.search([('model', '=', model),
                    ('name', '=', name)])
            Rule.delete(Rule.search([('button', '=', button.id)]))
            Rule.create([{'button': button.id, 'description': d,
                        'number_user': n, 'group': g, 'condition': c}
                    for d, n, g, c in specs])
            print(f'button rules {model}.{name}: {len(specs)}')


if __name__ == '__main__':
    main()
