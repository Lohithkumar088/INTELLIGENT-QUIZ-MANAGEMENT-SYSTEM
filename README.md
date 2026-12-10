# Intelligent Quiz Management System

A Django application for account management, AI-assisted multiple-choice quiz generation, quiz attempts, results, feedback, and learner activity summaries. The application uses server-rendered Django templates with a small number of JSON actions; it is not a REST API service.

## What it does

- Registers and authenticates users with Django's authentication system, profile editing, avatar upload, password change, and password-reset views.
- Organizes quiz selections by category, subcategory, difficulty, and requested question count.
- Generates questions through the configured AI provider when available and has a database-backed fallback path.
- Records quiz attempts and answers, calculates a score, and shows explanations and review history.
- Collects per-user question feedback and answer helpfulness feedback, and displays user-specific activity and quiz analytics.
- Provides Django admin screens for registered models.

Provider credentials are optional for local development; the question service can use existing stored questions when external generation is unavailable. The Gemini helper script lists model names when explicitly run; it is not the quiz-generation integration. See [the audit](docs/REPOSITORY_AUDIT.md) for verified boundaries and limitations.

## Technology

- Python 3.11 (repository deployment runtime: `runtime.txt`)
- Django 5.2 LTS
- SQLite by default
- Django templates, static CSS/JavaScript, Pillow, optional OpenAI and local Ollama integrations
- WhiteNoise for static files in WSGI deployments

## Local setup

Prerequisites: Python 3.11, `venv`, and pip. From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
```

Set a local `SECRET_KEY` in `.env` if desired. `DEBUG=True` uses a generated process-local secret when none is set. Keep real credentials out of source control. Then initialize the selected local database and start the development server:

```bash
python manage.py migrate
python manage.py seed_questions
python manage.py runserver
```

The curated seed command is repeatable and inserts missing questions only. Open `http://127.0.0.1:8000/`. To create an administrator, run `python manage.py createsuperuser`.

Configuration details are in [LOCAL_SETUP](docs/LOCAL_SETUP.md), [CONFIGURATION](docs/CONFIGURATION.md), and [database setup](db/DATABASE_SETUP.md).

## Quality checks

```bash
ruff check .
ruff format --check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
coverage run manage.py test
coverage report -m
bandit -r users quizzes dashboard Intelligent_Quiz
pip-audit -r requirements-dev.txt
```

Tests use Django's test database. Do not point automated tests at a database containing user data. See [testing documentation](docs/testing/README.md) and the [latest validation report](docs/FINAL_VALIDATION_REPORT.md).

## Repository map

```text
Intelligent_Quiz/       Django project settings and root URL configuration
users/                  Registration, profiles, history, analytics, feedback
quizzes/                Quiz flow, models, question generation and scoring
dashboard/              Installed Django app; dashboard pages currently live in users
templates/              Server-rendered application templates
static/                 CSS, JavaScript and static images
media/                  User-uploaded files (local data; not source)
db/                     Schema snapshot, database documentation and safe queries
docs/                   Architecture, API, deployment, security and test docs
.github/workflows/      CI checks; no automatic deployment
```

## Documentation

- [Project overview](docs/PROJECT_OVERVIEW.md) · [System design](docs/architecture/SYSTEM_DESIGN.md) · [Data flow](docs/architecture/DATA_FLOW_DIAGRAM.md)
- [Endpoint inventory](docs/api/ENDPOINT_REFERENCE.md) · [API overview](docs/api/README.md)
- [Database design](db/DATABASE_DESIGN.md) · [ER diagram](db/ER_DIAGRAM.md) · [Data dictionary](db/DATA_DICTIONARY.md)
- [User guide](docs/USER_GUIDE.md) · [Developer guide](docs/DEVELOPER_GUIDE.md)
- [Deployment guide](docs/deployment/DEPLOYMENT_GUIDE.md) · [Security audit](docs/security/SECURITY_AUDIT.md)
- [Contributing](CONTRIBUTING.md) · [Security reporting](SECURITY.md) · [Changelog](CHANGELOG.md)

The existing root-level `AWS_HOSTING_GUIDE.md` is retained as user-maintained material. It was already modified before this work and has not been rewritten; deployment notes under `docs/deployment/` are independently maintained.

## Deployment

Set `DEBUG=False`, a unique high-entropy `SECRET_KEY`, exact `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS` for the real HTTPS host. Configure email, database, media storage, TLS termination, backups, and monitoring for the chosen host before serving users. `build.sh` installs dependencies, collects static assets, and applies migrations; review its effects and back up data before running it on an existing deployment. See [deployment guide](docs/deployment/DEPLOYMENT_GUIDE.md).

## Security and limitations

This is a locally validated refactor, not a claim of production certification. A historical commit contains a hard-coded provider credential and an account recovery script with a fixed password; both unsafe source implementations have been removed from the working tree. Rotate the provider credential, and reset/review the affected account if the script was ever used against a live system. Git history has not been rewritten.

Current limitations include SQLite as the default database, console email by default, session-held active quiz question IDs, no dedicated REST/OpenAPI interface, and optional external AI provider availability. See [known limitations](docs/PROJECT_OVERVIEW.md#known-limitations).

No deployment URL, license, coverage percentage, performance benchmark, or usage statistic is claimed here.
