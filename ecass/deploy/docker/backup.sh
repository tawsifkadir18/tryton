#!/bin/sh
# Encrypted backup of the E-CASS database and document filestore.
# Output: /backups/<db>_<UTC timestamp>.{dump,filestore.tar.gz}.enc + .sha256
# Encryption: AES-256-CBC with PBKDF2 (600k iterations), key from the
# backup_passphrase secret. Keep that passphrase OUTSIDE the server too:
# without it backups cannot be restored.
set -eu
set -o pipefail  # busybox ash: a failed pg_dump must fail the backup
: "${ECASS_DB_NAME:?}" "${POSTGRES_HOST:=db}" "${POSTGRES_USER:=tryton}"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
OUT=/backups; BASE="$OUT/${ECASS_DB_NAME}_${TS}"
PASS=/run/secrets/backup_passphrase
export PGPASSWORD="$(cat /run/secrets/db_password)"
umask 077
enc() { openssl enc -aes-256-cbc -salt -pbkdf2 -iter 600000 -pass "file:$PASS" -out "$1"; }
pg_dump -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -Fc "$ECASS_DB_NAME" | enc "$BASE.dump.enc"
tar -C /var/lib/trytond -czf - . | enc "$BASE.filestore.tar.gz.enc"
( cd "$OUT" && sha256sum "$(basename "$BASE.dump.enc")" "$(basename "$BASE.filestore.tar.gz.enc")" > "$(basename "$BASE").sha256" )
# verify: the whole dump decrypts and every archive entry can be read
# (pg_restore -f /dev/null reads all data; --list would only read the TOC)
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -pass "file:$PASS" -in "$BASE.dump.enc" | pg_restore -f /dev/null
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -pass "file:$PASS" -in "$BASE.filestore.tar.gz.enc" | tar -tzf - > /dev/null
find "$OUT" -maxdepth 1 -type f -name "${ECASS_DB_NAME}_*" -mtime "+${BACKUP_RETENTION_DAYS:-30}" -delete
echo "$(date -u +%FT%TZ) backup OK: $(basename "$BASE") ($(du -h "$BASE.dump.enc" | cut -f1) db)"
