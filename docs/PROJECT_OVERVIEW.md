# Project overview

## Purpose

The Intelligent Quiz Management System lets learners register, choose a subject and difficulty, complete multiple-choice quizzes, review results and explanations, provide feedback, and view personal progress. It is a server-rendered Django site backed by the Django ORM.

## Current modules

- `users`: Django account views/forms, profile/avatar, quiz history, review, feedback, activity summary, and dashboard analytics.
- `quizzes`: category and quiz models, generated question model, attempt and answer records, quiz workflow, scoring service, AI question and explanation services.
- `dashboard`: installed but has no independent dashboard service or route; current learner dashboards are in `users`.
- `Intelligent_Quiz`: settings and root URLs. `templates/` and `static/` supply presentation assets.

## Technology and integrations

Python 3.11 is specified for deployment; Django 5.2 is used by the refactor. SQLite is the default database. The application uses Django authentication, templates, sessions, email password reset (console backend by default), Pillow for avatars, WhiteNoise for static files, and optional OpenAI or local Ollama providers. Provider calls are not required for test execution.

## Main user workflow

1. Register or log in.
2. Choose a category, then a subcategory, difficulty, and question count.
3. The server obtains valid questions from the configured generation service or stored-question fallback and records their IDs in the session.
4. The learner submits answers. The server validates the active attempt and options, calculates a percentage, records answers and activity, and redirects to results.
5. The learner reviews answers, explanations, history, or personal analytics and may submit feedback.

## Known limitations

- SQLite is the default configuration; production database selection is not configured in the tracked settings module.
- Active question IDs and the active attempt pointer are kept in a browser session. The attempt/answer rows are durable, but there is no persisted complete question manifest for recovery across lost sessions.
- The default email backend prints reset mail to the console; production email delivery must be configured.
- The application has no dedicated REST API, OpenAPI document, or Postman collection because the real interface is mostly HTML.
- OpenAI availability, quality, latency, and rate limits depend on its external service. Local Ollama depends on the model installed and available memory; automated tests mock both providers.
- There is no automated concurrent-submit protection at the database constraint level and no database uniqueness constraint for generated question content.
- `dashboard` has no stand-alone behavior at present, and legacy quiz/question models coexist with the AI question/attempt flow.
- No deployed environment was available for end-to-end verification.

See [functional requirements](FUNCTIONAL_REQUIREMENTS.md), [architecture](architecture/SYSTEM_DESIGN.md), and [limitations/security](security/SECURITY_AUDIT.md).
