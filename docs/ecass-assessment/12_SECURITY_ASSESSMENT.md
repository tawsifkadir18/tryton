# 12 — Security Assessment

Scope: Tryton `main` (8.3 dev), Sao web client, local deployment on macOS (127.0.0.1), database `ecass_test`. Method: runtime tests (T13, T20–T23 in `evidence/verification_results.json`), source-code review of `trytond` and modules, dependency audits (`pip-audit`, `npm audit`).
**Not done:** external penetration test, TLS configuration test, infrastructure review of a production host, load/DoS testing. Statements marked *Source review* were read in code but not exercised.

Verification legend: **R** = runtime tested here · **S** = source review only · **U** = unverified.

## 1. Controls that are present

| Control | How Tryton does it | Verified |
|---|---|---|
| Password hashing | argon2 via `pwdlib` (`res/user.py`); bcrypt accepted if installed | S |
| Password policy | `[password] length` (set to 12), `forbidden` word list, password ≠ name/login/email. **No complexity classes, expiry or history** | R (T21: 12-char rule enforced) |
| Login throttling | `res.user.login.attempt`; > `[session] max_attempt` (5) failures per login → HTTP 429; also per IP network (`max_attempt_ip_network`, default 300) | R (T20: 401×6, then 429) |
| Session cookie | `tryton_session`, **HttpOnly, SameSite=Strict**; `Secure` added when the request is HTTPS (needs `[web] num_proxies` behind a proxy) | R (T20; Secure absent over plain HTTP, as expected) |
| Session expiry | Idle `[session] timeout` (1800 s) and absolute `max_age` (28800 s) | S (configured; idle expiry not waited for in tests) |
| Deactivated users | Inactive users cannot log in | R (T21: 401) |
| Authentication methods | `[session] authentications`: `password`, `password+sms` (module `authentication_sms`), SAML SSO (`authentication_saml`), LDAP (`ldap_authentication`), API keys for apps (`res.user.application`) | S |
| Role-based access | Groups → `ir.model.access` (CRUD per model), `ir.model.field.access`, `ir.rule` (record rules), menu/action visibility, `ir.model.button` group restrictions and **button rules** (number of users, group, PYSON condition) | R (T01, T13, T14) |
| Server-side enforcement | All checks in `trytond`; the client is untrusted. A direct JSON-RPC write without rights is refused | R (T13, T22) |
| SQL injection resistance | `python-sql` query builder with parameters; domain values are bound | R (T22: injection payloads in search values return 0 rows; malicious field names rejected) |
| Sensitive fields | `password_hash` not readable; `ir.session` not readable; admin password cannot be written by another user | R (T22) |
| Record immutability | Posted moves cannot be modified or deleted | R (T03) |
| Audit log | `ir.model.log`: user, timestamp, action, **field names** (no values) | R (T18) |
| Attachment scoping | Attachments follow the access rights of their parent record; unscoped search refused | R (T15) |
| CORS | Off unless origins listed in `[web] cors` | S |
| Dependencies | `pip-audit`: **no known vulnerabilities** in the Python environment (15 Dec 2026) | R |

## 2. Findings

