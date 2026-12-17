# 13 — Production Deployment Architecture (proposal)

**Status: design only. Nothing here has been deployed or tested.** The figures are planning assumptions for 10–25 named users, 1 company and ≤ 3 field offices. They must be revisited once E-CASS answers the volume questions in doc 19.

## 1. Target topology

```mermaid
flowchart LR
  U[Users: Juba HQ, field offices<br/>browsers, HTTPS only] -->|TLS 1.2/1.3| WAF[Cloud firewall<br/>443 only, rate limit]
  WAF --> P[Reverse proxy<br/>Caddy or Nginx<br/>TLS, HSTS, CSP, headers]
  subgraph VM1 [Primary VM - Linux LTS]
    P --> T[trytond WSGI<br/>uWSGI/gunicorn, 2-4 workers<br/>127.0.0.1:8000]
    T --> W[trytond-worker<br/>queue: reports, emails]
    C[trytond-cron] --> DB
    T --> DB[(PostgreSQL 16<br/>scram, TLS, no public port)]
    W --> DB
    T --> FS[/Filestore<br/>attachments, encrypted volume/]
    T --> LO[LibreOffice headless<br/>PDF/XLSX conversion]
  end
  DB -->|WAL archive + nightly base backup| B[(Object storage, other region<br/>encrypted, versioned, 35-90 days)]
  FS -->|nightly restic/rclone| B
  T -->|logs| M[Monitoring & logs<br/>uptime, metrics, alerts]
  T --> SMTP[Transactional email<br/>password reset, alerts]
  T -.optional.-> IdP[SAML IdP with MFA]
  B -.restore.-> VM2[Standby VM / DR region<br/>cold or warm]
```

Spring Boot analogy: the proxy is your ingress/API gateway, `trytond` is the application (`java -jar` behind Tomcat), `trytond-worker` is like a `@Async`/message consumer, `trytond-cron` is like `@Scheduled`, PostgreSQL is the same as usual.

## 2. Components

