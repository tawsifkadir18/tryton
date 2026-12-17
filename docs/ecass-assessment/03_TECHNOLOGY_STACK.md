# 03 — Technology Stack

## 1. Versions in use (verified 15 Dec 2026)

| Layer | Component | Version | Source of truth |
|---|---|---|---|
| OS | macOS (Apple Silicon, arm64) | 27.2.1 | `sw_vers`, `uname -m` |
| Runtime | Python (Homebrew) | 3.13.7 | `python3 --version` |
| Server | trytond | 8.3.0 (dev series of `main`) | `trytond/trytond/__init__.py` |
| Client | sao | 8.3.0 | `sao/package.json` |
| Scripting | proteus | 8.3.0 | editable install |
| Database | PostgreSQL (Homebrew service) | 16.16 | `psql --version` |
| DB driver | psycopg[pool] | 3.3.10 | venv |
| SQL builder | python-sql | ≥ 1.8 | venv |
| WSGI / HTTP | Werkzeug | 3.1.x | response header |
| Templating | Genshi + relatorio (ODT) | relatorio ≥ 0.7 | venv |
| Password hashing | pwdlib[argon2] | ≥ 0.2 | `trytond/pyproject.toml` |
| Report conversion | LibreOffice | 26.8.3.1 (installed during assessment) | `soffice --version` |
| Frontend build | Node.js / npm / grunt | 25.9.0 / grunt 1.6 | `node --version`, `sao/Gruntfile.js` |
| Frontend libs | jQuery 3.7, Bootstrap **3.4.1 (EOL)**, d3 7, billboard.js 3, fullcalendar 3, moment, mousetrap, papaparse, sortablejs, gettext.js | see `sao/package.json` | npm |
| Containers | Docker 29.2 / colima present | not used | `docker info` |

## 2. Why native (not Docker) locally

- PostgreSQL 16 was already running as a Homebrew service, and the repo's documented dev flow is venv + editable installs + `.hooks/link_modules`.
- Upstream has no `docker-compose.yml` for the monorepo. The official `tryton/tryton` Docker image packages *released* versions, not this development checkout.
- Native runs avoid Apple-Silicon emulation and allow live code edits. Docker is recommended for production (doc 13).

## 3. Python dependencies

Generated with the repo hook `.hooks/update_requirements` (46 lines, `requirements.txt`). Installed: everything except `pygobject`/`pycairo` (desktop GTK client only). Added for the assessment: `pycountry` (currency/country import scripts), `openpyxl` (report generation), `pip-audit`, `pip-licenses` (scanning).

`pip-audit` result: **No known vulnerabilities found** in installed PyPI packages (trytond/proteus are local and were not audited by the tool).

## 4. JavaScript dependencies (Sao)

`npm audit --omit=dev`: **2 moderate** (Bootstrap 3.4.1 XSS advisories GHSA-vxmc-5x29-h64v and GHSA-q58r-hwc8-rm9j, "No fix available" because Bootstrap 3 is end-of-life; `bootstrap-rtl-ondemand` depends on it). npm also flags deprecated dev-only packages (eslint 9, glob 7, uuid 8) used only at build time. See doc 12, SEC-09.

## 5. Configuration files (outside the repo, `~/tryton-dev/etc`, mode 600)

| File | Purpose |
|---|---|
| `trytond.conf` | DB URI (role `tryton`), filestore path, web listen `127.0.0.1:8000`, Sao root, session timeouts, password length 12, LibreOffice convert command |
| `logging.conf` | Daily rotating log `~/tryton-dev/logs/trytond.log` (14 days) |
| `admin.pass` | Development admin password (generated, not printed) |
| `demo_users.txt` | Generated passwords for the 6 fictional demo users |
| `activated_modules.txt` | List of modules passed to `trytond-admin -u` |

## 6. Third-party services the production system would need

| Need | Options | Why |
|---|---|---|
| TLS reverse proxy | Caddy or Nginx | trytond's built-in server should not be exposed directly; HSTS and security headers |
| SMTP | Any provider | Password reset, notifications |
| SMS gateway (if SMS MFA) | Provider supported by `authentication_sms` (configurable) | MFA option available today |
| Object storage | S3-compatible (AWS S3, Backblaze B2, Wasabi, MinIO) | Off-site encrypted backups. Attachments can stay on disk (filestore), see doc 13 |
| LibreOffice | Debian package in the container | PDF/XLSX conversion |
| Monitoring | Uptime Kuma / Prometheus + Grafana / hosted | RFQ 6.1 and 9 availability reporting |
