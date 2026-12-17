#!/usr/bin/env python3
"""DEMONSTRATION ONLY: create the E-CASS demo users with generated passwords.

Never run this on a production database. Requires setup_roles_and_controls.py
to have been run first (it creates the business roles used here).

    python create_demo_users.py -c trytond.conf -d ecass_demo_80 \
        --out ~/tryton-dev-80/etc/demo_users.txt --i-understand-this-is-a-demo

Writes a tab-separated file (login, password, role, name), mode 600.
Re-running rotates the passwords of existing demo users.
"""
import argparse
import os
import secrets
import string
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tryton import transaction  # noqa: E402

# login, display name, role, employee (existing party name prefix or new)
USERS = [
    ('demo_admin', 'Demo System Administrator', 'System Administrator', None),
    ('demo_finance_manager', 'Amina Lado (Demo Finance Manager)',
        'Finance Manager', 'Amina Lado Demo'),
    ('demo_accountant', 'Deng Mabior (Demo Accountant)',
        'Finance Officer / Accountant', 'Deng Mabior Demo'),
    ('demo_project_manager', 'Grace Kiden (Demo Project Manager)',
        'Project Manager', 'Grace Kiden Demo'),
    ('demo_budget_officer', 'Rebecca Ajak (Demo Budget Officer)',
        'Budget Officer', 'Rebecca Ajak Demo (Budget Officer, FICTIONAL)'),
    ('demo_approver', 'Peter Wani (Demo Approving Officer)',
        'Approving Officer', 'Peter Wani Demo'),
    ('demo_procurement', 'Mary Akech (Demo Procurement Officer)',
        'Procurement Officer', 'Mary Akech Demo'),
    ('demo_hr', 'Samuel Garang (Demo HR & Payroll Officer)',
        'HR & Payroll Officer',
        'Samuel Garang Demo (HR & Payroll Officer, FICTIONAL)'),
    ('demo_auditor', 'Demo External Auditor', 'Auditor (read-only)', None),
    ('demo_management', 'Esther Nyandeng (Demo Deputy Director)',
        'Senior Management (read-only)',
        'Esther Nyandeng Demo (Deputy Director, FICTIONAL)'),
    ('demo_field_officer', 'Joseph Loku (Demo Field Officer, Bor)',
        'Field Office Officer', 'Joseph Loku Demo'),
    ]

ALPHABET = string.ascii_letters + string.digits + '-_.!'


def gen_password(n=20):
    while True:
        p = ''.join(secrets.choice(ALPHABET) for _ in range(n))
        if (any(c.islower() for c in p) and any(c.isupper() for c in p)
                and any(c.isdigit() for c in p)
                and any(c in '-_.!' for c in p)):
            return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', dest='config', required=True)
    ap.add_argument('-d', dest='database', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--i-understand-this-is-a-demo', action='store_true')
    a = ap.parse_args()
    if not a.i_understand_this_is_a_demo:
        sys.exit('Refusing: demo users must never be created in production. '
            'Pass --i-understand-this-is-a-demo for a demo database.')
    if 'prod' in a.database.lower():
        sys.exit('Refusing: database name looks like production.')
    rows = []
    with transaction(a.database, os.path.expanduser(a.config)) as (pool, t):
        User = pool.get('res.user')
        Role = pool.get('res.role')
        UserRole = pool.get('res.user.role')
        Employee = pool.get('company.employee')
        Party = pool.get('party.party')
        Company = pool.get('company.company')
        company, = Company.search([], limit=1)
        for login, name, role_name, emp in USERS:
            role, = Role.search([('name', '=', role_name)])
            employee = None
            if emp:
                found = Employee.search([('party.name', 'like', emp + '%')])
                if found:
                    employee = found[0]
                else:
                    party, = Party.create([{'name': emp}])
                    employee, = Employee.create([{
                                'party': party.id, 'company': company.id}])
            password = gen_password()
            values = {
                'name': name, 'login': login, 'password': password,
                'company': company.id, 'companies': [('add', [company.id])],
                'active': True,
                }
            if employee:
                values['employees'] = [('add', [employee.id])]
                values['employee'] = employee.id
            users = User.search([('login', '=', login)])
            if users:
                user, = users
                User.write([user], values)
            else:
                user, = User.create([values])
            if not UserRole.search([('user', '=', user.id),
                        ('role', '=', role.id)]):
                UserRole.create([{'user': user.id, 'role': role.id}])
            User.sync_roles([user])
            rows.append((login, password, role_name, name))
            print(f'{login:22} {role_name}')
    path = os.path.expanduser(a.out)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write('# FICTIONAL demo users (DEMONSTRATION ONLY). login\tpassword'
            '\trole\tname\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    os.chmod(path, 0o600)
    print(f'credentials written to {path} (mode 600)')


if __name__ == '__main__':
    main()
