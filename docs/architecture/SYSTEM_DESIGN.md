# System design

## System overview

IQMS is a Django monolith serving HTML pages and a few JSON actions. Django's request middleware, URL resolver, views, ORM, templates, auth/session framework, and configured services run in one application process. SQLite and local media are defaults. Optional OpenAI integration is invoked by the quiz question/explanation services.

```mermaid
flowchart LR
    Browser[Browser]
    Web[Django WSGI application]
    Auth[Django auth and session]
    Users[users app]
    Quizzes[quizzes app]
    Templates[Templates and static assets]
    DB[(SQLite default)]
    AI[Optional OpenAI API or local Ollama]
    Media[(Local media files)]
    Browser -->|HTTP HTML / JSON actions| Web
    Web --> Auth
    Web --> Users
    Web --> Quizzes
    Users --> DB
    Quizzes --> DB
    Users --> Templates
    Quizzes --> Templates
    Users --> Media
    Quizzes -. generation / explanation .-> AI
    Templates --> Web
    Web -->|HTTP response| Browser
```

## Components

- `Intelligent_Quiz`: settings, middleware, root URL configuration, WSGI/ASGI entry points.
- `users`: authentication and account flows, profile, quiz history/review, feedback and learner analytics.
- `quizzes`: category selection, generated-question flow, attempts, answer persistence, scoring, explanations.
- `dashboard`: installed Django app with no independent route or business workflow currently.
- Django templates and static assets: server-rendered interface and browser-side behavior.
- `db`: schema snapshot and operational documentation; migrations are authoritative.

## Request and response

1. Browser submits an HTTP request with the session cookie and, for writes, CSRF token.
2. Django middleware handles security, sessions, common behavior, CSRF, authentication, messages, and clickjacking headers.
3. Root and app URL patterns dispatch to a function view or Django auth class-based view.
4. The view validates request state, uses ORM operations and services, then renders a template, returns JSON/400, or redirects.
5. Template/static data is returned to the browser. Writes use transactions where answer and attempt state must remain consistent.

## Authentication and security boundaries

Django's built-in `User` and session authentication are used. Login is required for profiles, personal history/review, feedback, and quiz participation. Private attempts and answers are filtered by the authenticated user. Global CSRF middleware protects session-authenticated writes; state-changing user actions use POST. Django admin applies its staff/superuser permissions.

The tracked base settings use environment variables and are development-oriented by default. A deployment must explicitly configure secrets, host/origin allowlists, HTTPS, cookie policy, email, database, and media storage. See [security configuration](../security/SECURITY_CONFIGURATION.md).

## Data architecture

Application data is stored in relational Django models. Category/subcategory and legacy quiz/question models use foreign keys. Generated question category/subcategory and attempt category/subcategory are denormalized strings; `UserAnswer` binds a saved answer to both an attempt and an AI question. Django auth/session/admin tables share the same schema. See [ER diagram](../../db/ER_DIAGRAM.md) and [dictionary](../../db/DATA_DICTIONARY.md).

## External integrations

OpenAI calls are optional, and a local Ollama endpoint can be selected for question generation and answer explanations. Tests mock both providers; no paid AI call is needed. The Gemini model-list utility is an operator script, not an application provider. Password reset uses Django auth views; current email backend is console output.

## Deployment and scaling

The repository specifies Python 3.11.8, Gunicorn and WhiteNoise dependencies, and a build script that installs, collects static files, and migrates. No production database, object storage, email, load balancing, or monitoring implementation is committed in the tracked base configuration. Horizontal scaling requires shared session/database/media infrastructure and an operational decision about provider rate limits.
