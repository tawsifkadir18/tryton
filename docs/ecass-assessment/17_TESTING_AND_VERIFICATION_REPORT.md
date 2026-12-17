# 17 — Testing and Verification Report

Test date: 15 Dec 2026. Environment: macOS (Apple Silicon), Python 3.13.7, PostgreSQL 16, Tryton `main` 8.3 dev (HEAD `26d568df5d`), 55 modules, database **`ecass_test`** (a fresh copy of the demo restored from `ecass_demo_ngo_built.dump` before every run; the script refuses to run on `ecass_demo`).

Three kinds of evidence:

1. **Scenario verification** (29 checks, my script `scripts/verify_scenarios.py`): business and security behaviour exercised as real users over proteus and HTTP JSON-RPC. Results are in `evidence/verification_results.json`.
2. **Upstream automated tests**: the core `trytond` suite and the test suites of the main finance modules, run unchanged.
3. **Dependency audits**: `pip-audit`, `npm audit`.

How to re-run: `~/tryton-dev/bin/run_verification.sh` (stops services, recreates `ecass_test`, starts services, runs the script). Logs: `~/tryton-dev/logs/verify.log`.

## 1. Summary

| Category | Result |
|---|---|
| Scenario checks | **22 PASS · 1 PARTIAL · 6 GAP-CONFIRMED · 0 FAIL** (29 checks) |
| `trytond` core tests | 2,128 run · **1 failure** (macOS-specific, ISS-09) · 47 skipped |
| Finance module tests (11 modules) | 442 run · **1 failure** (`account_invoice` scenario depending on the external EU VIES service) |
| `pip-audit` | No known vulnerabilities |
| `npm audit` (Sao) | 2 moderate (Bootstrap 3.4.1 EOL), no fix available |

"GAP-CONFIRMED" means the test was **designed to prove a missing capability** and proved it. These are not software defects; they are features Tryton does not have, and each maps to a custom module in doc 11. "PARTIAL" means part of the expected outcome was achieved.

## 2. Scenario verification results

