# Test case catalog

This catalog reflects the current Django test methods. Each test has setup and teardown isolation through Django `TestCase`.

## Service and validation tests (17)

| Test | Main assertion |
|---|---|
| `test_answer_comparison_ignores_case_and_outer_whitespace` | Normalized answer comparison behaves as intended. |
| `test_score_is_a_percentage` | Correct count maps to a percentage score. |
| `test_empty_quiz_score_is_zero` | Zero-question score is safe. |
| `test_offline_question_fallback_returns_valid_questions` | Local fallback returns usable question structures without provider access. |
| `test_offline_question_fallback_deduplicates_saved_rows_and_fills_to_ten` | Repeated saved rows do not count as extra questions; distinct local questions fill the request. |
| `test_profile_form_rejects_avatar_over_size_limit` | Profile form enforces the 5 MiB upload cap. |
| `test_question_generation_accepts_a_valid_provider_response` | Accepts a mocked valid provider question response. |
| `test_question_generation_accepts_a_valid_ollama_response` | Parses schema-shaped question output from the local Ollama provider. |
| `test_question_generation_uses_saved_fallback_for_invalid_provider_content` | Ignores invalid generated content and uses a stored question. |
| `test_question_generation_falls_back_after_provider_failure` | Uses offline questions after a mocked provider timeout. |
| `test_question_generation_rejects_invalid_counts` | Rejects question counts outside 1–50. |
| `test_ai_response_parser_accepts_fenced_json_and_rejects_bad_json` | Parses fenced JSON and safely rejects malformed JSON. |
| `test_explanation_uses_local_fallback_without_provider_key` | Returns a local explanation when no API key is set. |
| `test_explanation_uses_and_trims_provider_response` | Returns trimmed content from a mocked provider response. |
| `test_explanation_falls_back_when_provider_fails_or_returns_empty` | Uses a safe answer fallback for provider exceptions and empty content. |
| `test_explanation_uses_ollama` | Returns a trimmed explanation from the local Ollama provider. |
| `test_ollama_client_posts_structured_chat_request` | Sends the configured model, timeout, and JSON schema to the local Ollama API. |

## Account, profile, feedback and history integration tests (37)

| Test | Scenario |
|---|---|
| `test_public_auth_pages_render` | GET home, register, login, and public categories. |
| `test_registration_creates_user_and_profile` | Valid registration creates both user and one-to-one profile. |
| `test_user_creation_signal_creates_profile` | User post-save signal creates a profile. |
| `test_registration_rejects_duplicate_username` | Duplicate account input does not create another user. |
| `test_login_accepts_valid_credentials` | Valid login sets the session and redirects. |
| `test_login_rejects_invalid_credentials` | Invalid credentials do not authenticate. |
| `test_login_remember_flag_sets_two_week_expiry` | Remember option applies a two-week session expiry. |
| `test_logout_requires_post_and_ends_session` | GET is rejected; POST ends the session. |
| `test_private_pages_redirect_anonymous_visitors` | Anonymous profile/history/dashboard/password/help requests require login. |
| `test_help_page_renders_for_authenticated_user` | Authenticated help page renders. |
| `test_password_reset_pages_are_registered` | Reset pages render and invalid token does not raise. |
| `test_change_password_updates_the_authenticated_user` | Valid password change updates the current user and retains a valid session. |
| `test_change_password_renders_and_rejects_an_incorrect_old_password` | Password page renders and preserves the old password when verification fails. |
| `test_profile_password_form_updates_the_password` | Profile's password form changes the authenticated user's password. |
| `test_profile_password_form_rejects_incorrect_old_password` | Profile password form rejects an incorrect current password. |
| `test_invalid_profile_update_preserves_existing_values` | Invalid profile fields are not saved. |
| `test_authenticated_profile_page_renders` | Signed-in user sees their profile. |
| `test_profile_statistics_and_activity_heatmap` | Profile summarizes attempts, rank, badges, and activity counts. |
| `test_profile_form_updates_user_and_profile` | Valid profile form updates the current user's account and bio. |
| `test_review_page_hides_another_users_attempt` | Cross-user review request returns 404. |
| `test_answer_feedback_cannot_modify_another_users_answer` | Cross-user feedback cannot update another attempt's answer. |
| `test_owner_can_submit_answer_helpfulness_feedback` | Owner can update helpfulness on their own answer. |
| `test_answer_helpfulness_redirects_only_to_a_safe_local_referrer` | Safe local referrers are accepted and external referrers use a local fallback. |
| `test_owner_can_review_a_quiz` | Owner can view their attempt and answers. |
| `test_retake_post_creates_a_new_owned_attempt` | POST creates a new attempt for the owner. |
| `test_continue_post_resumes_an_owned_attempt` | POST restores an owned incomplete attempt. |
| `test_owner_can_submit_text_feedback` | Owner can submit permitted feedback on their answer/question. |
| `test_feedback_endpoint_rejects_malformed_json` | Invalid JSON returns an error response. |
| `test_feedback_endpoint_validates_and_saves_feedback` | Valid JSON creates/updates feedback. |
| `test_feedback_endpoint_enforces_csrf` | Missing/invalid CSRF token is rejected. |
| `test_dashboard_only_lists_the_signed_in_users_categories` | Dashboard category choices do not expose other users' values. |
| `test_dashboard_calculates_completed_and_ongoing_attempt_summaries` | Dashboard summarizes completed duration and ongoing attempts. |
| `test_history_filters_sorts_and_handles_invalid_page_size` | History applies filters/sorts and handles invalid pagination values. |
| `test_feedback_updates_existing_rows_and_rejects_invalid_fields` | Feedback updates one existing row and rejects invalid choice/text. |
| `test_retake_redirects_when_no_questions_are_available` | Retake safely redirects when no matching questions exist. |
| `test_retake_redirects_for_an_attempt_owned_by_another_user` | Retake cannot act on another user's attempt. |
| `test_continue_redirects_when_no_question_set_exists` | Continue safely redirects when no matching question set exists. |

