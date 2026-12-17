# secrets/

Created by `./ecassctl init-secrets`, mode 600, never committed:

| File | Used by | Purpose |
|---|---|---|
| `db_password` | db, tryton, cron, backup | PostgreSQL password of the `tryton` role |
| `admin_password` | `init-db` only | initial password of Tryton's `admin` user (deactivate `admin` after creating named administrators) |
| `backup_passphrase` | backup | AES-256 key for backups. **Store a copy off-server**: without it backups cannot be restored |
| `smtp_uri` (optional) | tryton, cron | e.g. `smtps://user:pass@smtp.example.org:465` for notification e-mail |

Demonstration credentials must never be placed here.
