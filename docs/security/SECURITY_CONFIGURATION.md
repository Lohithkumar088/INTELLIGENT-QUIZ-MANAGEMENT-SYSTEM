# Security configuration

## Local environment

Copy `.env.example` to `.env`; keep `.env` untracked. `DEBUG=True` is intended for local development. The application generates a per-process development secret only when no secret is configured; sessions signed under that temporary secret will not survive restarts.

## Production environment

Provide values through the hosting platform's secret/configuration mechanism:

```dotenv
DEBUG=False
SECRET_KEY=<unique high-entropy secret>
ALLOWED_HOSTS=quiz.example.com
CSRF_TRUSTED_ORIGINS=https://quiz.example.com
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=3600
USE_X_FORWARDED_PROTO=True
```

Do not use the sample hostname as a live value. Set allowed hosts to exact names; trusted origins must include scheme. Protect secrets from logs and build output.

## Settings requiring deployment review

The base settings enable HTTPS redirects, secure session and CSRF cookies, one hour of HSTS, and trusted proxy handling by default when `DEBUG=False`. Only enable `USE_X_FORWARDED_PROTO` when the reverse proxy overwrites that header and the app is not directly exposed. Configure email delivery, persistent media, database backup/restore, and logging before public use.

Use `python manage.py check --deploy` with production environment values before deployment. The AWS guide uses the tracked `Intelligent_Quiz.settings` module; do not depend on an ignored local settings file.

## Credential handling

- Rotate the provider key that appeared in Git history.
- Use a secret manager for OpenAI/Gemini credentials.
- Keep user passwords hashed by Django; never store or log raw credentials.
- Use `python manage.py changepassword <username>` for a known local account or `createsuperuser` for a new admin. Do not restore fixed-password account scripts.
