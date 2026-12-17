#!/bin/sh
# Install the backup schedule (BACKUP_SCHEDULE, cron syntax, UTC) and run crond.
set -eu
# One-off commands (e.g. "docker compose run backup restore.sh ...") run as given.
if [ "$#" -gt 0 ]; then exec "$@"; fi
echo "${BACKUP_SCHEDULE:-15 1 * * *} /usr/local/bin/backup.sh >> /proc/1/fd/1 2>&1" > /etc/crontabs/root
echo "backup schedule: ${BACKUP_SCHEDULE:-15 1 * * *} (UTC), retention ${BACKUP_RETENTION_DAYS:-30} days"
exec crond -f -l 8
