# 05 — Local Setup Guide (macOS, Apple Silicon)

Status on 15 Dec 2026: **running** at <http://127.0.0.1:8000/> (bound to localhost only).

## 1. Quick reference

| Item | Value |
|---|---|
| Application URL | http://127.0.0.1:8000/ (Sao web client) |
| Databases | `ecass_demo` (fictional NGO data, explore this), `ecass_dev` (same modules, empty company-less base), `ecass_test` (disposable copy used by automated tests) |
| Admin login | `admin` |
| Admin password | in `~/tryton-dev/etc/admin.pass` (mode 600, never printed). Show: `cat ~/tryton-dev/etc/admin.pass` |
| Demo users | `fin.officer`, `fin.manager`, `exec.director`, `prog.manager`, `logistics`, `auditor` with passwords in `~/tryton-dev/etc/demo_users.txt` (mode 600) |
| Server port | 8000 (HTTP, 127.0.0.1) |
| PostgreSQL | localhost:5432, Homebrew `postgresql@16`, role **`tryton`** (LOGIN, CREATEDB, not superuser). Password only in `trytond.conf` |
| Activated modules | 55 (list: `~/tryton-dev/etc/activated_modules.txt` + dependencies) |
| Background services | `trytond` (web + RPC), `trytond-cron` (scheduler for `ecass_demo`, `ecass_dev`) |
| Runtime directory | `~/tryton-dev/` (venv, etc, data/filestore, logs, backups, run, bin), **outside the git repo** |

To set or reset the admin password yourself (the value is prompted, not echoed):

```bash
source ~/tryton-dev/venv/bin/activate
trytond-admin -c ~/tryton-dev/etc/trytond.conf -d ecass_demo --password
```

To reset a demo user: log in as admin › *Administration › Users › Users* › set password. Or delete the user's line from `demo_users.txt` and set it in the UI.

## 2. Commands

