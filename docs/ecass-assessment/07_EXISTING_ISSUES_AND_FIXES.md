# 07 — Existing Issues and Fixes

Scope: problems found while installing, configuring, demonstrating and testing Tryton `main` (series 8.3, HEAD `26d568df5d`) on macOS. **No Tryton core source file was modified.** Fixes are configuration, operating procedure, or local scripts outside core. "Upstream" means a defect that should be reported to the Tryton project.

Severity: **H** = blocks a requirement or risks data integrity · **M** = workaround needed or a security hardening gap · **L** = cosmetic / dev-only.

## 1. Summary

| ID | Issue | Area | Sev. | Fixed? | How |
|---|---|---|---|---|---|
| ISS-01 | Email validator rejects `.example` admin email; interactive prompt then hits EOF | Install | L | Yes (procedure) | `--email ""` |
| ISS-02 | `trytond-admin` initialises the DB **before** prompting for the admin email; an aborted prompt leaves a DB without an admin user | Install / upstream | M | Yes (procedure) | `trytond-admin --administrator --password --email ""` |
| ISS-03 | Universal chart of accounts: some accounts typed inconsistently (accumulated depreciation as a plain asset; accrued liabilities) | Accounting config / upstream | M | Yes (demo config) | New account types assigned in demo script |
| ISS-04 | `project_disbursement` first activation: warning *Unable to set NOT NULL* on a new column | Upgrade | L | Yes | Re-run `-u project_disbursement` |
| ISS-05 | `trytond-cron` spawn workers survive when the parent is killed on macOS and keep DB connections | Ops | L | Yes (script) | `stop.sh` kills children (`pkill -P`) + orphan safety net |
| ISS-06 | Currency / country import scripts not on `PATH` when modules are symlinked; need `pycountry` | Install | L | Yes | `python -m trytond.modules.currency.scripts.import_currencies`; `pip install pycountry` |
| ISS-07 | PDF output needs LibreOffice; macOS binary not on `PATH` | Reporting | M | Yes | LibreOffice cask + full path in `[report] convert_command` |
| ISS-08 | Text reports (trial balance, GL…) cannot be produced as XLSX | Reporting | M | No (gap) | Use the list *Export...* action (CSV) or custom reports (CM-07) |
| ISS-09 | Core test `test_sequence_wrong_format` fails on macOS | Core / platform | L | Not changed | Documented; patch proposed below |
| ISS-10 | Sao uses Bootstrap 3.4.1 (end of life); `npm audit` 2 moderate, no fix | Frontend security | M | No | Accept for now; track upstream |
| ISS-11 | Session tokens stored in plaintext in `ir_session` | Security | M | No | DB access control, encryption at rest; upstream request |
| ISS-12 | No security headers (CSP, X-Frame-Options, HSTS, Referrer-Policy) from trytond | Security | M | No (production design) | Add at reverse proxy (doc 13) |
| ISS-13 | `[database] list = True` exposes DB names on the login screen | Security | L (dev) / M (prod) | Dev only | Set `list = False` in production |
| ISS-14 | Model access is default-allow when a model has no access rule | Security | M | No | Role design + review of access matrix (CM-11) |
| ISS-15 | No SSP exchange-rate feed (only ECB, which has no SSP) | FX | M | No | Manual entry or custom Bank of South Sudan import (CM-12) |
| ISS-16 | Local PostgreSQL `pg_hba.conf` uses `trust` for localhost | Local env | L (dev) | Not changed | Pre-existing machine setting; not used in production |
| ISS-17 | Duplicate-invoice check is a warning that users can bypass | Controls | M | No | Configurable restriction or CM-13 |
| ISS-18 | Accounts under a typed parent must share its type (domain error on re-typing) | Accounting config | L | Yes | Re-type parent+children in one save; untyped group for 2.5.x |
| ISS-19 | Purchase `invoice_method = 'shipment'` (older docs) does not exist in 8.x | Docs | L | Yes | Use `fulfillment` |
| ISS-20 | **8.0 LTS only:** 8.0.17 backported "only administrators may run wizards without a model or groups" (#15205) but not main's data change giving module wizards a model/group (b8170d3b98). Non-admin accountants cannot reverse moves, reconcile, unreconcile, open journals, copy budgets (20 wizards) | Upgrade / upstream | **H** | Yes (data) | `scripts/fix_80_wizard_access.py` applies main's model/group values as data; re-run after any `-u` of account modules. Report upstream before go-live |
| ISS-21 | **8.0 LTS only:** Sao 8.0 `npm install` fails (grunt-po2json peer requires grunt ~0.4) | Build | L | Yes | `npm install --legacy-peer-deps` (build tooling only) |

## 2. Details

### ISS-01 / ISS-02 — administrator creation
*Symptom.* `trytond-admin -d ecass_demo --all` asked for the admin email; `admin@ecass.example` was rejected by `email-validator` (reserved TLD), and the next prompt read EOF. The database tables were created, but there was **no `admin` user**.
*Root cause.* In `trytond/admin.py` the database is initialised first and the admin user is set up after interactive prompts; failure leaves a half-done state.
*Fix.* `TRYTONPASSFILE=… trytond-admin -c … -d ecass_demo --administrator --password --email ""`. Verified: admin login works.
*Upstream suggestion.* Collect and validate the admin email/password before initialising.

### ISS-03 — Universal chart type defects
*Symptom.* Accumulated depreciation accounts 1.6.0–1.6.2 carry a normal fixed-asset type, and accrued liabilities 2.2.1 were not typed for presentation. A scan found 16 of 135 type assignments that look inconsistent; the definite ones are 1.6.0/1.6.1/1.6.2 and 2.2.1. 6.3.x is ambiguous (upstream tests use 6.3.6 as a tax account), so it was left alone.
*Fix (configuration only).* `build_ngo_demo.py` creates the types *Accumulated Depreciation (contra-asset)* and *Accrued Liabilities (incl. payroll)* and assigns them. Balance-sheet totals verified afterwards (T09: BS net 181,863.30 = −IS).
*Note.* For a real implementation, ECASS should get an NGO-specific chart designed with its accountant, not the Universal chart.

### ISS-04 — project_disbursement NOT NULL warning
First activation logged *Unable to set not null on column disbursement_sequence*. Re-running `trytond-admin -u project_disbursement` completed the migration; the column is now NOT NULL and no warning remains. Logged in `logs/fix_disb_*.log`.

### ISS-05 — orphaned cron workers
Killing `trytond-cron` by PID left its worker processes connected to PostgreSQL, which blocked `dropdb`. I stopped only processes I had started (two worker PIDs). `stop.sh` now stops children first and checks for orphans; `run_verification.sh` stops services before recreating `ecass_test`.

### ISS-07 / ISS-08 — reporting formats
PDF works with LibreOffice (trial balance PDF 309 KB in `evidence/`). Requesting `xlsx` for the trial balance returned ODT, because the templates are text documents (`.fodt`) and cannot convert to a spreadsheet (T10 = PARTIAL). Excel output for donor reports needs spreadsheet templates (`.fods`) or a custom export (CM-07).

### ISS-09 — macOS strftime
`test_sequence_wrong_format` (in `ir/sequence.py`, `_convert_substitution_key`) checks whether `strftime` returns the format unchanged to detect an invalid key. On macOS `strftime('%K')` returns `'K'`, not `'%K'`, so invalid prefixes/suffixes are accepted on macOS. Linux behaves as expected, so production is unaffected. Proposed upstream patch: validate keys against an allow-list instead of relying on libc behaviour. Not applied (no core changes).

### ISS-10 to ISS-14 — security
Covered in detail in doc 12. All are *verified by inspection or test*; none was "fixed" by disabling a control.

### ISS-15 — SSP rates
`currency_rate` cron sources: ECB only (no SSP). The demo uses fictional manually entered SSP rates. Also see T08c: an administrator can overwrite a historical rate and no history of the old value is kept (only `ir.model.log` with field names).

### ISS-17 — duplicate invoice
Entering the same supplier + reference within ±60 days raises `InvoiceSimilarWarning` (T16 PASS), but the user can tick "always ignore". Hard blocking needs a custom constraint (CM-13).

### ISS-20 — 8.0 wizard access regression
Found when the verification suite was re-run on 8.0 LTS: T04 failed with *You are not allowed to execute wizard "account.move.cancel"* for the Finance Manager. In `trytond/wizard/wizard.py` (8.0.17) a non-admin user is refused when the wizard action has neither a model nor groups. In `modules/account/move.xml` on 8.0, `act_cancel_moves` and 19 other finance/stock wizards have neither; on `main` they received them in b8170d3b98, which was not backported. A direct test confirmed `fin.manager` was refused *Reconcile Lines*, *Reconcile* and *Open Journal*. The fix script writes the same values main uses (`act_open_journal`, absent on main, gets the accountant group). After the fix, `logistics` is still refused *Reconcile Lines*, so it restores the intended access and does not open anything up. Because the records come from module XML, a module update reverts them; production should carry this as a small module (or an upstream backport), not a manual step.

ISS-02 and ISS-04 do not apply to 8.0: there the admin is created during `--all` from `TRYTONPASSFILE`, and `project_disbursement` does not exist in 8.0.

## 3. Issues in the demo build (my own scripts, fixed)

| Problem | Fix |
|---|---|
| Statement journal needed `type = 'statement'` | Separate statement journals created |
| `admin` could not post invoices after rules were added | Correct behaviour; phase 2 posts as fin.manager / exec.director |
| Grant income tagged to an expense budget line gave BvA −937% | Added `/INC` income nodes |
| Test lockout of `auditor` (T20) broke T22 | T20 uses a dedicated `bruteforce.target` user |
| proteus re-initialises the Pool on each new config | All per-user configs created up front |
| Test dump accidentally written into `docs/` | Moved to `~/tryton-dev/backups/` |

## 4. Not issues (expected behaviour confirmed)

- Users without accounting groups cannot read journal entries (T13) — correct least-privilege behaviour, but the auditor role must be designed.
- Unscoped attachment search refused (T15) — good: attachments inherit the parent record's access.
- Login rate-limiting returns HTTP 429 after 5 failures (T20).
