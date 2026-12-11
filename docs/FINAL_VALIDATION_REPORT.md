# Repository QA report

**Validation date:** 2026-12-11

**Runtime target:** Python 3.11.8, Django 5.2.20

## Findings fixed

- Updated the stale Help-page test to match the public route.
- Added `collectstatic` before CI tests so WhiteNoise's manifest storage is built before templates render static assets.
- Wired production HTTPS redirects, secure cookies, HSTS, and trusted reverse-proxy handling to environment settings. The AWS guide now uses the tracked settings module.
- Removed an unused root screenshot that exposed demo login credentials. Its older Git commit remains in history.
- Removed the local SQLite database from Git tracking while preserving the local file. SQLite files are ignored.
- Normalized tracked text files to LF and added missing final newlines.

## Verification

- Django test suite: **85 passed, 0 failed** with `DEBUG=False`, after collecting static files.
- `python manage.py check`: passed.
- `python manage.py makemigrations --check --dry-run`: passed; no model changes detected.
- `python manage.py check --deploy`: only optional HSTS warnings remain for subdomain coverage and browser preload. Those stay disabled until every subdomain is HTTPS-only and preload is intentionally requested.
- `python manage.py collectstatic --noinput`: copied 126 files and post-processed the manifest.
- `git diff --check`: passed.
- Ruff, Bandit, and dependency audit results are recorded in the repository's CI and security documentation.

## Environment and remaining work

- The checked-in `venv/` is Python 3.9.6 with Django 4.2.11, older than the repository's Python 3.11 and Django 5.2 requirements. The local test run is useful but does not replace CI on the supported runtime. Recreate the local environment with Python 3.11 and install `requirements.txt` plus `requirements-dev.txt`.
- The production settings passed Django's configuration check, but live HTTPS proxy behavior, email, persistent database/media storage, and deployment operations still require verification on the actual host.
- Historical provider and demo credentials remain in earlier Git commits. Rotate them if they were ever used on a live system. No history rewrite was performed.
- SQLite and filesystem media remain the configured defaults; assess durable storage and concurrency needs before serving a larger public workload.