| ID | Check | Expected | Actual (from the run) | Result |
|---|---|---|---|---|
| T01 | Balanced manual journal: maker-checker posting | Draft after the maker clicks Post (rule needs 2 distinct users); posted after a second user clicks | after maker=draft, maker again=draft, after checker=posted, number=30 | **PASS** |
| T02 | Unbalanced journal entry is rejected at posting | Server raises "you must balance all its lines" and move stays draft | state=draft; error="To post move "(78)", you must balance all its lines debits and credits." | **PASS** |
| T03 | Posted entries cannot be edited or deleted | Write and delete on a posted move are refused by the server | write refused: You are not allowed to modify the field "Description" in record "30" of "Account Move".; delete refused: You cannot modify posted move "30". | **PASS** |
| T04 | Reversal of a posted entry (and whether maker-checker applies to the reversal) | Reversing move created and linked; ideally it should need a 2nd user | reversal move found=True, state=posted; reversal POSTED by a single user: maker-checker rule on account.move/post is bypassed by the cancel wizard | **PASS** |
| T04b | SoD gap: reversal bypasses 2-user posting rule | Reversal of a posted entry should require a second user | reversal POSTED by a single user: maker-checker rule on account.move/post is bypassed by the cancel wizard | **GAP-CONFIRMED** |
| T05 | Supplier invoice: create, approve (2 levels), pay | Maker cannot post; FM posts <5,000; invoice paid via payment method | after maker post=validated; after FM post+pay=paid; number=10 | **PASS** |
| T06 | Bank reconciliation via bank statement | Posted statement reconciles the open supplier invoice | statement=posted, invoice=paid, payable line reconciled=True | **PASS** |
| T07 | Multi-currency SSP invoice: realised FX difference | 10,800,000 SSP booked at 4,150 (2,602.41 USD), paid at 4,600 (2,347.83 USD); difference posted to 6.2.1 | payable credit=2602.41 USD, second currency=-10800000.00 SSP, FX account 6.2.1 balance (debit-credit)=-254.58 | **PASS** |
| T08 | New exchange rate does not alter posted transactions | Posted USD amounts and original SSP amounts unchanged after adding a rate on the same date | lines identical=True (2 lines) | **PASS** |
| T08b | Rate maintenance restricted to currency administrators | Finance users without the Currency Administration group cannot change rates | edit refused for fin.manager: You are not allowed to access "Currency Rate". | **PASS** |
| T08c | Historical rate can be overwritten by a currency administrator | RFQ 5.8: historical rates must not be overwritten | 1 Mar SSP rate overwritten=True (reverted); no version history | **GAP-CONFIRMED** |
| T09 | Trial balance and statement integrity | Total debits = total credits; Assets = Liabilities + Net assets + current surplus | posted debits=641363.69 credits=641363.69; balance-sheet net=181863.30, income-statement net=-181863.30; groups=Assets:281963.30, Equity / capital:-96500, Liabilities:-3600.00, Equity / capital:-181863.30 | **PASS** |
| T10 | Generate Trial Balance / General Ledger / Balance Sheet reports (ODT) and convert to PDF/XLSX | ODT always; PDF/XLSX if LibreOffice convert_command works | account.trial_balance=odt:13023B; account.general_ledger=odt:27657B; pdf->pdf:309327B; xlsx->odt:13022B -> XLSX NOT produced: financial report templates are text documents (.fodt) which cannot be converted to a spreadsheet; Excel needs list-view CSV export or new .fods templates | **PARTIAL** |
| T11 | Project/grant expenditure and Budget-vs-Actual by budget line | Analytic balances per grant; analytic budget shows actual & % | GR-FCF-01 balance=124446.13; CORE/ADM: budget 60000 actual 11450.00 (19.1%); GR-FCF-01/BL1: budget 90000 actual 9000.00 (10.0%); GR-FCF-01/BL2: budget 30000 actual 720.00 (2.4%); GR-FCF-01/BL3: budget 95000 actual 11350.00 (12.0%); GR-FCF-01/BL4: budget 45000 actual 4483.87 (10.0%); GR-FCF-01/BL5: budget 16000 actual 0.00 (0.0%); GR-GHF-02/BL1: budget 45000 actual 4500.00 (10.0%); GR-GHF-02/BL2: budget 12000 actual 2602.41 (21.7%) | **PASS** |
| T12 | Budget enforcement: posting beyond the approved budget line | RFQ 5.4: transaction should be blocked unless an override is recorded | invoice of 20,000 against BL4 budget 8000: state=posted; utilisation now 250% - no block, no warning | **GAP-CONFIRMED** |
| T13 | Role restrictions enforced server-side | Unauthorised users are refused create/write; read-only where intended | prog.manager create account.move: refused (AccessError); auditor create account.move: refused (AccessError); auditor write account.invoice: refused (AccessError); fin.officer write ir.model.access: refused (AccessError); fin.officer write res.user: refused (AccessError); logistics write account.fiscalyear: refused (AccessError); auditor read refused (AccessError); prog.manager read refused (AccessError) | **PASS** |
| T14 | Approval limit: FM alone cannot post 12,000 invoice | stays validated until ED clicks | state=validated | **PASS** |
| T14b | SoD: maker = checker (FM creates and posts own 900 invoice) | should be refused by SoD policy | state=posted | **GAP-CONFIRMED** |
| T14c | SoD: one user holding FM+ED roles completes both approval levels alone | should require two different people | state=posted | **GAP-CONFIRMED** |
| T15 | Supporting documents: upload, retrieve, access control | Attachment linked to invoice is retrievable byte-for-byte; access follows the linked record | roundtrip identical=True; unscoped attachment search refused (AccessError); auditor scoped search refused (AccessError); auditor delete refused (AccessError) | **PASS** |
| T15b | Supporting evidence on a POSTED invoice can be deleted | RFQ 5.13/5.14: evidence must remain retrievable for audit | fin.officer could delete attachment of a POSTED invoice | **GAP-CONFIRMED** |
| T16 | Duplicate supplier invoice detection | Same supplier + reference raises a warning | InvoiceSimilarWarning: The invoice "[SGH-551]" is similar to invoice "4 [SGH-551]". (warning can be acknowledged and bypassed by the user; not a hard block) | **PASS** |
| T17 | Period close / reopen / posting into closed period | Posting into a closed period refused; reopen restricted to accounting administrators | FM close -> closed; create in closed period refused: The value "2026-01" for field "Period" in record "(90)" of "Account Move" is not valid according to its domain.; fin.officer reopen refused (AccessError); FM reopen -> open (no reason/approval captured) | **PASS** |
| T18 | Audit trail: who did what and when | ir.model.log has user + timestamp for button clicks and writes | 6 log rows: 10:56:52 fin.manager transition state:paid / 10:56:51 fin.manager wizard account.invoice.pay:choice / 10:56:51 fin.manager button pay / 10:56:51 fin.manager button post / 10:56:50 fin.officer transition state:validated / 10:56:50 fin.officer button validate_invoice; approval clicks: ['fin.officer', 'fin.manager']; NOTE: write events store field names only, not old/new values | **PASS** |
| T19 | Fixed asset register and depreciation | Running asset with depreciation posted and donor dimensions | 1 value=38000.00 posted lines=9 accumulated=4483.87 analytic=['A1.1', 'LOG', 'FCF', 'R-DIR', 'BOR', 'GR-FCF-01/BL4']; method options: linear only; no custodian/location/serial fields | **PASS** |
| T20 | HTTP auth: session cookie flags, wrong password, brute force | 401 on bad password; HttpOnly+SameSite cookie; 429 after repeated failures | login=200; cookie flags=['HttpOnly', 'SameSite=Strict'] (Secure absent on plain HTTP); bad-login codes=[401, 401, 401, 401, 401, 401, 429] | **PASS** |
| T21 | Password policy and deactivated account | Short password refused; inactive user cannot log in | short password refused: The password must have at least 12 characters.; active login=200; deactivated login=401 | **PASS** |
| T22 | Injection and IDOR probes over JSON-RPC | SQL injection strings treated as data; invalid field names rejected; no access to other users' sessions/passwords | value injection -> 0 rows; field-name injection rejected (["'name; DROP TABLE party_party;--'", ""]); read password_hash refused (["UserError", ["You are trying to read records \"1\" of \"Us); ir.session search refused (HTTP 403); write admin password refused (["UserError", ["You are not allowed to access \"Us) | **PASS** |
| T23 | Backup and restore of the isolated database | pg_dump/pg_restore round-trip preserves row counts and trial balance | source=91/712363.69/712353.69 restored=91/712363.69/712353.69 dump=1736822B; attachments in filestore must be backed up separately | **PASS** |

