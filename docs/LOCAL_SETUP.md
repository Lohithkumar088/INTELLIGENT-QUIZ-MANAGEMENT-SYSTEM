# Local setup

## Requirements

- Python 3.11 (the deployment runtime file specifies 3.11.8)
- pip and Python `venv`
- Git for checkout workflows
- External AI credentials are optional; tests do not call paid services

## Install and configure

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
```

Set `.env` values for local development. Keep `.env` untracked. Leave `SQLITE_PATH` blank to use the repository's default `db.sqlite3`, or set a path to a separate local database. Use an empty disposable path if you want an isolated manual database.

## Use a local Ollama model

Ollama can generate quiz questions and explanations without an OpenAI key. Start Ollama, download the recommended small model, then set these values in `.env`:

```bash
ollama pull qwen3.5:4b
```

```dotenv
AI_PROVIDER=ollama
OLLAMA_MODEL=qwen3.5:4b
OLLAMA_BASE_URL=http://127.0.0.1:11434
```

The Django app calls Ollama's local `/api/chat` endpoint. If Ollama is unavailable, it falls back to unique saved and built-in questions. The quiz setup reports when the available unique question count is below the requested count instead of starting a shorter quiz silently. See [configuration](CONFIGURATION.md) for timeout settings.

```bash
python manage.py check
python manage.py migrate
python manage.py seed_questions
python manage.py createsuperuser
python manage.py runserver
```

Browse `http://127.0.0.1:8000/`. The Django admin is at `/admin/`. Stop the server with Ctrl+C.

## Existing local data

The root SQLite file may contain personal data. Back it up before applying migrations or seeding. Automated Django tests run against a separate test database; do not set test commands to use production data. See [database setup](../db/DATABASE_SETUP.md) and [backup/restore](../db/BACKUP_RESTORE.md).

## Troubleshooting

- `ImproperlyConfigured` for `SECRET_KEY`: set it when `DEBUG=False`.
- `DisallowedHost`: add the local host to `ALLOWED_HOSTS` as a comma-separated value.
- CSRF failure on non-local domains: add the exact scheme and hostname to `CSRF_TRUSTED_ORIGINS`.
- Missing static files in deployment: run `python manage.py collectstatic --noinput` and configure the static serving layer.
- AI generation unavailable: verify the configured provider. For Ollama, start the local Ollama service and confirm the configured model is installed; for OpenAI, check the API key and connectivity.

More cases are in [troubleshooting](deployment/TROUBLESHOOTING.md).
