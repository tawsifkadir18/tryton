# 02 — Project Architecture

Assessment date: 15 Dec 2026. Repository: `/Users/tawsifabdulkadir/tryton`, branch `main`, commit `26d568df5d` (30 Nov 2026), Tryton series **8.3 (development, unreleased)**.

## 1. What the clone contains

The clone is the **official Tryton monorepo** (mirror of `https://code.tryton.org/tryton`, 61,135 commits). It contains every official Tryton component, so you don't need any other repository to run the ERP.

| Directory | Component | Role | Language |
|---|---|---|---|
| `trytond/` | **Tryton server** (8.3.0) | ORM, business-logic runtime, JSON-RPC/XML-RPC API, security, cron, workers, reporting | Python ≥ 3.10 |
| `modules/` | **221 official modules** | Business functionality (accounting, purchasing, stock, projects …) | Python + XML + ODT templates |
| `sao/` | **Sao web client** (8.3.0) | Single-page browser client, generic UI driven by server view definitions | JavaScript (jQuery, Bootstrap 3) |
| `tryton/` | Desktop client | GTK3 desktop client (not used here) | Python + GTK |
| `proteus/` | Scripting library | Python client used for tests, data loading, migration scripts | Python |
| `trytond-gis/` | PostGIS backend | Optional geographic fields | Python |
| `naiad/` | Integration helper | Client library for external integrations | Python |
| `cookiecutter-module/` | Module template | Scaffolding for new custom modules | — |
| `doc/`, `*/doc` | Documentation | Sphinx sources (docs.tryton.org) | reST |
| `demo/` | Demo data scripts | Upstream demo (generic company, not NGO) | Python |
| `.hooks/` | Dev hooks | `link_modules`, `update_requirements` | Python |
| `.gitlab-ci*.yml` | CI | Upstream test pipelines (SQLite + PostgreSQL) | YAML |

Nothing is missing for a web deployment. Only the desktop client needs extra system libraries (GTK, PyGObject). I didn't install those because Sao covers the RFQ's browser requirement (RFQ 6.1).

## 2. Component diagram

```mermaid
flowchart LR
  subgraph Browser["User browser (desktop / tablet)"]
    SAO["Sao SPA<br/>jQuery + Bootstrap 3<br/>views rendered from server XML"]
  end
  subgraph Server["trytond (WSGI, Werkzeug)"]
    HTTP["HTTP layer<br/>/rpc/, /&lt;db&gt;/rpc/, /&lt;db&gt;/session/login<br/>static files for Sao"]
    SEC["security.py<br/>login, sessions, rate limit"]
    DISP["dispatcher<br/>method → Model.method"]
    POOL["Pool (per database)<br/>model registry built from activated modules"]
    ORM["ModelSQL / ModelView / Workflow<br/>fields, domains, access checks,<br/>button rules, ir.model.log"]
    REP["Report engine<br/>relatorio (ODT) → LibreOffice → PDF"]
    FS["FileStore<br/>attachments on disk"]
  end
  subgraph Workers["Background processes"]
    CRON["trytond-cron<br/>ir.cron schedules"]
    WORK["trytond-worker<br/>ir.queue tasks (optional)"]
  end
  PG[("PostgreSQL 16<br/>one DB per tenant<br/>ecass_demo / ecass_dev / ecass_test")]
  LO["LibreOffice soffice<br/>(headless converter)"]
  SAO -- "JSON-RPC over HTTP(S)<br/>cookie session (HttpOnly, SameSite=Strict)" --> HTTP
  HTTP --> SEC --> DISP --> POOL --> ORM
  ORM -- "python-sql → psycopg 3" --> PG
  ORM --> REP --> LO
  ORM --> FS
  CRON --> POOL
  WORK --> POOL
  PROTEUS["proteus scripts<br/>(demo build, tests, migration)"] -- "in-process or RPC" --> POOL
```

### Request flow (e.g. clicking *Post* on a supplier invoice)

