# Database resources

Django models and migrations are the authoritative database definition. This directory contains a schema-only SQLite snapshot and reference docs; it does not contain a copy of application rows.

- [Schema snapshot](schema.sql)
- [Entity relationship diagram](ER_DIAGRAM.md)
- [Data dictionary](DATA_DICTIONARY.md)
- [Design notes](DATABASE_DESIGN.md)
- [Setup and migrations](DATABASE_SETUP.md)
- [Backup and restore](BACKUP_RESTORE.md)
- [Seed data](seeds/README.md)
- [Safe reference queries](queries/REFERENCE_QUERIES.sql)

The root `db.sqlite3` is local application data and is excluded from source tracking. The existing file is preserved on disk; never use a reset/flush command as a setup shortcut.
