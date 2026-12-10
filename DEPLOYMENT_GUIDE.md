# Deployment guide

See [`docs/deployment/DEPLOYMENT_GUIDE.md`](docs/deployment/DEPLOYMENT_GUIDE.md) for the current deployment checklist and [`docs/deployment/TROUBLESHOOTING.md`](docs/deployment/TROUBLESHOOTING.md) for common issues.

The repository specifies Python 3.11.8 in `runtime.txt`. `build.sh` installs application requirements, collects static files, and applies migrations. It no longer runs seed or account-recovery scripts. Back up an existing database and media before migrations.

Set `DEBUG=False`, a unique `SECRET_KEY`, exact `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, and configure HTTPS, secure cookies, email, durable database/media storage, monitoring, and restore procedures for the chosen host. The tracked base configuration defaults to SQLite, filesystem media, and console email; review the settings under the actual production environment before serving users.

AWS notes remain in the user-maintained [`AWS_HOSTING_GUIDE.md`](AWS_HOSTING_GUIDE.md), which was already modified before this refactor and was left untouched.
