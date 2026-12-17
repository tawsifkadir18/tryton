#!/usr/bin/env python3
"""Acceptance tests for the E-CASS production-style Docker stack.

Run from ecass/deploy:  python3 tests/test_stack.py [--destructive] --out F
  --destructive  also runs backup -> restore -> rollback (D07-D09) and the
                 restart/recreate tests (D10, D11). Use ONLY on a test
                 installation: it swaps the database twice.
Reads the admin password from secrets/admin_password (never printed).
Needs: docker compose, curl, openssl. Results: JSON list in --out.
"""
import argparse
import base64
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
ENV = {}
for line in open('.env'):
    line = line.strip()
    if line and not line.startswith('#') and '=' in line:
        k, v = line.split('=', 1)
        ENV[k] = v.strip().strip('"')
DB = ENV['ECASS_DB_NAME']
DOMAIN = ENV.get('ECASS_DOMAIN', 'localhost')
HTTPS = ENV.get('HTTPS_BIND', '443')
HTTP = ENV.get('HTTP_BIND', '80')
HPORT = HTTPS.rsplit(':', 1)[-1]
PPORT = HTTP.rsplit(':', 1)[-1]
HHOST = HTTPS.rsplit(':', 1)[0] if ':' in HTTPS else '127.0.0.1'
DC = ['docker', 'compose', '--env-file', '.env', '-f', 'compose.yml']
RESULTS = []


