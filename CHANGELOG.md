# Changelog

This file records the local repository refactor. No release has been published.

## Unreleased

### Security

- Removed a tracked hard-coded provider credential and replaced account recovery behavior with safe Django management guidance.
- Made synthetic account/stat mutation scripts require explicit development-only opt-in.
- Added environment-driven Django security configuration, CSRF-protected POST actions, upload size validation, and ownership-scoped quiz/feedback operations.

### Application

- Added tests for registration, profiles, quiz lifecycle, scoring, feedback, ownership, and safe question seeding.
- Added reusable scoring functions and an idempotent `seed_questions` management command.
- Reduced per-day activity queries to one grouped database query and prefetched feedback for quiz reviews.

### Maintenance

- Updated Django to 5.2 LTS and constrained dependencies; added Ruff, Bandit, coverage, and pip-audit configuration.
- Added local CI and documentation for setup, architecture, routes, security, tests, and database operations.
- Added SQLite, local production-settings, and uploaded-avatar ignore rules while keeping the tracked default avatar. The local database remains on disk; it is scheduled to be removed from Git tracking without deleting the local copy.

### Compatibility notes

- The quiz history URL remains `/quizzes/history/`; the duplicate unreachable route was removed.
- Logout, retake, continue, quiz submission, and feedback writes require POST and CSRF tokens.
- No database migration was generated for this refactor.
