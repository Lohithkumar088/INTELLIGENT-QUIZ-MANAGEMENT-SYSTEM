# Refactoring report

## Scope

The changes refactor the existing Django project in place. They keep the current app structure and models, preserve migrations, and focus on security, validation, repeatable data loading, tests, maintainability, and documentation. No wholesale UI rewrite or new service infrastructure was introduced.

## Main changes

- Upgraded Django to 5.2.20, configured environment-based settings, and added a usable login redirect name.
- Removed a hard-coded provider credential from the helper and disabled the fixed-password account recovery behavior. Added explicit opt-in guards to synthetic data mutators.
- Removed seed/recovery execution from the build script; added an idempotent Django seed command and made legacy question seeders avoid destructive clears.
- Made user state changes POST/CSRF protected, validated feedback and quiz inputs, limited quiz submissions to the active user-owned attempt/question set, and enforced owner checks for private attempts and answers.
- Added an avatar size limit, safe JSON chart embedding, per-user analytics/category scoping, and safer logs/error responses.
- Added a scoring service, tests and GitHub Actions CI; added Ruff, coverage, Bandit, and pip-audit configuration.
- Added a local SQLite schema snapshot, ER diagram, data dictionary, operational database docs, and project/API/architecture/security/testing/deployment docs.

## Performance work

The 28-day activity heatmap now reads grouped daily counts in one ORM query instead of issuing one count query for each day. Quiz review prefetches the current user's feedback rather than querying feedback per answer. These are code-path query reductions; no database benchmark or response-time measurement was run. Other analytics calculations still perform week-by-week queries.

## Compatibility and data

- The public history path `/quizzes/history/` is retained; the shadowing duplicate route was removed.
- POST and CSRF are now required for logout, retake, continue, answer feedback, quiz submission, and JSON feedback/explanation writes.
- No model migration was created. Migration history remains unchanged.
- Local SQLite data and user uploads remain on disk. `db.sqlite3` is ignored and will be removed from the Git index in a staged change only.

## Remaining technical debt

- Session state still stores active question IDs; session loss limits quiz continuation.
- Generated questions and attempts use category/subcategory text rather than foreign keys and lack a database uniqueness constraint for duplicate generated content.
- The default email backend is console; base settings default to SQLite and filesystem media.
- `dashboard` remains an installed thin app; the learner dashboard is implemented in `users`.
- External AI depends on provider availability and has no live-service verification here.
- Current tests exceed the 90% application-code coverage target, but do not cover every branch, visual behavior, concurrency, or production integration.

See [final validation](FINAL_VALIDATION_REPORT.md) for command results and precise repository status.
