# Contributing

## Local workflow

1. Use Python 3.11 and create a virtual environment.
2. Install `requirements.txt` and `requirements-dev.txt`; copy `.env.example` to `.env` for local settings.
3. Make focused changes in the existing Django apps and preserve migrations and local user data.
4. Add or update Django tests for changed behavior. Mock network services; tests must not need paid API credentials.
5. Run the quality checks listed in the README and review `git diff` before sharing changes.

## Code practices

- Use Ruff for linting, import sorting, and formatting.
- Validate all input server-side; retain Django CSRF protection and enforce user ownership on private records.
- Keep provider credentials in environment variables. Never log credentials, personal data, or full provider responses.
- Treat seed data as repeatable and synthetic. Do not put real user records in fixtures.
- Add migrations only for intentional model changes and review them before applying.
- Document endpoint changes in `docs/api/ENDPOINT_REFERENCE.md` and schema changes in `db/` documentation.

## Pull request checklist

- [ ] Behavior is covered by tests.
- [ ] `python manage.py check` and migration checks pass.
- [ ] `ruff check .` and `ruff format --check .` pass.
- [ ] No secrets, local databases, or user uploads are included.
- [ ] Documentation reflects the implementation.

There is no contribution license grant or license statement in this repository; do not assume one.
