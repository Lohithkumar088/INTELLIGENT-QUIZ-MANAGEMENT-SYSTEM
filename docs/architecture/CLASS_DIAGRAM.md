# Class and data model diagram

This diagram covers application models and Django's built-in user model. It represents the current relationships, not a proposed schema. `category` and `subcategory` on attempts/AI questions are strings and therefore do not appear as foreign keys.

```mermaid
classDiagram
    class User {
        +id PK
        +username
        +email
        +password
        +is_staff
        +is_superuser
    }
    class Profile {
        +id PK
        +user_id FK unique
        +avatar
        +bio
    }
    class Category {
        +id PK
        +name
        +description
    }
    class Subcategory {
        +id PK
        +category_id FK
        +name
        +description
    }
    class Quiz {
        +id PK
        +category_id FK
        +subcategory_id FK
        +difficulty
        +status
    }
    class Question {
        +id PK
        +quiz_id FK
        +question_text
        +option_1..option_4
        +correct_answer
    }
    class AIQuestion {
        +id PK
        +category string
        +subcategory string
        +difficulty
        +question_text
        +options JSON
        +answer
        +reviewed
    }
    class UserQuizAttempt {
        +id PK
        +user_id FK
        +category string
        +subcategory string
        +difficulty
        +score_percentage
        +completed
        +started_at
        +completed_at
    }
    class UserAnswer {
        +id PK
        +attempt_id FK
        +question_id FK
        +user_answer
        +is_correct
        +explanation
    }
    class UserActivity {
        +id PK
        +user_id FK
        +activity_type
        +description
        +timestamp
    }
    class QuestionFeedback {
        +id PK
        +user_id FK
        +question_id FK
        +feedback_type
        +feedback_text
    }
    User "1" --> "0..1" Profile : profile
    Category "1" --> "0..*" Subcategory : contains
    Category "1" --> "0..*" Quiz : classifies
    Subcategory "1" --> "0..*" Quiz : classifies
    Quiz "1" --> "0..*" Question : contains
    User "1" --> "0..*" UserQuizAttempt : attempts
    UserQuizAttempt "1" --> "0..*" UserAnswer : answers
    AIQuestion "1" --> "0..*" UserAnswer : answered as
    User "1" --> "0..*" UserActivity : activity
    User "1" --> "0..*" QuestionFeedback : submits
    AIQuestion "1" --> "0..*" QuestionFeedback : receives
```

See [data dictionary](../../db/DATA_DICTIONARY.md) for all columns and constraints.
