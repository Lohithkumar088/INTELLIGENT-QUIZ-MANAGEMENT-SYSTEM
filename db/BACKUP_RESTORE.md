# Backup and restore

Back up the SQLite database and user-uploaded media together. These commands preserve data; choose a destination outside the repository and restrict access because backups may contain personal information.

## Create a consistent backup

Stop application writers first, or use SQLite's online backup API. From the repository root:

```bash
python - <<'PY'
import sqlite3
from pathlib import Path

source = sqlite3.connect(Path("db.sqlite3").resolve())
destination = sqlite3.connect(Path("/secure/backup/iqms.sqlite3").resolve())
source.backup(destination)
destination.close()
source.close()
PY
tar -czf /secure/backup/iqms-media.tar.gz media/
```

Replace `/secure/backup/` with an access-controlled location. Do not print or commit backup contents.

## Verify a backup

```bash
python - <<'PY'
import sqlite3

connection = sqlite3.connect("/secure/backup/iqms.sqlite3")
print(connection.execute("PRAGMA integrity_check").fetchone()[0])
connection.close()
PY
```

Expected output is `ok`. Test restoration into a separate path first.

## Restore safely

1. Stop application writers and preserve a separate copy of the current database/media.
2. Restore the verified backup into a new path, not over the only copy.
3. Set `SQLITE_PATH` to that restored file and validate with `python manage.py check` and a read-only application smoke test.
4. Restore matching media and verify permissions.
5. Switch the deployment only after review; retain the prior copy until the restored instance is verified.

Never use `flush`, delete the local database, or overwrite the only copy as a recovery shortcut.
