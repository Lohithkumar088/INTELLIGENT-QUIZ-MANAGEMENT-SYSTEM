# Final validation report

**Validation date:** 2026-12-10
**Repository:** Intelligent Quiz Management System
**Branch:** `main`
**Commit/push/PR:** none

## Repository changes

- Baseline audit: 83 tracked files plus 2 pre-existing untracked user files reviewed and preserved.
- Created: 56 files for configuration, tests/support, database resources, CI, and documentation.
- Modified by this work: 44 tracked files, excluding the pre-existing user edits to `AWS_HOSTING_GUIDE.md` and `db.sqlite3`.
- Moved: 0. Removed from the working directory: 0.
- Git index: one staged removal of `db.sqlite3` from tracking. The local SQLite file is still present. Its pre-refactor baseline SHA-256 was `e41f8872713b684bfa467a0ddbe483c0e055f69005d2101039a8b64fdfa9f3f8`; it is a live application database and may change during local app use.
- The user's modified AWS guide, local database contents, untracked production settings, and avatar were not changed or deleted. The local production settings and uploaded avatar are ignored by path; the tracked default avatar remains.

## Code quality

- `ruff check .`: passed.
- `ruff format --check .`: passed.
- `python manage.py check`: passed with no issues.
- `python manage.py makemigrations --check --dry-run`: passed; no model changes detected.
- `bash -n build.sh`: passed.
- `git diff --check`: passed after normalizing line endings in task-modified text files. The pre-existing AWS guide was excluded from normalization.
- Duplicate `AIQuestion` matches now reuse the oldest matching row deterministically; regression coverage confirms the duplicate rows and their contents remain intact.
- CI is configured in `.github/workflows/ci.yml` for Python 3.11, but was not run on GitHub.

## Testing results

- Application URL patterns: 26 discovered and all 26 have at least one test request. This is route-pattern coverage, not complete method/branch coverage. Django admin routes are excluded from the application count.
- Total tests: 85; passed 85; failed 0; skipped 0.
- Test layers: 17 service/form-validation tests and 68 view/database integration tests.
- Primary-label scenarios: 47 positive/edge-success and 38 negative/security/provider-failure test methods. Forty-nine methods cover security or data-integrity behavior. Counts classify test methods; several methods assert both successful and rejected behavior.
- Application-code coverage: **88.9%**, branch-aware, with test modules, migrations, admin modules, and app config excluded by `pyproject.toml`.
- Provider tests mock both OpenAI and Ollama. A local Qwen 3.5 4B smoke test generated 10 unique questions in 22.6 seconds and an explanation in 1.9 seconds through Ollama's local API; no paid provider call was made.
- Django's test runner created/destroyed its isolated test database. The duplicate-row fix and test run did not edit or delete rows in the local application database.

## Database

- The current local SQLite schema snapshot contains 20 tables, including Django framework and application tables.
- `db/schema.sql` is schema-only and contains no application row data. `db/DATA_DICTIONARY.md` and Mermaid ER documentation were generated from the current schema/model metadata.
- No migration was generated or applied to the user's local database during testing.
- `db.sqlite3` was tracked at baseline. It remains on disk, is now ignored, and is staged for removal from the Git index so future commits will not include it. This is reversible by the user without losing the local file.

## Security

- Removed the hard-coded provider key from the working tree and replaced the fixed-password account recovery script with a safe management-command notice.
- Hardened session-authenticated writes with POST/CSRF requirements, validation, attempt/answer ownership checks, avatar size limits, and safer feedback/chart handling.
- Demo account/stat mutation scripts require `DEBUG=True` plus `IQMS_ALLOW_DEMO_DATA_MUTATION=1`; the build script no longer runs seed or recovery scripts.
- `Bandit` completed with no findings in its configured application scan.
- `pip-audit -r requirements-dev.txt`: no known vulnerabilities found at scan time (includes application and development dependencies).
- **Required action:** a provider credential was present in Git history before this refactor. Rotate it. If the old recovery script was ever used against a live account, reset that account's password and review its privileges/data. History was not rewritten.
- Remaining security work: validate production HTTPS/cookie/proxy/email/database settings with the actual host; add dedicated XSS/SQL injection payload tests and unauthorized admin checks; conduct a deployment security review.

## Documentation

- Created the professional root README, contribution/security/changelog docs, audit and requirements docs, local setup/configuration/user/developer guides, refactoring and validation reports.
- Added system/high- and low-level designs, class/sequence/data-flow diagrams, and a complete endpoint inventory with HTML/JSON distinctions.
- Added database schema, ER diagram, dictionary, design/setup/backup/query/seed docs.
- Added testing strategy, 85-method catalog, endpoint matrix, execution guide and actual test report.
- Added deployment, AWS reference, troubleshooting, security audit and configuration docs.
- No OpenAPI or Postman artifacts were generated because the application is predominantly server-rendered Django HTML, not a REST API.

## Git status

- Current branch remains `main`; no remote configuration was changed.
- The only staged change is removal of the tracked database from the Git index; the local database file is preserved.
- The AWS guide and database already had user changes before this task; both are preserved.
- No commit, push, pull request, merge, branch switch, or remote operation was performed.

## Runtime and remaining limitations

- The isolated validation environment used Python 3.15.2 and Django 5.2.20. The repository deployment runtime is Python 3.11.8; Python 3.11 was not available for local execution, so that exact interpreter was not verified here.
- No live AWS deployment, real email delivery, external AI request, load test, browser accessibility audit, or production smoke test was performed.
- Application-code coverage is 88.9%, but branch gaps remain in analytics, image resizing, provider response handling, and view edge cases. The 26/26 endpoint count does not mean every route method and branch is covered.
- SQLite, local media and console email are current defaults. Active quiz question IDs remain session-held; concurrent submission safety and generated-question uniqueness are not enforced by database constraints.
- The root AWS hosting guide had uncommitted user edits before this work and was intentionally left untouched. Review it against the new deployment checklist before using it.
