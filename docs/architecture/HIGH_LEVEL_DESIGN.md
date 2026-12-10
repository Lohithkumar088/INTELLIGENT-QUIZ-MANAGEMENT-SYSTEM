# High-level design

## Architecture style

The application is a conventional Django monolith. It renders pages on the server and exposes only a small set of JSON actions. There are no microservices, queue workers, Redis/Kafka dependencies, or Django REST Framework API resources in the current implementation.

```mermaid
flowchart TB
    U[Unauthenticated visitor]
    L[Authenticated learner]
    A[Staff administrator]
    D[Django URL and middleware layer]
    UV[users views]
    QV[quizzes views]
    T[Templates and static files]
    M[(Django ORM database)]
    P[Optional AI provider]
    U --> D
    L --> D
    A --> D
    D --> UV
    D --> QV
    UV --> M
    QV --> M
    QV -. question/explanation call .-> P
    UV --> T
    QV --> T
    T --> D
```

## Authentication architecture

Django authentication validates credentials and stores identity in a session. Middleware populates `request.user`. Views use `login_required` for personal resources, owner-filtered queries for attempts/answers, and POST+CSRF for mutations. Admin access is managed by Django staff/superuser permissions.

## Request lifecycle

Browser request → security/session/CSRF/auth middleware → URL routing → view validation → service/ORM → transaction if needed → template/JSON/redirect → browser.

## Database architecture

The default is SQLite. Foreign keys relate users to profile/attempt/activity/feedback and attempts to answers; questions referenced by answers are generated `AIQuestion` objects. Category metadata is partly represented as text on generated questions and attempts. The detailed current schema and cardinalities are in `db/`.

## External integration boundary

The app supports optional OpenAI APIs and a local Ollama service for question generation and explanations. Provider errors are handled in the service path; the app may rely on distinct stored or built-in questions. The Gemini helper is isolated from the learner workflow. No paid API is needed for local tests.

## Deployment model

The supported source runtime is Python 3.11.8. The build script installs requirements, collects static files, and applies migrations. WhiteNoise is configured for static serving. Production email, secret management, database choice, media persistence, TLS and monitoring must be configured for the actual host. No automatic deployment is configured in CI.

## Security boundaries

Browser inputs are untrusted; Django form/view validation and CSRF middleware guard writes. User-owned records are queried with the current user. Secrets come from environment variables. The local database and media are stateful data and must be backed up independently from source deployments.

## Scalability considerations

The monolith can be scaled vertically without new infrastructure. Multiple web instances require shared durable database, session and media backends. SQLite and local filesystem media are single-host defaults; no scaling target or benchmark has been measured.
