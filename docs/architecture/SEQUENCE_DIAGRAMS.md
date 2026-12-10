# Sequence diagrams

The diagrams describe flows in the current Django application. External AI calls are optional and may fall back to stored questions or generic explanations.

## Registration

```mermaid
sequenceDiagram
    actor Visitor
    participant URL as users.urls
    participant View as register_view
    participant Form as UserRegisterForm
    participant DB as Django ORM
    Visitor->>URL: POST /register/ (CSRF)
    URL->>View: dispatch request
    View->>Form: validate submitted fields
    Form-->>View: valid / errors
    alt valid
        View->>DB: save User and get_or_create Profile
        View-->>Visitor: redirect home with message
    else invalid
        View-->>Visitor: render form errors
    end
```

## Login

```mermaid
sequenceDiagram
    actor User
    participant View as login_view
    participant Auth as Django authenticate/login
    participant Session
    User->>View: POST credentials (CSRF)
    View->>Auth: authenticate(request, username, password)
    alt credentials valid
        Auth-->>View: user
        View->>Session: login and set session expiry
        View-->>User: redirect home
    else invalid
        View-->>User: login page and generic error
    end
```

## Question selection and quiz start

```mermaid
sequenceDiagram
    actor Learner
    participant View as subcategory_selection
    participant Service as generate_questions
    participant DB as AIQuestion / attempt
    participant Session
    Learner->>View: POST subcategory, difficulty, count
    View->>View: validate membership and count 1..50
    View->>Service: generate candidate questions
    Service-->>View: provider or stored question data
    View->>DB: validate and get_or_create questions
    View->>Session: write selected question IDs and metadata
    View-->>Learner: redirect quiz_start
    Learner->>DB: GET quiz_start with authenticated session
    DB-->>Learner: load questions and create/resume owned attempt
    Note over Learner,Session: Question IDs and current attempt pointer remain session state.
```

## Answer submission and scoring

```mermaid
sequenceDiagram
    actor Learner
    participant View as quiz_submit
    participant Scoring as scoring service
    participant DB as ORM transaction
    Learner->>View: POST answers with CSRF token
    View->>DB: load session attempt owned by learner
    View->>DB: validate selected question membership and options
    View->>Scoring: answers_match / calculate_score
    Scoring-->>View: correctness and percentage
    View->>DB: save answers, complete attempt, add activity
    DB-->>View: commit
    View-->>Learner: redirect to results
```

## Result/review and dashboard

```mermaid
sequenceDiagram
    actor Learner
    participant View as users/quizzes view
    participant DB as ORM
    Learner->>View: GET results/history/review/dashboard
    View->>DB: select authenticated user's attempt/activity data
    DB-->>View: scoped rows and aggregates
    View-->>Learner: render HTML template
```

## AI question generation

```mermaid
sequenceDiagram
    participant View as subcategory_selection
    participant Service as generate_questions
    participant Provider as Optional OpenAI API or local Ollama
    participant DB as AIQuestion
    View->>Service: request category, subcategory, difficulty and count
    Service->>Provider: configured request when credentials exist
    alt provider response is usable
        Provider-->>Service: candidate question content
    else provider unavailable or response invalid
        Service->>DB: load matching stored questions (fallback path)
        DB-->>Service: stored candidates
    end
    Service-->>View: candidate list
    View->>DB: validate and persist/reuse questions
```
