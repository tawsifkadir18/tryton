#!/usr/bin/env python3
"""Tryton 8.0 LTS workaround for ISS-20 (see 07_EXISTING_ISSUES_AND_FIXES.md).

8.0.17 backported "Only permit administrators to execute wizards without
models or groups" (#15205, 5ad6f90844) but not the companion data change
"Add model or groups to wizards to restrict execution" (b8170d3b98 on main).
Without it, non-admin accountants cannot reverse moves, reconcile, etc.

This script applies, as DATA only (no code change), the same model / group
values that main defines for those wizards. Re-run it after any
`trytond-admin -u account ...` because a module update resets XML records.

    python fix_80_wizard_access.py -c ~/tryton-dev-80/etc/trytond.conf -d ecass_demo_80
"""
import argparse

from proteus import config as pconfig

# (module, xml id) -> (model, group xml id); values mirror main (b8170d3b98)
FIX = {
    ('account', 'act_balance_non_deferral'): (None, 'account.group_account_admin'),
    ('account', 'act_cancel_moves'): ('account.move', None),
    ('account', 'act_create_periods'): ('account.fiscalyear', None),
    ('account', 'act_general_ledger_account_party_open'): (
        'account.general_ledger.account.party', None),
    ('account', 'act_group_lines_wizard'): ('account.move.line', None),
    ('account', 'act_move_template_create'): (None, 'account.group_account'),
    # no counterpart on main (wizard reworked there): accountant group
    ('account', 'act_open_journal'): (None, 'account.group_account'),
    ('account', 'act_reconcile'): (None, 'account.group_account'),
    ('account', 'act_reconcile_lines'): (None, 'account.group_account'),
    ('account', 'act_unreconcile_lines'): (None, 'account.group_account'),
    ('account', 'wizard_create_chart'): (None, 'account.group_account_admin'),
    ('account', 'wizard_tax_test'): (None, 'account.group_account'),
    ('account', 'wizard_update_chart'): (None, 'account.group_account_admin'),
    ('account_budget', 'wizard_budget_copy'): ('account.budget', None),
    ('account_budget', 'wizard_budget_line_create_periods'): (
        'account.budget.line', None),
    ('account_invoice', 'wizard_payment_term_test'): (
        None, 'account.group_account'),
    ('account_statement', 'act_reconcile'): ('account.statement', None),
    ('analytic_budget', 'wizard_budget_copy'): (
        'analytic_account.budget', None),
    ('stock', 'wizard_open_product_quantities_by_warehouse'): (
        None, 'stock.group_stock'),
    ('stock', 'wizard_open_product_quantities_by_warehouse_move'): (
        None, 'stock.group_stock'),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', dest='config', required=True)
    ap.add_argument('-d', dest='database', required=True)
    a = ap.parse_args()
    pconfig.set_trytond(database=a.database, config_file=a.config)
    from trytond.pool import Pool
    from trytond.transaction import Transaction
    with Transaction().start(a.database, 0, readonly=False):
        pool = Pool()
        Data = pool.get('ir.model.data')
        Wizard = pool.get('ir.action.wizard')
        Action = pool.get('ir.action')
        for (module, fs_id), (model, group) in FIX.items():
            try:
                wiz = Wizard(Data.get_id(module, fs_id))
            except KeyError:
                print(f'skip {module}.{fs_id} (module not activated)')
                continue
            if model and wiz.model != model:
                Wizard.write([wiz], {'model': model})
            if group:
                gid = Data.get_id(*group.split('.'))
                if gid not in [g.id for g in wiz.action.groups]:
                    Action.write([wiz.action], {'groups': [('add', [gid])]})
            print(f'{module}.{fs_id}: model={model} group={group}')
        Transaction().commit()


if __name__ == '__main__':
    main()
