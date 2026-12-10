# Functional requirements

These requirements describe behavior confirmed in the source and tests. They are not a promise of behavior beyond the current implementation.

| ID | Capability | Current behavior |
|---|---|---|
| FR-01 | Account registration | A visitor can submit the registration form; the app creates a Django user and profile. |
| FR-02 | Authentication | Users can sign in/out; logout is POST-only. Django password reset views are registered. |
| FR-03 | Profile | An authenticated user can edit username, email, bio, and avatar; uploaded images are capped at 5 MB and resized. |
| FR-04 | Password | Authenticated users can change their password; password-reset pages use Django auth views. |
| FR-05 | Category browsing | Public `/categories/` shows configured categories and subcategories. |
| FR-06 | Quiz selection | Authenticated user chooses subcategory, one of Easy/Medium/Hard, and 1–50 questions. |
| FR-07 | Question preparation | The server validates provider/fallback question structure, stores valid questions, and tracks selected IDs in session. |
| FR-08 | Quiz attempt | The server creates or resumes an incomplete attempt for the active session and renders the selected questions. |
| FR-09 | Quiz submission | POST submissions are limited to the active attempt's questions and allowed options; one completed attempt cannot be submitted again. |
| FR-10 | Results and review | The user sees score/results and can open a review for their own attempt. |
| FR-11 | History | An authenticated user sees their quiz history and can retake/continue using POST actions. |
| FR-12 | Feedback | The authenticated user can submit per-user feedback for an existing question; answer-helpfulness updates are limited to the user's own answer. JSON feedback endpoints validate input and require CSRF. |
| FR-13 | Analytics | The authenticated user sees their own activity, score and category summaries. |
| FR-14 | Admin | Django admin is available to authorized staff users for registered models. |
| FR-15 | Question seed | `manage.py seed_questions` inserts the curated question set without clearing existing rows and can be rerun. |

## Not currently provided

No public REST API, user-facing quiz authoring interface, external email delivery configuration, live analytics stream, or separate dashboard app workflow is present.
