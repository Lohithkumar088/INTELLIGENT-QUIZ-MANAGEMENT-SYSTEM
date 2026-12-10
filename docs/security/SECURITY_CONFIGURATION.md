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
```

Do not use the sample hostname as a live value. Set allowed hosts to exact names; trusted origins must include scheme. Protect secrets from logs and build output.

## Settings requiring deployment review

The base settings configure Django CSRF middleware, WhiteNoise static storage, filesystem media, SQLite, and console email. Before public use, explicitly configure/verify HTTPS redirects or trusted proxy behavior, secure session and CSRF cookies, HSTS, email delivery, persistent media, database backup/restore, and logging. The tracked base module does not set all of those production controls.

Use `python manage.py check --deploy` under the real production settings. Do not assume an untracked local settings file is included in the deployment artifact.

## Credential handling

- Rotate the provider key that appeared in Git history.
- Use a secret manager for OpenAI/Gemini credentials.
- Keep user passwords hashed by Django; never store or log raw credentials.
- Use `python manage.py changepassword <username>` for a known local account or `createsuperuser` for a new admin. Do not restore fixed-password account scripts.
