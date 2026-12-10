# Entity relationship diagram

```mermaid
erDiagram
    AUTH_USER ||--o| USERS_PROFILE : has
    AUTH_USER ||--o{ QUIZZES_USERQUIZATTEMPT : starts
    AUTH_USER ||--o{ QUIZZES_USERACTIVITY : generates
    AUTH_USER ||--o{ QUIZZES_QUESTIONFEEDBACK : submits
    QUIZZES_CATEGORY ||--o{ QUIZZES_SUBCATEGORY : contains
    QUIZZES_CATEGORY ||--o{ QUIZZES_QUIZ : groups
    QUIZZES_SUBCATEGORY ||--o{ QUIZZES_QUIZ : classifies
    QUIZZES_QUIZ ||--o{ QUIZZES_QUESTION : contains
    QUIZZES_USERQUIZATTEMPT ||--o{ QUIZZES_USERANSWER : has
    QUIZZES_AIQUESTION ||--o{ QUIZZES_USERANSWER : answered
    QUIZZES_AIQUESTION ||--o{ QUIZZES_QUESTIONFEEDBACK : receives

    AUTH_USER {
        int id PK
        varchar username UK
        varchar email
    }
    USERS_PROFILE {
        bigint id PK
        int user_id FK,UK
        varchar avatar
        text bio
    }
    QUIZZES_CATEGORY {
        bigint id PK
        varchar name
        text description
    }
    QUIZZES_SUBCATEGORY {
        bigint id PK
        bigint category_id FK
        varchar name
    }
    QUIZZES_QUIZ {
        bigint id PK
        bigint category_id FK
        bigint subcategory_id FK
        varchar difficulty
    }
    QUIZZES_QUESTION {
        bigint id PK
        bigint quiz_id FK
        text question_text
    }
    QUIZZES_AIQUESTION {
        bigint id PK
        varchar category
        varchar subcategory
        varchar difficulty
        text question_text
        text options_json
    }
    QUIZZES_USERQUIZATTEMPT {
        bigint id PK
        int user_id FK
        varchar category
        varchar subcategory
        varchar difficulty
        float score_percentage
        bool completed
    }
    QUIZZES_USERANSWER {
        bigint id PK
        bigint attempt_id FK
        bigint question_id FK
        varchar user_answer
        bool is_correct
    }
    QUIZZES_USERACTIVITY {
        bigint id PK
        int user_id FK
        varchar activity_type
        datetime timestamp
    }
    QUIZZES_QUESTIONFEEDBACK {
        bigint id PK
        int user_id FK
        bigint question_id FK
        varchar feedback_type
    }
```

`AIQuestion.category/subcategory` and `UserQuizAttempt.category/subcategory` are text values, not foreign keys. The diagram omits Django framework tables such as sessions, permissions, and migration history; see [data dictionary](DATA_DICTIONARY.md) for the complete SQLite table inventory.