| ID | Finding | Severity (production) | Verified | Recommendation |
|---|---|---|---|---|
| SEC-01 | trytond serves plain HTTP; TLS must be terminated by a reverse proxy | High if unaddressed | S | Caddy/Nginx with TLS 1.2+/1.3, HSTS, `num_proxies = 1` so cookies get `Secure` (doc 13) |
| SEC-02 | No security headers (CSP, X-Frame-Options/frame-ancestors, X-Content-Type-Options, Referrer-Policy, HSTS); `Server: Werkzeug/3.1.9 Python/3.13.7` discloses versions | Medium | R (`curl -D -` on `/`, 15 Dec 2026) | Add headers and strip `Server` at the proxy. CSP must be tested against Sao |
| SEC-03 | `[database] list = True` (dev) shows database names on the login page | Medium | R | `list = False` in production; single DB per instance |
| SEC-04 | Model access is **default-allow** if a model has no `ir.model.access` record for any group | Medium | S | Role design workshop; generate the access matrix from `ir.model.access` and review every model in the activated modules; add "deny all" baseline for sensitive models |
| SEC-05 | Session tokens stored **in plaintext** in `ir_session`; DB read access = session hijack | Medium | R (table inspected) | Restrict DB access (no shared DB users), encrypt backups, short sessions; CM-11 or upstream change to hash tokens |
| SEC-06 | MFA available only via SMS (needs an SMS provider; SMS reliability in South Sudan uncertain) or through SAML SSO to an IdP with MFA | High (RFQ 6.2 mandatory) | S | Preferred: SAML to an IdP that already enforces MFA (e.g. Microsoft Entra ID / Google Workspace / Keycloak). Alternative: TOTP method (CM-11) |
| SEC-07 | Password policy has no complexity, expiry, reuse history | Low–Medium | R/S | `forbidden` list (e.g. top-100k passwords) + length 12; CM-11 if E-CASS policy requires expiry/history (NIST 800-63B advises against forced expiry) |
| SEC-08 | Sao bundles Bootstrap 3.4.1 (EOL); `npm audit`: 2 moderate, no fix available | Low–Medium | R | Track upstream; CSP reduces XSS impact |
| SEC-09 | Audit log keeps field names only — no old/new values; cannot prove *what* changed | Medium (RFQ 5.14) | R (T18) | CM-09 value-level history |
| SEC-10 | Segregation of duties gaps: creator can approve own invoice; one user with two approver groups completes both levels; reversal posts without second user | High (RFQ 5.14) | R (T14b, T14c, T04b) | CM-04; meanwhile never assign two approval groups to one user |
| SEC-11 | Attachments on posted documents can be deleted by users with write access on the document | Medium | R (T15b) | CM-09 evidence locking |
| SEC-12 | Administrator can overwrite historical FX rates; no history | Medium (RFQ 5.8) | R (T08c) | CM-09; restrict currency administration to a named role |
| SEC-13 | Period reopen allowed to Accounting Administration without a reason or second approval | Medium | R (T17) | CM-04/CM-09 |
| SEC-14 | `admin` is a super-user for configuration (can change groups, rules, button rules) | Medium | S | Separate *system administrator* from finance users; log admin activity; break-glass procedure; admin not used daily |
| SEC-15 | Default macOS-only defect in sequence format validation (ISS-09) | Low | R | Production on Linux |
| SEC-16 | Local dev only: PostgreSQL `pg_hba` uses `trust` on localhost (pre-existing on this Mac) | n/a in prod | R | Production: `scram-sha-256`, TLS to DB, dedicated non-superuser role (already used: `tryton` is NOSUPERUSER) |
| SEC-17 | Error messages may reveal model/field names to authenticated users | Low | S | Accept; no stack traces are sent to clients in non-dev mode |
| SEC-18 | No built-in alerting on suspicious logins (only throttling) | Medium (RFQ 6.2) | S | Log shipping + alert rules on 401/429 rates, new-country logins (doc 13); CM-11 |

No finding was "fixed" by weakening a control. No security control was disabled to make the demo run.

## 3. Local environment hardening done

| Item | State |
|---|---|
| Network exposure | trytond bound to `127.0.0.1:8000` only (verified with `lsof`) |
| DB role | `tryton`: LOGIN, CREATEDB, **not superuser**, owns only its DBs |
| Secrets | `trytond.conf`, `admin.pass`, `demo_users.txt` in `~/tryton-dev/etc`, mode 600, outside git |
| Git | Generated files excluded locally via `.git/info/exclude`; nothing committed |
| Data | Fictional only; demo passwords random (`secrets.token_urlsafe`) |

## 4. RFQ §6.2 mapping

| RFQ requirement | Status | Note |
|---|---|---|
| HTTPS/TLS | Third-party (proxy) | SEC-01 |
| Encryption at rest | Third-party (encrypted volume, encrypted backups) | Tryton has no field-level encryption |
| MFA | Configurable (SMS) / third-party (SAML IdP) / custom (TOTP) | SEC-06 |
| Strong password policies | Configurable (length, forbidden list) | SEC-07 |
| RBAC | Standard | Verified |
| Session management, auto logout | Standard | Verified (cookie flags, throttling) / configured (timeouts) |
| Secure account recovery | Configurable: password reset email (`[password] reset_timeout`) needs SMTP | Not tested (no SMTP locally) |
| Suspicious login monitoring | Partial (throttling only) | SEC-18 |
| Protection against unauthorised access | Standard, plus proxy headers | Verified T13/T22 |
| Incident response procedure | Vendor process | To be written (doc 13 §7) |

## 5. Recommended security roadmap

1. **Before go-live (must):** TLS proxy + headers; `list = False`; SAML/TOTP MFA; access-matrix review; separated admin; encrypted backups with restore test; log shipping and alerting; CM-04 SoD for posting and payments.
2. **First 3 months:** CM-09 value history and evidence locking; penetration test by an independent party; vulnerability scanning schedule.
3. **Ongoing:** monthly patching of OS, PostgreSQL, Python packages and Tryton LTS bug-fix releases; quarterly access recertification by the Finance Manager; annual DR test.
