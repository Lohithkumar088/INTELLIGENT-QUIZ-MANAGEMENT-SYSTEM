# AWS hosting notes

This file complements the existing root [`AWS_HOSTING_GUIDE.md`](../../AWS_HOSTING_GUIDE.md), which contains user-maintained AWS instructions and was intentionally left untouched. Validate all platform-specific values against the AWS account and target service before deployment.

## Application requirements

- Python 3.11.8 as declared in `runtime.txt`.
- A WSGI process serving `Intelligent_Quiz.wsgi:application` (Gunicorn is included in requirements).
- Environment-provided `SECRET_KEY`, `DEBUG=False`, exact allowed hosts and CSRF origins.
- Durable database storage and backup; the tracked settings default to SQLite and only accept a local SQLite path through `SQLITE_PATH`.
- Durable media storage for avatars, email delivery, HTTPS/TLS, secure session cookies, application logging, and health monitoring.

## Release checklist

1. Confirm the AWS service and account configuration match the root hosting notes.
2. Keep secrets in AWS's secret-management facility; do not bake them into a source artifact or image.
3. Exclude local `.env`, SQLite files, media uploads, and user-created local configuration from the deployment artifact unless they are intentionally managed state.
4. Build from a reviewed source tree, install requirements, collect static files, and run migrations only after a verified database/media backup.
5. Configure the service process and HTTPS listener, then validate login, session persistence, quiz start/submit/results, static files, media, password email, and restricted admin access.
6. Document the exact rollback procedure and verify restoration before enabling user traffic.

The project has not been deployed or smoke-tested against AWS as part of this local refactor. No AWS resource identifiers or production URLs are stated here.
