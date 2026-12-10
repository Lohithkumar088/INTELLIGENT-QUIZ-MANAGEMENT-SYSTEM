# Data flow

```mermaid
flowchart LR
    User[Browser / learner]
    Middleware[Django middleware: CSRF, session, auth]
    Views[users and quizzes views]
    Forms[Django forms and request validation]
    Services[Question, explanation, scoring services]
    Models[Django ORM models]
    Store[(SQLite by default)]
    Provider[Optional OpenAI API or local Ollama]
    Templates[HTML templates / JSON actions]
    Media[(Local uploaded avatars)]
    User -->|form or GET request| Middleware
    Middleware --> Views
    Views --> Forms
    Views --> Services
    Services -. optional generation/explanation .-> Provider
    Services --> Models
    Views --> Models
    Models --> Store
    Views --> Templates
    Templates -->|HTML or JSON response| User
    Views --> Media
```

## Data handling

- Browser requests carry credentials in Django forms and identity in a session cookie. Write forms are CSRF-protected.
- User account, profile, attempt, answer, activity, and feedback data is persisted through Django models.
- Current active quiz question IDs are also stored in the session; the database stores question records and the attempt/answer rows.
- Question generation may send category, subcategory, difficulty, requested count, and prompt context to the configured provider. Configure provider data handling according to the chosen account/provider terms.
- AI-generated candidate data is validated before saving. Quiz answer writes and attempt completion are grouped in a database transaction.
- The response layer renders templates or returns compact JSON to the browser. No raw database rows or provider credentials are returned.

For stored columns and relationships, see [database dictionary](../../db/DATA_DICTIONARY.md).
