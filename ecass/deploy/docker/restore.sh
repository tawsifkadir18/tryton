#!/bin/sh
# Restore an encrypted backup into database TARGET_DB (default: a new
# "<db>_restore" database, so the live database is never overwritten by
# accident). Usage: restore.sh <backup basename> [TARGET_DB] [--filestore]
set -eu
set -o pipefail
NAME="$1"; TARGET="${2:-${ECASS_DB_NAME}_restore}"; FS="${3:-}"
PASS=/run/secrets/backup_passphrase; IN=/backups
export PGPASSWORD="$(cat /run/secrets/db_password)"
( cd "$IN" && sha256sum -c "$NAME.sha256" )
createdb -h "${POSTGRES_HOST:-db}" -U "${POSTGRES_USER:-tryton}" "$TARGET"
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -pass "file:$PASS" -in "$IN/$NAME.dump.enc" \
  | pg_restore -h "${POSTGRES_HOST:-db}" -U "${POSTGRES_USER:-tryton}" -d "$TARGET" --no-owner
echo "database restored into $TARGET"
if [ "$FS" = "--filestore" ]; then
  # /restore-fs is the live filestore volume mounted read-write by ecassctl
  [ -d /restore-fs ] || { echo "/restore-fs not mounted"; exit 1; }
  find /restore-fs -mindepth 1 -delete
  openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -pass "file:$PASS" -in "$IN/$NAME.filestore.tar.gz.enc" \
    | tar -C /restore-fs -xzf -
  chown -R 1000:1000 /restore-fs
  echo "filestore restored"
fi
