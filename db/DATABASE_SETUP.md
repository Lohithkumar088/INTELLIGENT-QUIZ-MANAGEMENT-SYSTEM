# Database setup

## Local SQLite

By default `Intelligent_Quiz/settings.py` uses `<repository>/db.sqlite3`. `SQLITE_PATH` may point to an alternate file; leave it blank to use the default. Protect any database file containing real users.

For a fresh disposable database, set a unique path and run:

```bash
export SQLITE_PATH="$PWD/.local-test.sqlite3"
python manage.py check
python manage.py migrate
python manage.py seed_questions
```

The curated question command inserts missing questions only and is safe to rerun. Run `python manage.py createsuperuser` to create an administrative account.

## Migrations

Inspect changes with:

```bash
python manage.py showmigrations
python manage.py makemigrations --check --dry-run
python manage.py sqlmigrate <app_label> <migration_name>
```

When a model changes intentionally, generate and review a migration, back up the target database, then apply with `python manage.py migrate`. Never delete the DB or migration files to resolve a schema mismatch.

## Tests

`python manage.py test` creates a separate Django test database. Tests should use synthetic records and should not use `SQLITE_PATH` for a database with important data.

## Schema export

`schema.sql` is a read-only snapshot of the current SQLite structure and has no row inserts. Regenerate only from a disposable or schema-only database, and review it against migrations before replacing the snapshot.
