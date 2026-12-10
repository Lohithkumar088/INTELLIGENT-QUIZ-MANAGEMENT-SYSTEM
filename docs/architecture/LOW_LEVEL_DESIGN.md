# Low-level design

## Modules and responsibilities

| Module | Responsibility |
|---|---|
| `users.views` | Registration, authentication, profile, attempt history/review, feedback, help and learner analytics. |
| `users.forms` | User registration/update and profile validation, including avatar size. |
| `users.models.Profile` | One-to-one user profile, avatar storage, and bounded image resizing. |
| `quizzes.views` | Category/subcategory selection, attempt setup, answer submission, results and explanation JSON action. |
| `quizzes.services.ai_questions` | Provider-backed question generation and local fallback behavior. |
| `quizzes.services.ai_utils` | Optional OpenAI/Ollama explanation call and graceful fallback. |
| `quizzes.services.ollama_client` | Sends bounded, structured chat requests to the local Ollama API. |
| `quizzes.services.scoring` | Pure answer comparison and score percentage calculation. |
| `quizzes.models` | Taxonomy, legacy quiz/question records, generated question, attempt, answer, activity, feedback. |
| `quizzes.management.commands.seed_questions` | Idempotent insertion of the curated question bank. |

## Main entities

- `Category` owns `Subcategory` records and legacy `Quiz` records.
- `Quiz` owns legacy `Question` rows. These are not the current generated-attempt question path.
- `AIQuestion` stores generated question text/options/answer plus review metadata. Its category/subcategory are plain strings.
- `UserQuizAttempt` belongs to a Django user and stores category/subcategory/difficulty as strings, score, timestamps and completion state.
- `UserAnswer` links one attempt and one AIQuestion and stores response, correctness, explanation, and optional learning references.
- `QuestionFeedback` belongs to a user and AIQuestion.
- `UserActivity` records a user's activity description and timestamp.
- `Profile` is one-to-one with Django `User`.

## Quiz flow and validation

1. `subcategory_selection` verifies category/subcategory relationship, difficulty and count (1–50).
2. `generate_questions` supplies candidate questions. The view checks text, exactly four string options, and an answer that belongs to the options.
3. Question rows are obtained or created, and selected primary keys are stored in the session.
4. `quiz_start` filters selected question IDs by category/subcategory/difficulty and creates/resumes a user-owned incomplete attempt.
5. `quiz_submit` requires POST, validates session attempt and unique question IDs, confirms question membership and option values, scores through `calculate_score`, then persists answers and attempt completion in a transaction.
6. Results are rendered for the session attempt; review/history queries require the authenticated owner.

## Exception handling

Expected invalid inputs return validation feedback, redirects, JSON errors, or HTTP 400. Unexpected provider failures are logged with context and a generic user-facing message. Logs must not include secret values. Database writes that update attempt completion and answers are transactional.

## Design patterns used

The code uses Django's MVT (Model-View-Template) structure, forms, auth middleware/decorators, ORM relations, management commands, and a small functional scoring module. No repository layer or separate API serialization layer is present.
