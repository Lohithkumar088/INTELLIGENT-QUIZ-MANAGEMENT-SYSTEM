# Endpoint test matrix

All 26 application URL patterns have at least one request exercised by the current suite. This is **pattern coverage**, not exhaustive HTTP-method or branch coverage. Django admin is excluded as a built-in framework namespace.

| Route name | Test coverage | Coverage detail |
|---|---|---|
| `home` | `test_public_auth_pages_render` | Public GET |
| `register` | `test_registration_creates_user_and_profile`; `test_registration_rejects_duplicate_username` | Valid and duplicate POST |
| `login` | `test_login_accepts_valid_credentials`; `test_login_rejects_invalid_credentials` | Valid and invalid credentials |
| `logout` | `test_logout_requires_post_and_ends_session` | GET rejected; POST clears session |
| `profile` | `test_private_pages_redirect_anonymous_visitors`; `test_authenticated_profile_page_renders`; `test_profile_form_updates_user_and_profile` | Anonymous GET, owner GET and owner update |
| `change_password` | `test_change_password_updates_the_authenticated_user`; `test_private_pages_redirect_anonymous_visitors` | Valid POST and anonymous redirect |
| `password_reset` | `test_password_reset_pages_are_registered` | Public GET |
| `password_reset_done` | `test_password_reset_pages_are_registered` | Public GET |
| `password_reset_confirm` | `test_password_reset_pages_are_registered` | Invalid-token GET |
| `password_reset_complete` | `test_password_reset_pages_are_registered` | Public GET |
| `categories` | `test_public_auth_pages_render` | Public GET |
| `my_quizzes` | `test_private_pages_redirect_anonymous_visitors` | Anonymous GET only |
| `history` | `test_history_page_renders_for_authenticated_user`; `test_private_pages_redirect_anonymous_visitors` | Authenticated and anonymous GET |
| `review_quiz` | `test_owner_can_review_a_quiz`; `test_review_page_hides_another_users_attempt` | Owner and non-owner |
| `retake_quiz` | `test_retake_post_creates_a_new_owned_attempt`; `test_retake_redirects_for_an_attempt_owned_by_another_user`; `test_retake_redirects_when_no_questions_are_available` | Owner, non-owner, and empty-question paths |
| `continue_quiz` | `test_continue_post_resumes_an_owned_attempt`; `test_continue_redirects_when_no_question_set_exists` | Owner resume and empty-question path |
| `give_feedback` | `test_answer_feedback_cannot_modify_another_users_answer`; `test_owner_can_submit_answer_helpfulness_feedback` | Cross-owner rejection and owner POST success |
| `submit_feedback` | feedback malformed/valid/CSRF/update tests | Bad JSON, valid create/update, invalid fields and CSRF rejection |
| `submit_text_feedback` | `test_owner_can_submit_text_feedback` | Owner form integration |
| `help_page` | `test_private_pages_redirect_anonymous_visitors`; `test_help_page_renders_for_authenticated_user` | Anonymous redirect and signed-in GET |
| `quiz_categories` | `test_quiz_category_page_renders_for_authenticated_users`; `test_quiz_pages_require_authentication` | Authenticated and anonymous |
| `subcategory_selection` | selection validation, successful preparation, duplicate-row reuse, unique-count shortfall, count boundary, malformed candidate, and auth tests | Valid/invalid inputs, duplicate question rows are preserved, short quizzes are rejected, auth; not all form boundaries |
| `quiz_start` | create, resume, invalid session/count, and auth tests | Successful start/resume and rejection paths |
| `quiz_submit` | submission success, method, invalid/state tests | Success and multiple rejection cases |
| `quiz_results` | results success, missing session, owner scope and auth tests | Owner, invalid state, non-owner, missing-auth behavior |
| `generate_explanation_ajax` | malformed, missing/unknown ID, owner, cached result, and provider failure tests | JSON error, privacy, success/cache, provider failure |

## Interpretation

Pattern coverage is 26/26 (100%). Several routes are checked for only selected methods or branches, as noted in the table. This must not be read as 100% scenario coverage.