Notes on interpretation:

- **T04** passes for the reversal mechanics. The control weakness it revealed is reported separately as **T04b**.
- **T07** amounts: 10,800,000 SSP ÷ 4,150 = 2,602.41 USD at booking; ÷ 4,600 = 2,347.83 USD at payment; realised gain 254.58 USD credited to 6.2.1. The figures are fictional rates.
- **T09/T23**: total debits and credits over **all** lines differ by 10.00 (712,363.69 vs 712,353.69). That difference is entirely in **draft** lines, i.e. the deliberately unbalanced entry from T02 that the server refused to post. Posted lines balance exactly: 677,263.69 = 677,263.69 (query on `ecass_test` after the run).
- **T13**: users without accounting groups (auditor, prog.manager) cannot even *read* journal entries. That is correct least-privilege behaviour, but a real read-only auditor role still has to be designed.
- **T16** passes for *detection*; the warning can be bypassed (no hard block).
- **T17** passes, but reopen captures no reason or second approval.
- **T20**: the `Secure` cookie flag is absent because the test ran over plain HTTP on localhost. Tryton sets it on HTTPS requests (`protocols/wrappers.py`). Not tested behind a TLS proxy.
- **T23** covers the database only. Attachments in the filestore (`~/tryton-dev/data`) need their own backup.

### 2.1 Re-run on Tryton 8.0 LTS (8.0.17)

The same 29 checks were run on `ecass_test_80`, a copy of the 8.0 demo (`evidence/verification_results_8.0.json`). **Final result: 22 PASS · 1 PARTIAL (T10) · 6 GAP-CONFIRMED · 0 FAIL, identical to the 8.3 run.**