```mermaid
sequenceDiagram
  participant U as Sao (browser)
  participant W as trytond WSGI
  participant S as security / session
  participant M as account.invoice (ModelView.button)
  participant DB as PostgreSQL
  U->>W: POST /ecass_demo/rpc/ {"method":"model.account.invoice.post","params":[[9], ctx]}
  W->>S: validate tryton_session cookie (ir.session, idle timeout)
  S-->>W: user id
  W->>M: dispatch in one DB transaction
  M->>M: ModelAccess.check (groups) + button groups + PYSON states
  M->>DB: register click (ir.model.button.click)
  M->>M: evaluate ir.model.button.rule (N distinct users / group / condition)
  alt rules satisfied
    M->>DB: create account.move, post, reconcile, log (ir.model.log)
  else not satisfied
    M-->>U: record unchanged (click recorded, waiting for next approver)
  end
  W-->>U: JSON result / UserError
```

Everything above, including access checks, approval rules and posting validation, runs **server-side inside one PostgreSQL transaction**. The client only hides or shows buttons. My tests called the API directly and confirmed this (see doc 17: T13 and T22).

## 3. Key architectural concepts, mapped to Spring Boot and Angular

| Tryton concept | What it is | Closest Spring Boot / Angular analogue |
|---|---|---|
| **Module** (`modules/account`) with `tryton.cfg` | Unit of functionality: models, views, data, access rules, reports, translations | A Spring Boot *starter* or Maven module plus its Liquibase changesets and Thymeleaf templates |
| `tryton.cfg` `depends=` | Module dependency graph, resolved at activation | Maven `<dependencies>` with auto-configuration ordering |
| **Pool** (`trytond/pool.py`) | Per-database registry of model classes, built by stacking every activated module's class for the same `__name__` | Spring `ApplicationContext`; class stacking is like a bean post-processor building a decorator chain |
| `class Invoice(metaclass=PoolMeta): __name__ = 'account.invoice'` | **Extension by inheritance**: a module adds fields and methods to another module's model without editing it | AOP / `@Primary` bean overriding a base service, but at entity level (like adding JPA columns from another module) |
| **ModelSQL** | Persistent model: table auto-created and migrated from field definitions | JPA `@Entity` + Hibernate `ddl-auto=update`, with Tryton's own migrations in `__register__` |
| **fields.*** (`Many2One`, `One2Many`, `Function`, `MultiValue`) | Typed fields with domain, states, depends | JPA columns/relations + Bean Validation + computed `@Formula` |
| **Domain** `[('state','=','posted')]` | Declarative filter, used for search, record rules and validation | Spring Data Specifications / JPQL criteria |
| **ModelView** + XML views (`view/*.xml`) | Server-defined form, tree, graph and calendar layouts. Sao renders them generically | Angular components, but generated at runtime from server metadata (no per-screen TypeScript) |
| **PYSON** (`Eval('state') != 'draft'`) | JSON-serialisable expressions evaluated in both client and server (field states, button visibility, rule conditions) | Angular template expressions + backend SpEL, unified |
| **Workflow** (`_transitions`, `@Workflow.transition`) | Explicit state machine on a model | Spring State Machine |
| **@ModelView.button** | RPC-callable action with server-side group checks and approval rules | `@PreAuthorize`-protected REST endpoint |
| **Wizard** | Multi-step server-driven dialog (`StateView`, `StateTransition`) | Spring Web Flow / multi-step Angular stepper |
| **ir.model.access / ir.rule / field access** | Model-level CRUD per group, record-level domains, field-level permissions | Spring Security method security + row-level ACLs |
| **ir.cron / ir.queue** | Scheduler and async task queue | `@Scheduled` and `@Async`/message queue |
| **Report** (relatorio ODT templates) | Document generation, converted by LibreOffice | JasperReports |
| **proteus** | Python client mirroring the ORM over RPC or in-process | Spring `RestTemplate` client + test fixtures |
| **Transaction** | One DB transaction per RPC call, with automatic retry on serialisation errors | `@Transactional` per controller call |