## Quiz workflow integration tests (31)

| Test | Scenario |
|---|---|
| `test_quiz_pages_require_authentication` | Quiz category, selection, start, results, and submission require login as applicable. |
| `test_subcategory_selection_rejects_subcategory_from_another_category` | Category/subcategory relationship is enforced. |
| `test_subcategory_selection_rejects_unknown_difficulty` | Unsupported difficulty is rejected. |
| `test_subcategory_selection_prepares_valid_questions` | Valid questions are saved/reused and selected IDs enter the session. |
| `test_subcategory_selection_prepares_ten_unique_offline_questions` | A 10-question offline request creates and loads 10 distinct questions. |
| `test_subcategory_selection_reuses_oldest_duplicate_question` | Duplicate natural-key rows reuse the oldest row without deleting or changing either row. |
| `test_subcategory_selection_rejects_fewer_unique_questions_than_requested` | Refuses to start a shorter quiz when fewer distinct questions are available than selected. |
| `test_subcategory_selection_rejects_more_than_50_questions` | The maximum requested question count is enforced. |
| `test_subcategory_selection_rejects_invalid_generated_question` | Malformed generated questions are rejected without saving invalid rows. |
| `test_quiz_start_creates_attempt_and_keeps_selected_questions` | Start preserves chosen question IDs and creates an attempt. |
| `test_quiz_start_resumes_the_current_users_incomplete_attempt` | Reuses the current user's matching incomplete attempt. |
| `test_quiz_start_redirects_when_session_selection_is_invalid` | Invalid/missing session selection redirects safely. |
| `test_quiz_start_redirects_when_question_count_is_not_an_integer` | Non-integer count is rejected safely. |
| `test_quiz_category_page_renders_for_authenticated_users` | Authenticated category page renders. |
| `test_quiz_results_page_renders_for_attempt_owner` | Owner sees results. |
| `test_quiz_results_redirects_without_session_attempt` | Missing active attempt redirects to quiz setup. |
| `test_seed_question_management_command_is_idempotent` | Seed inserts once and does not duplicate on repeat. |
| `test_quiz_submit_requires_post` | GET cannot submit a quiz. |
| `test_correct_submission_saves_answer_and_score` | Valid answer is recorded and score is computed. |
| `test_unanswered_quiz_completes_with_zero_score` | Unanswered quiz completes with a zero score and no answer rows. |
| `test_wrong_answer_submission_saves_explanation_and_search_reference` | Incorrect option saves explanation and encoded search reference. |
| `test_submission_rejects_questions_outside_attempt_category` | IDs outside active attempt are rejected. |
| `test_submission_rejects_answers_not_in_the_question_options` | Arbitrary option injection is rejected. |
| `test_completed_attempt_cannot_be_submitted_twice` | Repeated submission does not rescore/duplicate a completed attempt. |
| `test_results_are_scoped_to_the_active_user` | Results cannot be viewed using another user's active attempt. |
| `test_history_page_renders_for_authenticated_user` | Signed-in history renders. |
| `test_explanation_api_rejects_malformed_json` | Malformed JSON receives a client error. |
| `test_explanation_api_rejects_missing_and_unknown_answer_ids` | Missing ID returns 400 and unknown ID returns 404. |
| `test_explanation_api_hides_another_users_answer` | Explanation request cannot inspect another user's answer. |
| `test_explanation_api_caches_the_generated_explanation` | Explanation is cached and reused. |
| `test_explanation_api_reports_provider_failure` | Provider exception returns a safe 502 JSON error. |

## Scenario classification

The current suite has 85 methods: 17 service/form-validation tests and 68 view/database integration tests. A primary-label classification assigns 47 positive/edge-success methods and 38 negative/security/provider-failure methods; some methods assert both directions. Forty-nine methods exercise security or data-integrity boundaries. These are method counts, not individual assertions or unique branches.

## Known test gaps

Not every route has every method and state combination. Avatar upload is tested at the form validation layer rather than with a full media integration; pagination extremes, provider rate limits, concurrency, SQL injection, XSS, and unauthorized admin operations need additional dedicated coverage. The route matrix reports pattern contact separately from behavior completeness.
