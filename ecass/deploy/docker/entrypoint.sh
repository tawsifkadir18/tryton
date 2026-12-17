#!/bin/sh
# Builds the database URI from Docker secrets (never from the image or env
# files), then runs the requested role: web | cron | admin <args> | <cmd>.
set -eu
: "${POSTGRES_HOST:=db}" "${POSTGRES_PORT:=5432}" "${POSTGRES_USER:=tryton}"
: "${ECASS_DB_NAME:?ECASS_DB_NAME must be set}"
if [ -f /run/secrets/db_password ]; then
  TRYTOND_DATABASE__URI="$(python -c 'import sys,urllib.parse as u; print("postgresql://%s:%s@%s:%s/" % (u.quote(sys.argv[1], safe=""), u.quote(open("/run/secrets/db_password").read().strip(), safe=""), sys.argv[2], sys.argv[3]))' "$POSTGRES_USER" "$POSTGRES_HOST" "$POSTGRES_PORT")"
  export TRYTOND_DATABASE__URI
fi
if [ -f /run/secrets/smtp_uri ]; then
  TRYTOND_EMAIL__URI="$(cat /run/secrets/smtp_uri)"; export TRYTOND_EMAIL__URI
fi
case "${1:-web}" in
  web)
    export TRYTOND_DATABASE_NAMES="$ECASS_DB_NAME"
    exec gunicorn --bind 0.0.0.0:8000 \
      --workers "${WEB_WORKERS:-3}" --threads "${WEB_THREADS:-4}" \
      --worker-class gthread --timeout "${WEB_TIMEOUT:-300}" \
      --forwarded-allow-ips '*' --access-logfile - --error-logfile - \
      trytond.application:app ;;
  cron)
    exec trytond-cron -d "$ECASS_DB_NAME" ;;
  admin)
    shift; exec trytond-admin -d "$ECASS_DB_NAME" "$@" ;;
  *)
    exec "$@" ;;
esac
