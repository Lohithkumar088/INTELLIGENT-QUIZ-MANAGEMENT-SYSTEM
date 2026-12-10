# Deployment guide

This guide describes deployment checks for the current Django code. It does not assert that a live environment exists or that a production configuration has been tested.

## Runtime and process

`runtime.txt` specifies Python 3.11.8. Install `requirements.txt` in a clean environment, set environment variables from `docs/CONFIGURATION.md`, and run the WSGI app with a production WSGI server such as the included Gunicorn dependency:

```bash
gunicorn Intelligent_Quiz.wsgi:application
```

Configure the host's process manager to supervise the service and route HTTPS traffic to it. No automatic deployment workflow is configured.

## Before deployment

1. Review the exact commit and include only intended source changes. Local SQLite databases, `.env`, media files, and untracked settings are not part of the normal source deployment.
2. Configure `DEBUG=False`, a unique `SECRET_KEY`, exact `ALLOWED_HOSTS`, and scheme-qualified `CSRF_TRUSTED_ORIGINS`.
3. Configure secure cookies, HTTPS/proxy handling, TLS, email, database persistence, media persistence, logging, and monitoring for the host. These are deployment responsibilities; the tracked base settings do not fully configure them.
4. Back up database and media and verify a restore procedure.
5. Install dependencies; run `python manage.py check --deploy` under the actual selected settings; run migration consistency review.
6. Run `python manage.py migrate` during a controlled release after backup. The repository's `build.sh` also runs `collectstatic --noinput` before migration; review the script and platform lifecycle before using it.
7. Run `python manage.py collectstatic --noinput` and configure static file serving. WhiteNoise is installed/configured for static assets.
8. Start the WSGI process and verify login, quiz flow, session persistence, feedback, static/media access, email behavior, and admin controls using synthetic accounts.

## Database and files

The tracked base settings use SQLite. `SQLITE_PATH` selects a local SQLite path; this is not a database URL abstraction. Assess persistence, concurrency, backup, and recovery requirements before operating a public service. User uploads are stored under local `media/` by default and need durable storage/backup.

## Build script

`build.sh` installs application requirements, collects static files, and applies migrations. It no longer calls data seeding or account recovery scripts. On an existing installation, take a backup and understand migration effects before executing it.

## AWS material

The root [`AWS_HOSTING_GUIDE.md`](../../AWS_HOSTING_GUIDE.md) contains existing user-maintained AWS notes and was not changed because it already had uncommitted edits. Review that file against this checklist and your actual AWS resources; it is not automatically synchronized with this guide.

## Rollback

Keep the prior application artifact and a verified pre-release DB/media backup. If a release fails, restore the prior application and use the documented recovery plan for any migration that changed data. Do not delete or reset the database to roll back code.