The first 8.0 run had 2 FAILs, both investigated rather than waived:
- **T04 (reversal): a real 8.0 defect, ISS-20.** Non-admin users were refused the *Cancel Moves* wizard, and *Reconcile*, *Reconcile Lines* and *Open Journal* were also refused when tested directly. I fixed it as data with `scripts/fix_80_wizard_access.py`, mirroring upstream main. After the fix T04 passes and T04b (reversal bypasses the 2-user rule) is confirmed as on 8.3. A non-accounting user is still refused.
- **T22 (IDOR probes): a test-strictness issue, not a vulnerability.** 8.0 returns `password_hash = None` to the caller (masked in `res/user.py` `read`), whereas 8.3 raises an error; the hashes exist in the DB. The check now treats masking as refused and still fails if any hash value is returned.

Upstream unit-test suites were **not** re-run on 8.0.

## 3. Upstream automated tests

Command: `python -m unittest trytond.modules.<module>.tests.test_module trytond.modules.<module>.tests.test_scenario` with `DB_NAME=:memory:` (SQLite in memory, the upstream default for quick runs). Logs: `~/tryton-dev/logs/tests/`.

| Suite | Tests run | Duration (s) | Result |
|---|---|---|---|
| `trytond` core (`trytond.tests`) | 2,128 | 1,045 | FAILED (1 failure, 47 skipped) |
| `account` | 89 | 426 | OK |
| `account_invoice` | 58 | 670 | FAILED (1 failure) |
| `analytic_account` | 35 | 27 | OK |
| `analytic_budget` | 30 | 35 | OK |
| `analytic_invoice` | 30 | 70 | OK |
| `account_budget` | 30 | 27 | OK |
| `account_asset` | 31 | 133 | OK |
| `account_statement` | 36 | 254 | OK |
| `account_payment` | 45 | 423 | OK |
| `purchase_requisition` | 30 | 31 | OK |
| `user_role` | 28 | 7 | OK |
| **Finance modules total** | **442** | | **1 failure** |

### 3.1 Failures analysed

| Test | Root cause | Impact for E-CASS | Action |
|---|---|---|---|
| `trytond` `test_sequence_wrong_format` | macOS `strftime('%K')` returns `'K'` instead of echoing `'%K'`, so `ir/sequence.py` cannot detect invalid substitution keys on macOS | None in production (Linux) | ISS-09; upstream patch suggested; no core change made |
| `account_invoice` `scenario_invoice.rst` (line 188, `invoice.click('post')`) | The scenario uses a Belgian EU VAT number. Posting checks whether EU VAT identifiers were validated by the online **EU VIES** service; the identifier was not validated in this run, so `InvoiceTaxIdentifierWarning` was raised. The log shows a SOAP call to VIES. Whether VIES was unreachable or returned "unvalidated" was not determined | None for South Sudan (no EU VAT identifiers). The test depends on an external internet service | Documented; re-run with VIES available to confirm |

## 4. What was not tested

| Area | Reason |
|---|---|
| Production TLS, proxy headers, cloud DR | Not deployed (doc 13 is a design) |
| Password reset by email, SMS MFA | No SMTP or SMS provider configured locally |
| Performance and load (concurrent users, large volumes) | Out of scope; volumes unknown (doc 19 Q-03) |
| Bank statement file imports (OFX/MT940/CAMT) with real bank files | No E-CASS bank samples; upstream module tests cover the parsers |
| Session idle timeout expiry | Configured; not waited for |
| Browser UI automation | Checks ran at API level (same server-side code paths). Sao was exercised manually for login and navigation only |
| Penetration test | Requires an independent tester |
| Custom modules | Not built (by design of this assessment) |
| Tryton 8.0 LTS | Tests ran on `main` (8.3 dev). The bid must be re-validated on 8.0 LTS |

## 5. Verification statement

Every PASS above was produced by the script against a running server, with the actual values recorded in `evidence/verification_results.json`. No result was edited by hand. Test-harness errors during development (wrong per-user lookups, lockout interference between T20 and T22, attachment search scope) were fixed in the **test script**, not in Tryton, and the full suite was re-run from a fresh database copy afterwards.
