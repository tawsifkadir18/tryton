#!/usr/bin/env python3
"""Retire user accounts without losing audit history.

Tryton forbids deleting users (financial records, logs and approvals keep a
reference to them), so each account is DEACTIVATED and its access revoked:
password and reset token cleared, groups and roles removed, open sessions,
application (API) keys and registered devices deleted. Login attempts and
the audit log are kept.

Refuses to run unless at least one other ACTIVE user holds the
Administration group, so administrative access is never lost.

    python retire_users.py -c trytond.conf -d DB --logins admin fin.officer ...
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tryton import transaction  # noqa: E402

PROTECTED = {'root'}  # internal system account (id 0), never touched


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-c', dest='config', required=True)
    ap.add_argument('-d', dest='database', required=True)
    ap.add_argument('--logins', nargs='+', required=True)
    a = ap.parse_args()
    logins = [l for l in a.logins if l not in PROTECTED]
    with transaction(a.database, os.path.expanduser(a.config)) as (pool, t):
        User = pool.get('res.user')
        try:
            UserRole = pool.get('res.user.role')   # user_role module
        except KeyError:
            UserRole = None
        Session = pool.get('ir.session')
        Application = pool.get('res.user.application')
        Device = pool.get('res.user.device')
        Data = pool.get('ir.model.data')
        # Tryton <= 8.0: membership of res.group_admin; Tryton 8.2+: the
        # res.user "administrator" flag.
        has_flag = 'administrator' in User._fields
        admin_domain = ([('administrator', '=', True)] if has_flag
            else [('groups', '=', Data.get_id('res', 'group_admin'))])
        with t.set_context(active_test=False):
            users = User.search([('login', 'in', logins)])
        remaining_admins = User.search([
                ('login', 'not in', logins),
                ('active', '=', True),
                ] + admin_domain)
        if not remaining_admins:
            sys.exit('Refusing: no other active administrator would remain.')
        print('administrators kept:', [u.login for u in remaining_admins])
        for user in users:
            if UserRole:
                UserRole.delete(UserRole.search([('user', '=', user.id)]))
            sessions = Session.search([('create_uid', '=', user.id)])
            apps = Application.search([('user', '=', user.id)])
            devices = Device.search([('login', '=', user.login)])
            Session.delete(sessions)
            Application.delete(apps)
            Device.delete(devices)
            values = {
                'active': False,
                'password_hash': None,
                'password_reset': None,
                'groups': [('remove', [g.id for g in user.groups])],
                }
            if has_flag:
                values['administrator'] = False
            User.write([user], values)
            print(f'retired {user.login}: sessions={len(sessions)} '
                f'api_keys={len(apps)} devices={len(devices)}')


if __name__ == '__main__':
    main()
