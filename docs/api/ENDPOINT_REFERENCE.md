# Endpoint reference

Root routes are composed from `users.urls`; quiz routes are mounted below `/quizzes/`. This table covers 26 app-owned route patterns. Methods describe the implemented view contract. Django admin is mounted separately at `/admin/` and is not counted as an application route pattern.

| Path | Name | Methods | View | Auth / access | Request and response | Side effects / errors |
|---|---|---|---|---|---|---|
| `/` | `home` | GET | `users.home_view` | Public | HTML home page | None |
| `/register/` | `register` | GET, POST | `users.register_view` | Public | HTML form; POST username/email/password fields | Creates Django User and Profile; validation renders errors |
| `/login/` | `login` | GET, POST | `users.login_view` | Public | HTML form; POST username/password/optional remember | Authenticates and starts session; invalid credentials render generic error |
| `/logout/` | `logout` | POST | `users.logout_view` | Session may be anonymous; CSRF | Form POST | Ends session; GET returns 405 |
| `/profile/` | `profile` | GET, POST | `users.profile_view` | Login required | HTML profile/password forms; multipart avatar | Updates own user/profile/password; avatar max 5 MB |
| `/change-password/` | `change_password` | GET, POST | `users.change_password` | Login required | HTML form with old/new password | Changes current user's password; invalid form rerenders |
| `/password_reset/` | `password_reset` | GET, POST | Django `PasswordResetView` | Public | Email form | Sends reset via configured email backend; redirects to done view |
| `/password_reset/done/` | `password_reset_done` | GET | Django `PasswordResetDoneView` | Public | HTML | Informational |
| `/reset/<uidb64>/<token>/` | `password_reset_confirm` | GET, POST | Django `PasswordResetConfirmView` | Valid reset token | New password form | Changes password when token is valid |
| `/reset/done/` | `password_reset_complete` | GET | Django `PasswordResetCompleteView` | Public | HTML | Informational |
| `/categories/` | `categories` | GET | `users.categories_view` | Public | HTML category/subcategory list | None |
| `/my-quizzes/` | `my_quizzes` | GET | `users.my_quizzes_view` | Login required | HTML; query filters include category, subcategory, search, rows, page | Reads only current user's attempts and summaries |
| `/quizzes/history/` | `history` | GET | `users.quiz_history_view` | Login required | HTML; category, search, sort, rows, page query values | Reads only current user's attempts |
| `/quiz/<attempt_id>/review/` | `review_quiz` | GET | `users.review_quiz_view` | Login required; owner only | HTML attempt review | Non-owner/nonexistent attempt returns 404 |
| `/quiz/<attempt_id>/retake/` | `retake_quiz` | POST | `users.retake_quiz_view` | Login required; owner only; CSRF | Form POST, no body fields required | Creates a new attempt and changes session; missing/empty source redirects to categories; GET returns 405 |
| `/quiz/<attempt_id>/continue/` | `continue_quiz` | POST | `users.continue_quiz_view` | Login required; owner and incomplete attempt; CSRF | Form POST | Sets active session and activity; unavailable attempt redirects; GET returns 405 |
| `/give-feedback/<answer_id>/` | `give_feedback` | POST | `users.give_feedback` | Login required; answer owner only; CSRF | `helpful=true` or other value | Updates answer helpful flag; redirects to safe same-host referrer or history |
| `/feedback/submit/` | `submit_feedback` | POST JSON | `users.submit_feedback_view` | Login required; CSRF | `{ "question_id": number, "feedback_type": "helpful" | "not_helpful" | "text" }`; JSON response | Creates/updates user's feedback; malformed/invalid JSON 400; missing question 404 |
| `/feedback/text/` | `submit_text_feedback` | POST JSON | `users.submit_text_feedback_view` | Login required; CSRF | `{ "question_id": number, "feedback_text": "..." }`, nonblank, max 2000 chars | Creates/updates feedback; invalid data 400; missing question 404 |
| `/help/` | `help_page` | GET | `users.help_view` | Login required | HTML help page | None |
| `/quizzes/categories/` | `quiz_categories` | GET | `quizzes.categories_view` | Login required | HTML category list | None |
| `/quizzes/category/<category_id>/select/` | `subcategory_selection` | GET, POST | `quizzes.subcategory_selection` | Login required; CSRF for POST | POST subcategory ID, difficulty Easy/Medium/Hard, count 1–50 | May call question service and save/reuse validated AIQuestion rows; errors render form |
| `/quizzes/quiz/start/` | `quiz_start` | GET | `quizzes.quiz_start` | Login required | Session metadata and selected IDs | Creates or resumes own incomplete attempt; invalid state redirects to categories |
| `/quizzes/quiz/submit/` | `quiz_submit` | POST | `quizzes.quiz_submit` | Login required; CSRF | Form field `question_<id>` with one allowed option | Saves answers, score, completion and activity in transaction; bad IDs/options return 400 |
| `/quizzes/quiz/results/` | `quiz_results` | GET | `quizzes.quiz_results` | Login required; active attempt owner | HTML results based on current session | Missing attempt/question context redirects to quiz start |
| `/quizzes/ajax/generate-explanation/` | `generate_explanation_ajax` | POST JSON | `quizzes.generate_explanation_ajax` | Login required; answer owner; CSRF | `{ "answer_id": number }`; returns explanation and cached flag | Missing/malformed data 400; missing/non-owned answer 404; provider failure 502 |

## Access and response conventions

- Login-required HTML requests normally redirect to Django's configured login URL (the root-mounted `login` view).
- HTML form failures generally rerender the same template with form or page error messages.
- Valid form writes generally redirect; quiz submission redirects to results.
- JSON success bodies use `success: true`. JSON validation errors use `success: false` with an `error` string.
- CSRF failures return 403; unsupported method decorators return 405.
- Admin is served by Django's admin site and requires staff/superuser permissions; it has its own generated route namespace.

Query/body details should be kept synchronized with the named view implementation when behavior changes.
