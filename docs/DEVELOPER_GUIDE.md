# Developer guide

## Where to change code

- Account/profile/history views: `users/views.py`; forms and avatar rules: `users/forms.py`, `users/models.py`.
- Quiz and JSON views: `quizzes/views.py`; scoring: `quizzes/services/scoring.py`; external question and explanation services: `quizzes/services/`.
- Models and admin: `quizzes/models.py`, `users/models.py`, and each app's `admin.py`.
- URLs: `users/urls.py`, `quizzes/urls.py`, and `Intelligent_Quiz/urls.py`.
- Presentation: `templates/`, `static/`.
- Curated question bank: `seed_questions.py` and the `seed_questions` management command.

## Development loop

1. Create an isolated environment and configure `.env` from `.env.example`.
2. Make a focused change and add a regression test in the relevant app's `tests.py`.
3. Mock provider calls and verify ownership, CSRF, validation, and database effects.
4. Run Ruff, Django checks, migration consistency, and tests.
5. Update endpoint/database docs when behavior or schema changes.

## Database changes

Keep Django migrations authoritative. Generate migrations only for actual model changes, inspect the SQL and data effects, and back up the target database before application. No refactor migrations are pending.

## Test implementation notes

Tests use Django `TestCase` and `Client`. The application suite uses offline question generation paths and a test database. Do not use the tracked SQLite file as a test fixture or add real user details to test data.

## Logging and errors

Use module loggers for operational exceptions. Return user-safe validation errors, and do not log provider secrets, passwords, or full user-submitted sensitive text.
