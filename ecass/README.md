# E-CASS extension of Tryton ERP 8.0 LTS

This folder holds everything E-CASS-specific in this repository. The rest of the
repository is the unmodified upstream Tryton source. No core Tryton file is
changed; all customisation uses Tryton's supported extension mechanisms (a
separate module, XML data and scripts).

| Path | What it is |
|---|---|
| `modules/ecass_controls/` | Tryton module (GPL-3.0-or-later). It adds 4 groups (Auditor, Management, Invoice Approver, Field Office), read-only access for auditors and management, and wizard access groups. It also restricts the Pay wizard to the Finance Manager and adds financial controls C1–C5. See below. |
| `scripts/setup_roles_and_controls.py` | Creates the 11 roles and the approval (button) rules. It creates no users, so it is safe for production. |
| `scripts/create_demo_users.py` | **Demo only.** Creates fictional demo users. Refuses database names containing `prod`. |
| `scripts/build_demo_history.py` | **Demo only.** Builds fictional NGO transaction history and dashboards. |
| `scripts/retire_users.py` | Retires accounts: deactivates them, removes passwords and groups, and revokes sessions. History is kept. Works on 8.0 and 8.3. |
| `scripts/verify_roles_security.py` | Role and security tests R01–R14, run against a disposable database copy. |
| `deploy/` | Production Docker stack (Caddy, Tryton, cron, PostgreSQL 16, encrypted backups), the `ecassctl` control script, and acceptance tests in `deploy/tests/test_stack.py`. |

## Controls in `ecass_controls`

| Control | Effect |
|---|---|
| C1 | Editing a draft or validated invoice or journal entry (or its lines) clears all approvals already given. |
| C2 | A reversal created by "Cancel moves" stays in draft and needs the normal two-person posting. |
| C3 | Attachments and notes on posted, paid or cancelled records are locked. New ones can still be added. |
| C4 | An exchange rate used by posted entries cannot be changed, deleted or back-dated. |
| C5 | Analytic coding of posted lines is locked. |

## Quick start: production-style stack

```sh
cd ecass/deploy
cp .env.example .env && chmod 600 .env   # set ECASS_DOMAIN, binds, sizing
./ecassctl init-secrets                  # secrets/ (mode 600, never committed)
./ecassctl build
./ecassctl init-db                       # no demo users are created
./ecassctl up && ./ecassctl check
python3 tests/test_stack.py --out /tmp/stack.json   # safe acceptance tests
```

For a local test, set `ECASS_DOMAIN=localhost`, `HTTP_BIND=127.0.0.1:8088` and
`HTTPS_BIND=127.0.0.1:8443`. The full procedure covers DNS/TLS, firewall,
backups, restore, rollback, updates and monitoring. It is in the Production
Deployment Guide, which is delivered separately.

## Never commit

The following must never be committed:
- `.env`
- `deploy/secrets/*` (except its README)
- `deploy/backups/`
- database dumps
- `*.pass` files
- demo credential files (`demo_users*.txt`, `DEMO_USER_CREDENTIALS*.txt`)
- the `delivery/` folder

The `.gitignore` files at the repository root and in this folder enforce
this. Demonstration credentials must never be used in production.

## Known limitations

These are not provided today:
- budget enforcement at posting;
- payroll;
- staff advances;
- a grant register;
- donor report templates;
- direct XLSX report output;
- MFA.

These need the custom modules described in the project roadmap. Using Tryton
does not by itself make reporting compliant with IFRS, IPSAS or South Sudan
statutory requirements.