| Layer | Choice | Rationale |
|---|---|---|
| Hosting | Reputable IaaS (e.g. AWS, Azure, Google Cloud, Hetzner, OVH). Region chosen with E-CASS (EU or Africa, e.g. Cape Town / Johannesburg) | RFQ 6.1 "reputable provider"; latency from Juba; data-residency disclosure (6.4) |
| OS | Debian 12 or Ubuntu 24.04 LTS, unattended security updates | Long support; Tryton tested on Linux (avoids ISS-09) |
| Runtime | Python 3.11+ virtualenv with pinned `trytond~=8.0` + modules + `ecass_*`, or the official `tryton/tryton` container image (8.0 tag; availability to be checked) | **8.0 LTS**, not `main` |
| WSGI | uWSGI or gunicorn running `trytond.application:app`, bound to localhost | Production-grade process management |
| Proxy | Caddy (automatic Let's Encrypt) or Nginx + certbot | TLS, HSTS, headers (SEC-01/02), body size limits for uploads |
| Background | `trytond-worker` with `[queue] worker = True`; `trytond-cron` (one instance only) | Long jobs out of the request path |
| Database | PostgreSQL 16 on the same VM (small scale) or a managed service (RDS/Cloud SQL/Azure DB) | Managed DB adds PITR and HA at higher cost |
| Files | `[database] path` on an encrypted volume (attachments); optionally S3 via a filestore extension | Evidence documents (RFQ 5.13) |
| Reports | LibreOffice headless on the VM | PDF and XLSX conversion |
| Email | SMTP relay (e.g. SES, Mailgun, Postmark) with SPF/DKIM | Password reset, budget/advance alerts |
| MFA | SAML IdP with MFA (`authentication_saml`) or TOTP (CM-11); SMS only if a reliable gateway is available | SEC-06 |
| Monitoring | Uptime checks (external), node/postgres metrics, log aggregation; alerts to on-call | RFQ 9 availability reporting |
| CI/CD | Git → CI tests → build wheel/image → staging → manual approval → production | Change control |

## 3. Sizing (initial)

| Resource | Primary | Notes |
|---|---|---|
| vCPU / RAM | 4–8 vCPU, 16–32 GB | LibreOffice conversions and reports are the peaks |
| Disk | 200 GB SSD (DB + filestore), encrypted | Attachments grow fastest. Estimate after document volume is known |
| Staging | 2 vCPU / 8 GB | Same versions; anonymised data |
| Network | Static IP, 443 only; SSH via VPN/bastion or provider console | No public PostgreSQL port |

## 4. Configuration differences from the local setup

| Setting | Local | Production |
|---|---|---|
| `[web] listen` | 127.0.0.1:8000 | 127.0.0.1:8000 behind proxy, `num_proxies = 1` |
| `[database] list` | True | **False** |
| `[database] uri` | localhost, trust | scram-sha-256, TLS, dedicated role |
| `[session] timeout / max_age` | 1800 / 28800 | Agree with E-CASS (e.g. 900 / 36000) |
| `[password] length / forbidden` | 12 / none | 12 / common-password list |
| `[session] authentications` | password | `password+sms`, or SAML; or TOTP (CM-11) |
| `[queue] worker` | False | True + `trytond-worker` |
| `[email]` | none | SMTP relay URI |
| Logging | file | JSON to log shipper, 1-year retention for security events |
| Secrets | files mode 600 | Secret manager or root-only files; no secrets in git or images |

## 5. Backup and disaster recovery

| Item | Proposal |
|---|---|
| Database | Continuous WAL archiving (pgBackRest or WAL-G) + nightly full base backup |
| Filestore | Nightly encrypted incremental (restic) to object storage |
| Off-site | Different region, server-side encryption + client-side encryption key held by vendor **and** E-CASS |
| Retention | 35 daily, 12 monthly, 7 yearly (aligned to statutory/donor record retention, to be confirmed) |
| **RPO** | ≤ 15 minutes (WAL) for DB; ≤ 24 h for attachments, or ≤ 1 h with hourly sync |
| **RTO** | ≤ 4 h (restore to a standby VM from backups) |
| Restore testing | Monthly automated restore to staging with row-count and trial-balance check (same method as T23); annual full DR exercise with E-CASS witness |
| Export | Monthly full export (SQL dump + attachments + CSV of key tables) delivered to E-CASS storage — data ownership (6.4) |
| Business continuity | Documented manual fallback (offline vouchers) and priority restore order |

Local evidence: T23 showed `pg_dump`/`pg_restore` reproduces row counts and sums exactly. Production DR is **unverified** until built.

## 6. High availability options

| Option | Availability | Cost | Recommended |
|---|---|---|---|
| Single VM + backups + cold standby | ~99.5% (hours of downtime per month possible) | Low | Yes for go-live, if SLA states 99.5% |
| Managed PostgreSQL (multi-AZ) + 2 app VMs behind LB | ~99.9% | 2–3× | When user base grows |
| Kubernetes | Not justified at this scale | High | No |

## 7. Operations

- **Patching:** OS weekly (unattended), PostgreSQL minor releases monthly, Tryton 8.0 bug-fix releases monthly after staging test.
- **Monitoring alerts:** service down, 5xx rate, response time, disk > 80%, backup missing, WAL archive lag, failed logins/429 spikes, certificate expiry.
- **Incident response (outline):** detect → classify (Critical/High/Medium/Low per RFQ §9) → contain → notify E-CASS (Critical within 1 h) → eradicate/recover → post-incident report within 5 working days. Data-breach path includes evidence preservation and E-CASS legal notification.
- **Access:** named admin accounts, MFA, VPN/bastion, quarterly access review, no shared credentials.

## 8. Indicative recurring costs (from doc 16, *Recurring* sheet)

| Item | USD / year (low – high) |
|---|---|
| Primary VM | 1,440 – 2,400 |
| Off-site backup storage | 120 – 360 |
| Standby/DR capacity | 300 – 900 |
| Monitoring & logs | 0 – 600 |
| Domain, TLS, email relay | 50 – 300 |
| SMS gateway (if used) | 100 – 600 |
| Maintenance & support retainer | 48 pd × day rate (see doc 16) |

Prices vary by provider and region and were **not** quoted by any provider.