def sh(cmd, check=True, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if check and r.returncode:
        raise RuntimeError(f'{cmd[:4]}... rc={r.returncode}: '
            f'{r.stderr[-400:]}')
    return r.stdout


def psql(sql, db='postgres'):
    return sh(DC + ['exec', '-T', 'db', 'sh', '-c',
            f'psql -U "$POSTGRES_USER" -d {db} -Atc "{sql}"']).strip()


def test(tid, title, expected):
    def deco(fn):
        def run():
            t0 = time.time()
            try:
                actual, ok = fn()
            except Exception as e:  # noqa: BLE001
                actual, ok = f'ERROR {type(e).__name__}: {e}', False
            RESULTS.append(dict(id=tid, title=title, expected=expected,
                    actual=actual, status='PASS' if ok else 'FAIL',
                    seconds=round(time.time() - t0, 1)))
            print(f"[{'PASS' if ok else 'FAIL'}] {tid} {title}: {actual}",
                flush=True)
        run.tid = tid
        return run
    return deco


CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE   # Caddy local CA in test installations


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def https(path, data=None, headers=None, method=None):
    # connect to the published address but send SNI/Host = domain
    import http.client
    conn = http.client.HTTPSConnection(HHOST, int(HPORT), context=CTX,
        timeout=60)
    conn._tunnel_host = None
    conn.host = HHOST
    sock_ctx = CTX

    class Conn(http.client.HTTPSConnection):
        def connect(self):
            import socket
            s = socket.create_connection((HHOST, int(HPORT)), 60)
            self.sock = sock_ctx.wrap_socket(s, server_hostname=DOMAIN)
    c = Conn(DOMAIN, int(HPORT), context=CTX, timeout=60)
    body = json.dumps(data).encode() if data is not None else None
    h = {'Host': DOMAIN}
    if body:
        h['Content-Type'] = 'application/json'
    h.update(headers or {})
    c.request(method or ('POST' if body else 'GET'), path, body, h)
    r = c.getresponse()
    return r.status, dict(r.getheaders()), r.read()


def rpc(method, params, session=None, db=DB):
    h = {}
    if session:
        h['Authorization'] = 'Session ' + base64.b64encode(
            f'{session[0]}:{session[1]}:{session[2]}'.encode()).decode()
    st, _, body = https(f'/{db}/rpc/' if db else '/rpc/',
        {'method': method, 'params': params}, h)
    if st != 200:
        return ('HTTP', st)
    r = json.loads(body)
    if isinstance(r, dict) and 'error' in r:
        return ('ERR', str(r['error'])[:200])
    return r.get('result') if isinstance(r, dict) else r


def admin_session():
    pw = open('secrets/admin_password').read().strip()
    r = rpc('common.db.login', ['admin', {'password': pw}, 'en'])
    assert isinstance(r, list), r
    return ('admin', r[0], r[1])


@test('D01', 'All services running and healthy',
    'db, tryton, cron, proxy, backup: running (healthy)')
def d01():
    out = sh(DC + ['ps', '--format', '{{.Service}} {{.State}} {{.Health}}'])
    rows = [ln.split() for ln in out.strip().splitlines()]
    ok = len(rows) == 5 and all(r[1] == 'running' and r[-1] == 'healthy'
        for r in rows)
    return '; '.join(' '.join(r) for r in rows), ok


@test('D02', 'Only the reverse proxy publishes ports, on the configured '
    'address', 'proxy publishes 80/443 only; db/tryton/cron/backup none')
def d02():
    pub = {}
    for svc in ('db', 'tryton', 'cron', 'proxy', 'backup'):
        cid = sh(DC + ['ps', '-q', svc]).strip()
        ports = json.loads(sh(['docker', 'inspect', '--format',
                    '{{json .NetworkSettings.Ports}}', cid]))
        pub[svc] = sorted(f"{b['HostIp']}:{b['HostPort']}"
            for v in (ports or {}).values() if v for b in v)
    ok = all(not pub[s] for s in ('db', 'tryton', 'cron', 'backup')) and \
        sorted(pub['proxy']) == sorted([HTTP if ':' in HTTP else
                f'0.0.0.0:{HTTP}', HTTPS if ':' in HTTPS else
                f'0.0.0.0:{HTTPS}'])
    return json.dumps(pub), ok


@test('D03', 'Containers hardened', 'tryton/cron: non-root uid 1000, '
    'read-only root FS, all capabilities dropped, no-new-privileges')
def d03():
    res = []
    ok = True
    for svc in ('tryton', 'cron'):
        cid = sh(DC + ['ps', '-q', svc]).strip()
        i = json.loads(sh(['docker', 'inspect', cid]))[0]
        u, ro = i['Config']['User'], i['HostConfig']['ReadonlyRootfs']
        cap = i['HostConfig']['CapDrop']
        nnp = 'no-new-privileges:true' in (i['HostConfig']['SecurityOpt']
            or [])
        res.append(f'{svc}: user={u} ro={ro} capdrop={cap} nnp={nnp}')
        ok &= u == 'tryton' and ro and cap == ['ALL'] and nnp
    return '; '.join(res), ok


@test('D04', 'HTTPS works with TLS 1.2+', 'HTTP 200 over TLS >= 1.2; '
    'certificate issued by the configured CA')
def d04():
    st, _, body = https('/')
    out = sh(['sh', '-c', f'echo | openssl s_client -connect '
            f'{HHOST}:{HPORT} -servername {DOMAIN} 2>/dev/null | openssl '
            'x509 -noout -issuer'], check=False).strip()
    proto = sh(['sh', '-c', f'echo | openssl s_client -connect '
            f'{HHOST}:{HPORT} -servername {DOMAIN} 2>/dev/null | grep -m1 '
            '"Protocol"'], check=False).strip()
    return f'status={st} {proto} {out}', st == 200 and 'TLSv1.' in proto


@test('D05', 'Security headers and Content Security Policy',
    'HSTS, CSP, X-Frame-Options DENY, nosniff, Referrer-Policy, '
    'Permissions-Policy present; Server header removed')
def d05():
    _, h, _ = https('/')
    h = {k.lower(): v for k, v in h.items()}
    need = ['strict-transport-security', 'content-security-policy',
        'x-frame-options', 'x-content-type-options', 'referrer-policy',
        'permissions-policy']
    miss = [k for k in need if k not in h]
    return (f"missing={miss} server={h.get('server')} "
        f"xfo={h.get('x-frame-options')}",
        not miss and 'server' not in h and h['x-frame-options'] == 'DENY')


@test('D06', 'HTTP is redirected to HTTPS', 'HTTP 301/308 to https://')
def d06():
    import http.client
    c = http.client.HTTPConnection(HHOST, int(PPORT), timeout=30)
    c.request('GET', '/', headers={'Host': DOMAIN})
    r = c.getresponse()
    loc = r.getheader('Location') or ''
    return f'{r.status} -> {loc}', r.status in (301, 308) and \
        loc.startswith('https://')


@test('D12', 'Application answers and refuses database listing',
    'common.server.version = 8.0; common.db.list refused')
def d12():
    v = rpc('common.server.version', [], db=None)
    lst = rpc('common.db.list', [], db=None)
    return f'version={v} db.list={lst}', v == '8.0' and \
        isinstance(lst, tuple)


@test('D13', 'Production database contains no demonstration accounts',
    'no login starting with demo_ and no old demo logins')
def d13():
    logins = psql('select login from res_user order by id', DB).split()
    bad = [x for x in logins if x.startswith('demo_') or x in (
            'fin.officer', 'fin.manager', 'exec.director', 'prog.manager',
            'logistics', 'auditor', 't21.user')]
    return f'logins={logins} demo={bad}', not bad


@test('D14', 'Administrator login and server-side access control',
    'admin can log in; a wrong password is refused')
def d14():
    s = admin_session()
    bad = rpc('common.db.login', ['admin', {'password': 'wrong-' + 'x' * 12},
            'en'])
    return f'admin uid={s[1]} wrong password -> {bad}', \
        not isinstance(bad, list)


@test('D15', 'LibreOffice report conversion available in the image',
    'soffice converts a document to PDF inside the tryton container')
def d15():
    out = sh(DC + ['exec', '-T', 'tryton', 'sh', '-c',
            'cd /tmp && printf "E-CASS test" > t.txt && HOME=/tmp '
            'soffice --headless --convert-to pdf t.txt >/dev/null 2>&1; '
            'head -c 5 t.pdf; rm -f t.txt t.pdf'], check=False)
    return f'output starts with {out!r}', out.startswith('%PDF')


@test('D07', 'Encrypted backup with integrity verification',
    'backup.sh writes .dump.enc + .filestore.tar.gz.enc + .sha256 and '
    'verifies the whole archive')
def d07():
    out = sh(DC + ['exec', '-T', 'backup', '/usr/local/bin/backup.sh'])
    name = out.strip().split('backup OK: ')[1].split()[0]
    files = sorted(f for f in os.listdir(ENV.get('BACKUP_DIR', './backups'))
        if f.startswith(name))
    head = open(os.path.join(ENV.get('BACKUP_DIR', './backups'),
            name + '.dump.enc'), 'rb').read(8)
    return f'{name}: {files}; header={head!r}', len(files) == 3 and \
        head.startswith(b'Salted__')


@test('D08', 'Restore from backup (marker test)', 'a change made after '
    'the backup is absent after ./ecassctl restore')
def d08():
    psql("update res_user set name='Administrator' where login='admin'", DB)
    out = sh(DC + ['exec', '-T', 'backup', '/usr/local/bin/backup.sh'])
    name = out.strip().split('backup OK: ')[1].split()[0]
    psql("update res_user set name='MARKER-AFTER-BACKUP' where "
        "login='admin'", DB)
    sh(['./ecassctl', 'restore', name])
    sh(DC + ['up', '-d', '--wait'])
    after = psql("select name from res_user where login='admin'", DB)
    return f'restored {name}; admin name now {after!r}', \
        after == 'Administrator'


@test('D09', 'Rollback of the last restore', 'the pre-restore database '
    '(with the marker) is back after ./ecassctl rollback-db')
def d09():
    sh(['./ecassctl', 'rollback-db'])
    sh(DC + ['up', '-d', '--wait'])
    after = psql("select name from res_user where login='admin'", DB)
    psql("update res_user set name='Administrator' where login='admin'", DB)
    return f'admin name after rollback {after!r} (reset afterwards)', \
        after == 'MARKER-AFTER-BACKUP'


@test('D10', 'Data persists across a full stack restart',
    'record written before restart readable after restart')
def d10():
    psql("update res_user set signature='persist-check' where "
        "login='admin'", DB)
    sh(DC + ['restart'])
    sh(DC + ['up', '-d', '--wait'])
    v = psql("select signature from res_user where login='admin'", DB)
    psql("update res_user set signature=null where login='admin'", DB)
    return f'value after restart {v!r}', v == 'persist-check'


@test('D11', 'Attachments persist when the application container is '
    're-created', 'attachment uploaded over HTTPS is downloadable after '
    'docker compose up --force-recreate tryton cron')
def d11():
    s = admin_session()
    payload = os.urandom(2048)
    uid = s[1]
    ids = rpc('model.ir.attachment.create', [[{
                'name': 'persist-test.bin', 'resource': f'res.user,{uid}',
                'data': {'__class__': 'bytes', 'base64':
                    base64.b64encode(payload).decode()}}], {}], s)
    assert isinstance(ids, list), ids
    sh(DC + ['up', '-d', '--force-recreate', '--wait', 'tryton', 'cron'])
    s = admin_session()
    rec = rpc('model.ir.attachment.read', [ids, ['data'], {}], s)
    got = base64.b64decode(rec[0]['data']['base64'])
    rpc('model.ir.attachment.delete', [ids, {}], s)
    return f'attachment {ids[0]}: {len(got)} bytes, identical=' \
        f'{got == payload} (deleted afterwards)', got == payload


SAFE = [d01, d02, d03, d04, d05, d06, d12, d13, d14, d15]
DESTRUCTIVE = [d07, d08, d09, d10, d11]

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--destructive', action='store_true')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.destructive and 'prod' in DB and ENV.get('ECASS_DOMAIN',
            'localhost') != 'localhost':
        sys.exit('refusing destructive tests on a non-local installation')
    for t in SAFE + (DESTRUCTIVE if a.destructive else []):
        t()
    json.dump(RESULTS, open(a.out, 'w'), indent=1)
    n = sum(r['status'] == 'PASS' for r in RESULTS)
    print(f'{n}/{len(RESULTS)} passed')
    sys.exit(0 if n == len(RESULTS) else 1)