The key difference from a typical Spring/Angular project: you don't write per-screen frontend code. A custom module defines models, XML views, menus, access rules and reports, and Sao renders them. That's why custom NGO modules are relatively cheap to build. It also means the UI can't easily be redesigned per screen.

## 4. Backend internals relevant to E-CASS

| Area | Implementation (evidence) |
|---|---|
| ORM / data access | `trytond/model/modelsql.py` generates SQL with **python-sql** (parameterised), executed through **psycopg 3** connection pool (`backend/postgresql`). Each `fields.*` maps to columns. Tree structures use MPTT (`left`/`right`) on accounts. |
| API | JSON-RPC and XML-RPC (`protocols/`). Routes in `protocols/dispatcher.py`: `/rpc/` (server version, DB list), `/<db>/rpc/` (model calls), `/<db>/session/login|logout` (cookie session). REST-style "user applications" use bearer/basic **API keys** (`res.user.application`), not passwords. |
| Authentication | `security.py` + `res/user.py`: argon2 password hashes (pwdlib), pluggable methods `[session] authentications` (password, `+sms` MFA, LDAP, SAML modules), per-login and per-network rate limiting (`res.user.login.attempt`). |
| Sessions | `ir/session.py`: random 32-byte hex token, idle timeout `[session] timeout`, absolute `max_age`. Cookie `tryton_session` is HttpOnly, SameSite=Strict, and Secure when served over HTTPS. **Tokens are stored unhashed** (doc 12, SEC-05). |
| Authorisation | Group-based model access (`ir.model.access`, **default-allow when a model has no rule**), field access, record rules (`ir.rule`), button groups, **button rules** (`ir.model.button.rule`: N distinct users, optional group, PYSON condition). |
| Workflow / state | `Workflow` mixin with explicit transitions; e.g. `account.move` draft→posted, `account.invoice` draft→validated→posted→paid, `account.period` open→closed→locked. |
| Audit | `ir.model.log` records write (field names), delete, button, wizard and transition events with user + timestamp for all non-`ir.*` models; `_history = True` tables for selected models (with `account_invoice_history`/`purchase_history`: parties, addresses, payment terms and purchases — not invoices or moves themselves). |
| Background jobs | `trytond-cron` (16 scheduled jobs in demo: currency rates, asset depreciation, reconciliation, etc.); optional `trytond-worker` for `ir.queue`. |
| Reporting | relatorio/Genshi ODT templates (`*.fodt`), converted via `[report] convert_command` (LibreOffice). XLSX only possible from spreadsheet (`.fods`) templates. |
| Files | `ir.attachment` stored in the **FileStore** (`[database] path`, hashed file names, de-duplicated). Attachment search must be scoped to a resource. |
| Error handling | `UserError` / `UserWarning` (warnings are acknowledgeable per user and stored in `res.user.warning`), `ValidationError` families; DB errors retried. Logs via standard `logging` (configured in `~/tryton-dev/etc/logging.conf`). |
| Testing | `unittest`-based `ModuleTestCase` + doctest **scenarios** (`tests/scenario_*.rst`) per module. CI runs SQLite and PostgreSQL (`.gitlab-ci*.yml`). |

## 5. Deployment architecture used locally

```mermaid
flowchart TB
  B["Browser http://127.0.0.1:8000/"] --> T["trytond (venv ~/tryton-dev/venv)<br/>listen 127.0.0.1:8000<br/>serves sao/ static files"]
  C["trytond-cron -d ecass_demo ecass_dev"] --> PG
  T --> PG[("Homebrew PostgreSQL 16<br/>localhost:5432<br/>role 'tryton' (non-superuser)")]
  T --> FS["~/tryton-dev/data (filestore)"]
  T --> LO["LibreOffice 26.8 (PDF)"]
```

The production architecture is in doc 13.