| Action | Command |
|---|---|
| Start | `~/tryton-dev/bin/start.sh` |
| Stop | `~/tryton-dev/bin/stop.sh` (also stops orphaned cron workers, ISS-05) |
| Restart | `~/tryton-dev/bin/restart.sh` |
| Status | `~/tryton-dev/bin/status.sh` |
| Reset demo DB to "modules only" | `~/tryton-dev/bin/reset_demo.sh` |
| Rebuild demo data | see §5 |
| Run verification suite (on `ecass_test`) | `~/tryton-dev/bin/run_verification.sh` |
| PostgreSQL service | `brew services start|stop postgresql@16` (shared with your other projects; don't stop it casually) |

## 3. Logs

| Log | Path |
|---|---|
| Server & cron (rotating daily, 14 days) | `~/tryton-dev/logs/trytond.log` |
| stdout of server / cron | `~/tryton-dev/logs/trytond.out`, `cron.out` |
| DB init / activation | `~/tryton-dev/logs/init_*.log`, `activate_*.log` |
| Demo build | `~/tryton-dev/logs/demo_phase1.log`, `demo_phase2.log` |
| Verification | `~/tryton-dev/logs/verify.log` + `docs/ecass-assessment/evidence/verification_results.json` |
| Upstream unit tests | `~/tryton-dev/logs/tests/*.log` |

## 4. How it was set up (reproducible from a clean Mac)

Original state recorded in `~/tryton-dev/ORIGINAL_STATE.txt`: branch `main`, HEAD `26d568df5d`, clean working tree.

```bash
# 0. prerequisites present: Homebrew, Python 3.13, PostgreSQL 16 (running), Node 25
mkdir -p ~/tryton-dev/{etc,data,logs,backups,bin,run}
cd ~/tryton
# local-only git excludes so generated files never show in `git status`
#   (patterns mirror the repo's .hgignore; written to .git/info/exclude)

# 1. Python environment + repo hooks
python3 -m venv ~/tryton-dev/venv && source ~/tryton-dev/venv/bin/activate
pip install packaging build hatchling hatch-tryton rnc2rng Babel
python .hooks/link_modules            # symlinks modules/* into trytond/trytond/modules
python .hooks/update_requirements     # writes requirements.txt (ignored by git)
grep -v -E '^(pygobject|pycairo)' requirements.txt > ~/tryton-dev/requirements-server.txt
pip install -e 'trytond[PostgreSQL,test,html2text,image,qrcode,barcode,email-validation]' \
            -e proteus -r ~/tryton-dev/requirements-server.txt pycountry

# 2. Web client
cd sao && PUPPETEER_SKIP_DOWNLOAD=1 npm install && npx grunt && cd ..

# 3. PostgreSQL: dedicated non-superuser role and databases
psql -d postgres -c "CREATE ROLE tryton LOGIN CREATEDB NOSUPERUSER NOCREATEROLE PASSWORD '<generated>'"
createdb -O tryton ecass_dev; createdb -O tryton ecass_demo
psql -d ecass_demo -c 'CREATE EXTENSION IF NOT EXISTS unaccent'   # same for ecass_dev

# 4. Configuration: ~/tryton-dev/etc/trytond.conf (see doc 03 §5)

# 5. Initialise (TRYTONPASSFILE avoids typing the admin password)
export TRYTONPASSFILE=~/tryton-dev/etc/admin.pass
echo "" | trytond-admin -c ~/tryton-dev/etc/trytond.conf -d ecass_demo --all
trytond-admin -c ~/tryton-dev/etc/trytond.conf -d ecass_demo --administrator --password --email ""   # ISS-02
MODS=$(cat ~/tryton-dev/etc/activated_modules.txt)
trytond-admin -c ~/tryton-dev/etc/trytond.conf -d ecass_demo -u ${=MODS} --activate-dependencies    # zsh: ${=MODS} splits words
trytond-admin -c ~/tryton-dev/etc/trytond.conf -d ecass_demo -u project_disbursement                 # ISS-04
python -m trytond.modules.currency.scripts.import_currencies -c ~/tryton-dev/etc/trytond.conf -d ecass_demo
python -m trytond.modules.country.scripts.import_countries  -c ~/tryton-dev/etc/trytond.conf -d ecass_demo

# 6. PDF conversion
brew install --cask libreoffice     # convert_command in [report] points to the app binary

# 7. Start
~/tryton-dev/bin/start.sh
```

## 5. Rebuilding the NGO demo

```bash
~/tryton-dev/bin/reset_demo.sh
source ~/tryton-dev/venv/bin/activate
S=~/tryton/docs/ecass-assessment/scripts
python $S/build_ngo_demo.py        -c ~/tryton-dev/etc/trytond.conf -d ecass_demo --users-file ~/tryton-dev/etc/demo_users.txt
python $S/build_ngo_demo_phase2.py -c ~/tryton-dev/etc/trytond.conf -d ecass_demo
~/tryton-dev/bin/start.sh
```
Snapshots: `~/tryton-dev/backups/ecass_demo_clean_modules.dump` (modules only) and `ecass_demo_ngo_built.dump` (full demo).

## 6. Verification performed

| Check | Result |
|---|---|
| App ↔ DB | `trytond-admin` initialised 298 tables. Server log shows cron transactions on both DBs |
| Web client ↔ backend | JSON-RPC `common.server.version` → `8.3`; cookie login → HTTP 200 + `tryton_session` (HttpOnly, SameSite=Strict); authenticated `search_count` returned 55 modules; unauthenticated call → 401 |
| Browser | `open http://127.0.0.1:8000/` loads Sao; login works |
| Exposure | `lsof` shows `127.0.0.1:8000` only; PostgreSQL listens on localhost only |

## 7. Tryton 8.0 LTS instance (recommended for the bid demo)

A second, fully separate instance runs the **8.0 LTS** branch (8.0.17, commit `f82e811e84`). Your `main` checkout, its venv and its databases are untouched.

| Item | Value |
|---|---|
| URL | http://127.0.0.1:8001/ (localhost only) |
| Database | `ecass_demo_80`. The login screen does **not** list databases (`list = False`): type `ecass_demo_80` |
| Source | `~/tryton-dev-80/src` (shared clone of your repo at `origin/8.0`) |
| Config / passwords | `~/tryton-dev-80/etc/` (`trytond.conf`, `admin.pass`, `demo_users.txt`, all mode 600) |
| Scripts | `~/tryton-dev-80/bin/start.sh`, `stop.sh`, `reset_demo.sh` (`clean` = modules only), `run_verification.sh` |
| Snapshots | `~/tryton-dev-80/backups/ecass_demo_80_clean_modules.dump`, `ecass_demo_80_ngo_built.dump` |
| Modules | same 48 as the 8.3 instance **minus `project_disbursement`** (not in 8.0); 54 activated with dependencies |

How it was built:
```bash
git clone --shared --no-checkout ~/tryton ~/tryton-dev-80/src && cd ~/tryton-dev-80/src && git checkout f82e811e84
python3.13 -m venv ../venv && source ../venv/bin/activate
pip install packaging build hatchling hatch-tryton rnc2rng Babel
python .hooks/link_modules && python .hooks/update_requirements
grep -v -E '^(pygobject|pycairo)' requirements.txt > ../requirements-server.txt
pip install -e 'trytond[PostgreSQL,test,html2text,image,qrcode,barcode,email-validation]' -e proteus -r ../requirements-server.txt pycountry
cd sao && PUPPETEER_SKIP_DOWNLOAD=1 npm install --legacy-peer-deps && npx grunt && cd ..     # ISS-21
createdb -U tryton -O tryton ecass_demo_80; psql -U tryton -d ecass_demo_80 -c 'CREATE EXTENSION IF NOT EXISTS unaccent'
export TRYTONPASSFILE=~/tryton-dev-80/etc/admin.pass; C=~/tryton-dev-80/etc/trytond.conf
echo "" | trytond-admin -c $C -d ecass_demo_80 --all            # creates admin in 8.0 (no --administrator)
MODS=(${(f)"$(cat ~/tryton-dev-80/etc/activated_modules.txt)"}); trytond-admin -c $C -d ecass_demo_80 -u $MODS --activate-dependencies
python -m trytond.modules.currency.scripts.import_currencies -c $C -d ecass_demo_80
python -m trytond.modules.country.scripts.import_countries  -c $C -d ecass_demo_80
S=~/tryton/docs/ecass-assessment/scripts
python $S/build_ngo_demo.py        -c $C -d ecass_demo_80 --users-file ~/tryton-dev-80/etc/demo_users.txt
python $S/build_ngo_demo_phase2.py -c $C -d ecass_demo_80
python $S/fix_80_wizard_access.py  -c $C -d ecass_demo_80       # ISS-20, re-run after any -u
~/tryton-dev-80/bin/start.sh
```
Both instances can run at once (8000 = main/8.3, 8001 = 8.0 LTS). The 8.0 demo users have **their own passwords** in `~/tryton-dev-80/etc/demo_users.txt`.

## 8. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `dropdb … being accessed by other users` | Server pool or cron still connected: `~/tryton-dev/bin/stop.sh`. If it persists: `psql -d postgres -c "select pid, application_name from pg_stat_activity where datname='ecass_demo'"` |
| Login returns 429 *Too Many Requests* | 5 failed logins for that login within `[session] timeout` (30 min). Wait or delete rows: `delete from res_user_login_attempt` (dev only) |
| Login dialog loops / session expires quickly | Idle timeout 30 min, absolute 8 h (`trytond.conf [session]`) |
| *Print* gives `.odt` instead of PDF | Report action's output format is ODT by default; choose PDF in *Administration › User Interface › Actions › Reports* (field "Extension"). Check `[report] convert_command` path |
| `trytond-admin` hangs at "email for admin" | It prompts on new DBs; pipe an empty line (`echo "" \| trytond-admin …`) or pass `--email`. Note `.example` domains are rejected by the validator |
| Admin user missing after an interrupted init | ISS-02: run `trytond-admin … --administrator --password --email ""` |
| `Unable to set not null on column disbursement_sequence` | ISS-04: re-run `trytond-admin -d <db> -u project_disbursement` |
| Port 8000 busy | Change `[web] listen` in `trytond.conf` |
| Module not found | `python .hooks/link_modules` again after pulling new modules |
| Button click "does nothing" | An approval rule (button rule) needs another user. See *Administration › Models › Buttons › Rules* and doc 06 §4 |
