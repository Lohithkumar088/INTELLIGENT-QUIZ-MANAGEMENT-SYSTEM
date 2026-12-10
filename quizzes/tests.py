import json
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from quizzes.models import (
    AIQuestion,
    Category,
    Subcategory,
    UserActivity,
    UserAnswer,
    UserQuizAttempt,
)
from quizzes.services.ai_questions import generate_questions, parse_ai_response_safely
from quizzes.services.ai_utils import call_ai_explanation_api
from quizzes.services.ollama_client import chat_completion
from quizzes.services.scoring import answers_match, calculate_score
from seed_questions import QUESTION_BANK


class ScoringServiceTests(TestCase):
    def test_answer_comparison_ignores_case_and_outer_whitespace(self):
        self.assertTrue(answers_match("  NewTons ", "newtons"))
        self.assertFalse(answers_match("Joules", "Newtons"))

    def test_score_is_a_percentage(self):
        self.assertEqual(calculate_score(3, 4), 75.0)

    def test_empty_quiz_score_is_zero(self):
        self.assertEqual(calculate_score(0, 0), 0.0)

    def test_offline_question_fallback_returns_valid_questions(self):
        with override_settings(AI_PROVIDER="offline", OPENAI_API_KEY=""):
            questions = generate_questions("Science", "Physics", "Easy", 3)

        self.assertEqual(len(questions), 3)
        for question in questions:
            self.assertEqual(len(question["options"]), 4)
            self.assertIn(question["answer"], question["options"])

    def test_question_generation_accepts_a_valid_provider_response(self):
        candidate = {
            "question": "Which unit measures force?",
            "options": ["Newtons", "Joules", "Watts", "Volts"],
            "answer": "Newtons",
        }
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps([candidate])))]
        )
        with (
            override_settings(AI_PROVIDER="openai", OPENAI_API_KEY="test-key"),
            patch("quizzes.services.ai_questions.OpenAI", return_value=client) as provider,
        ):
            questions = generate_questions("Science", "Physics", "Easy", 1)

        self.assertEqual(questions, [candidate])
        provider.assert_called_once_with(api_key="test-key", timeout=20.0, max_retries=0)

    def test_question_generation_accepts_a_valid_ollama_response(self):
        candidate = {
            "question": "Which unit measures force?",
            "options": ["Newtons", "Joules", "Watts", "Volts"],
            "answer": "Newtons",
        }
        with (
            override_settings(AI_PROVIDER="ollama", OPENAI_API_KEY=""),
            patch(
                "quizzes.services.ai_questions.ollama_chat_completion",
                return_value=json.dumps({"questions": [candidate]}),
            ) as provider,
        ):
            questions = generate_questions("Science", "Physics", "Easy", 1)

        self.assertEqual(questions, [candidate])
        self.assertEqual(provider.call_args.kwargs["max_tokens"], 1400)
        self.assertEqual(provider.call_args.kwargs["output_schema"], "json")

    def test_ollama_client_posts_structured_chat_request(self):
        response = Mock()
        response.json.return_value = {"message": {"content": '{"questions": []}'}}
        messages = [{"role": "user", "content": "Make one question."}]
        schema = {"type": "object", "required": ["questions"]}

        with (
            override_settings(
                OLLAMA_BASE_URL="http://127.0.0.1:11434",
                OLLAMA_MODEL="qwen3.5:4b",
                OLLAMA_TIMEOUT_SECONDS=30,
            ),
            patch("quizzes.services.ollama_client.requests.post", return_value=response) as post,
        ):
            content = chat_completion(
                messages,
                output_schema=schema,
                temperature=0.2,
                max_tokens=200,
            )

        self.assertEqual(content, '{"questions": []}')
        self.assertEqual(post.call_args.args[0], "http://127.0.0.1:11434/api/chat")
        self.assertEqual(post.call_args.kwargs["json"]["format"], schema)
        self.assertEqual(post.call_args.kwargs["json"]["model"], "qwen3.5:4b")
        self.assertFalse(post.call_args.kwargs["json"]["think"])
        self.assertEqual(post.call_args.kwargs["timeout"], 30)

    def test_offline_question_fallback_deduplicates_saved_rows_and_fills_to_ten(self):
        base_questions = [
            (
                "What does CPU stand for?",
                [
                    "Central Processing Unit",
                    "Central Power Unit",
                    "Computer Processing Utility",
                    "Control Program Unit",
                ],
                "Central Processing Unit",
            ),
            ("Which device stores frequently used data temporarily?", ["A", "B", "C", "D"], "A"),
            ("What does a web browser display?", ["A", "B", "C", "D"], "A"),
            ("What identifies a computer on a network?", ["A", "B", "C", "D"], "A"),
            ("Which part connects computer components?", ["A", "B", "C", "D"], "A"),
            ("What is a computer program?", ["A", "B", "C", "D"], "A"),
        ]
        for question_text, options, answer in base_questions:
            AIQuestion.objects.create(
                category="Science & Tech",
                subcategory="Computer Science",
                difficulty="Easy",
                question_text=question_text,
                options=options,
                answer=answer,
            )
        for _ in range(8):
            AIQuestion.objects.create(
                category="Science & Tech",
                subcategory="Computer Science",
                difficulty="Easy",
                question_text=base_questions[0][0],
                options=base_questions[0][1],
                answer=base_questions[0][2],
            )

        saved_row_count = AIQuestion.objects.count()
        with override_settings(AI_PROVIDER="offline", OPENAI_API_KEY=""):
            questions = generate_questions("Science & Tech", "Computer Science", "Easy", 10)

        self.assertEqual(len(questions), 10)
        self.assertEqual(len({item["question"].casefold() for item in questions}), 10)
        self.assertEqual(AIQuestion.objects.count(), saved_row_count)

    def test_question_generation_uses_saved_fallback_for_invalid_provider_content(self):
        saved = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="Saved question",
            options=["A", "B", "C", "D"],
            answer="A",
        )
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='[{"question":"bad","options":[],"answer":"x"}]'
                    )
                )
            ]
        )
        with (
            override_settings(AI_PROVIDER="openai", OPENAI_API_KEY="test-key"),
            patch("quizzes.services.ai_questions.OpenAI", return_value=client),
        ):
            questions = generate_questions("Science", "Physics", "Easy", 1)

        self.assertEqual(questions[0]["question"], saved.question_text)

    def test_question_generation_falls_back_after_provider_failure(self):
        client = Mock()
        client.chat.completions.create.side_effect = TimeoutError("offline")
        with (
            override_settings(AI_PROVIDER="openai", OPENAI_API_KEY="test-key"),
            patch("quizzes.services.ai_questions.OpenAI", return_value=client),
        ):
            questions = generate_questions("Science", "Physics", "Easy", 1, max_retries=1)

        self.assertEqual(len(questions), 1)
        self.assertIn("question", questions[0])

    def test_question_generation_rejects_invalid_counts(self):
        self.assertEqual(generate_questions("Science", "Physics", "Easy", 0), [])
        self.assertEqual(generate_questions("Science", "Physics", "Easy", 51), [])

    def test_ai_response_parser_accepts_fenced_json_and_rejects_bad_json(self):
        parsed = parse_ai_response_safely('```json\n[{"question": "Q"}]\n```')

        self.assertEqual(parsed, [{"question": "Q"}])
        self.assertEqual(parse_ai_response_safely("not json"), [])

    def test_explanation_uses_local_fallback_without_provider_key(self):
        with override_settings(AI_PROVIDER="offline", OPENAI_API_KEY=""):
            explanation = call_ai_explanation_api("Q", "right", "wrong")

        self.assertEqual(explanation, "The correct answer is: right")

    def test_explanation_uses_ollama(self):
        with (
            override_settings(AI_PROVIDER="ollama", OPENAI_API_KEY=""),
            patch(
                "quizzes.services.ai_utils.ollama_chat_completion",
                return_value="  The correct choice follows Newton's second law.  ",
            ) as provider,
        ):
            explanation = call_ai_explanation_api("Q", "right", "wrong")

        self.assertEqual(explanation, "The correct choice follows Newton's second law.")
        self.assertEqual(provider.call_args.kwargs["max_tokens"], 350)

    def test_explanation_uses_and_trims_provider_response(self):
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="  Correct because...  "))]
        )
        with (
            override_settings(AI_PROVIDER="openai", OPENAI_API_KEY="test-key"),
            patch("quizzes.services.ai_utils.OpenAI", return_value=client),
        ):
            explanation = call_ai_explanation_api("Q", "right", "wrong")

        self.assertEqual(explanation, "Correct because...")

    def test_explanation_falls_back_when_provider_fails_or_returns_empty(self):
        client = Mock()
        client.chat.completions.create.side_effect = RuntimeError("provider offline")
        with (
            override_settings(AI_PROVIDER="openai", OPENAI_API_KEY="test-key"),
            patch("quizzes.services.ai_utils.OpenAI", return_value=client),
        ):
            failed = call_ai_explanation_api("Q", "right", "wrong")
        self.assertEqual(failed, "The correct answer is: right")

        client.chat.completions.create.side_effect = None
        client.chat.completions.create.return_value = SimpleNamespace(choices=[])
        with (
            override_settings(AI_PROVIDER="openai", OPENAI_API_KEY="test-key"),
            patch("quizzes.services.ai_utils.OpenAI", return_value=client),
        ):
            empty = call_ai_explanation_api("Q", "right", "wrong")
        self.assertEqual(empty, "The correct answer is: right")


class QuizWorkflowTests(TestCase):
    password = "M0dern!Secure-Quiz-Value-2026"

    def setUp(self):
        self.user = User.objects.create_user("learner", password=self.password)
        self.other_user = User.objects.create_user("other", password=self.password)
        self.category = Category.objects.create(name="Science")
        self.subcategory = Subcategory.objects.create(
            name="Physics",
            category=self.category,
        )
        self.question = AIQuestion.objects.create(
            category=self.category.name,
            subcategory=self.subcategory.name,
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        self.attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category=self.category.name,
            subcategory=self.subcategory.name,
            difficulty="Easy",
        )
        self.client.force_login(self.user)

    def set_quiz_session(self, attempt=None, question_ids=None):
        session = self.client.session
        session["current_attempt_id"] = (attempt or self.attempt).pk
        session["quiz_question_ids"] = question_ids or [self.question.pk]
        session["ai_category"] = self.category.name
        session["ai_subcategory"] = self.subcategory.name
        session["ai_difficulty"] = "Easy"
        session["ai_num_questions"] = len(question_ids or [self.question.pk])
        session.save()

    def test_quiz_pages_require_authentication(self):
        self.client.logout()
        for route_name in ("quiz_start", "quiz_results", "quiz_submit"):
            with self.subTest(route=route_name):
                method = "post" if route_name == "quiz_submit" else "get"
                response = getattr(self.client, method)(reverse(route_name))
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("login"), response["Location"])

    def test_subcategory_selection_rejects_subcategory_from_another_category(self):
        other_category = Category.objects.create(name="History")
        other_subcategory = Subcategory.objects.create(
            name="Ancient Civilizations",
            category=other_category,
        )

        with patch("quizzes.views.generate_questions") as generate:
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": other_subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 1,
                },
            )

        self.assertEqual(response.status_code, 404)
        generate.assert_not_called()

    def test_subcategory_selection_rejects_unknown_difficulty(self):
        with patch("quizzes.views.generate_questions") as generate:
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": self.subcategory.pk,
                    "difficulty": "extreme",
                    "num_questions": 1,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose a valid difficulty.")
        generate.assert_not_called()

    def test_subcategory_selection_prepares_valid_questions(self):
        generated = [
            {
                "question": "Which unit measures force?",
                "options": ["Newtons", "Joules", "Watts", "Volts"],
                "answer": "Newtons",
            }
        ]
        with patch("quizzes.views.generate_questions", return_value=generated):
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": self.subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 1,
                },
            )

        self.assertRedirects(response, reverse("quiz_start"))
        saved_question = AIQuestion.objects.get(question_text=generated[0]["question"])
        self.assertEqual(self.client.session["quiz_question_ids"], [saved_question.pk])

    def test_subcategory_selection_prepares_ten_unique_offline_questions(self):
        category = Category.objects.create(name="Science & Tech")
        subcategory = Subcategory.objects.create(
            name="Computer Science",
            category=category,
        )

        with override_settings(AI_PROVIDER="offline", OPENAI_API_KEY=""):
            response = self.client.post(
                reverse("subcategory_selection", args=[category.pk]),
                {
                    "subcategory": subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 10,
                },
            )
            self.assertRedirects(response, reverse("quiz_start"))

        question_ids = self.client.session["quiz_question_ids"]
        selected = list(AIQuestion.objects.filter(pk__in=question_ids))
        self.assertEqual(len(question_ids), 10)
        self.assertEqual(len(selected), 10)
        self.assertEqual(len({question.question_text.casefold() for question in selected}), 10)

    def test_subcategory_selection_reuses_oldest_duplicate_question(self):
        duplicate = AIQuestion.objects.create(
            category=self.question.category,
            subcategory=self.question.subcategory,
            difficulty=self.question.difficulty,
            question_text=self.question.question_text,
            options=["Kilograms", "Joules", "Watts", "Volts"],
            answer="Kilograms",
        )
        generated = [
            {
                "question": self.question.question_text,
                "options": self.question.options,
                "answer": self.question.answer,
            }
        ]

        with patch("quizzes.views.generate_questions", return_value=generated):
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": self.subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 1,
                },
            )

        self.assertRedirects(response, reverse("quiz_start"))
        self.assertEqual(self.client.session["quiz_question_ids"], [self.question.pk])
        matching_questions = AIQuestion.objects.filter(pk__in=[self.question.pk, duplicate.pk])
        self.assertEqual(matching_questions.count(), 2)
        duplicate.refresh_from_db()
        self.assertEqual(duplicate.answer, "Kilograms")

    def test_subcategory_selection_rejects_fewer_unique_questions_than_requested(self):
        generated = [
            {
                "question": self.question.question_text,
                "options": self.question.options,
                "answer": self.question.answer,
            }
        ]
        with patch("quizzes.views.generate_questions", return_value=generated):
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": self.subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 10,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Only 1 unique question is available for this selection; you requested 10.",
        )
        self.assertNotIn("pending_quiz_question_ids", self.client.session)

    def test_subcategory_selection_rejects_more_than_50_questions(self):
        with patch("quizzes.views.generate_questions") as generate:
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": self.subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 51,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "between 1 and 50")
        generate.assert_not_called()

    def test_subcategory_selection_rejects_invalid_generated_question(self):
        with patch(
            "quizzes.views.generate_questions",
            return_value=[{"question": "Invalid", "options": ["A", "B"], "answer": "A"}],
        ):
            response = self.client.post(
                reverse("subcategory_selection", args=[self.category.pk]),
                {
                    "subcategory": self.subcategory.pk,
                    "difficulty": "Easy",
                    "num_questions": 1,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "returned invalid question data")
        self.assertFalse(
            AIQuestion.objects.filter(
                category=self.category.name,
                subcategory=self.subcategory.name,
                question_text="Invalid",
            ).exists()
        )

    def test_quiz_start_creates_attempt_and_keeps_selected_questions(self):
        session = self.client.session
        session.update(
            {
                "ai_category": self.category.name,
                "ai_subcategory": self.subcategory.name,
                "ai_difficulty": "Easy",
                "ai_num_questions": 1,
                "pending_quiz_question_ids": [self.question.pk],
            }
        )
        session.save()

        response = self.client.get(reverse("quiz_start"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_questions"], 1)
        self.assertEqual(UserQuizAttempt.objects.filter(user=self.user).count(), 2)
        self.assertEqual(self.client.session["quiz_question_ids"], [self.question.pk])

    def test_quiz_start_resumes_the_current_users_incomplete_attempt(self):
        session = self.client.session
        session.update(
            {
                "ai_category": self.category.name,
                "ai_subcategory": self.subcategory.name,
                "ai_difficulty": "Easy",
                "ai_num_questions": 1,
                "current_attempt_id": self.attempt.pk,
            }
        )
        session.save()

        response = self.client.get(reverse("quiz_start"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["attempt_id"], self.attempt.pk)
        self.assertEqual(UserQuizAttempt.objects.filter(user=self.user).count(), 1)

    def test_quiz_start_redirects_when_session_selection_is_invalid(self):
        response = self.client.get(reverse("quiz_start"))

        self.assertRedirects(response, reverse("categories"))

    def test_quiz_start_redirects_when_question_count_is_not_an_integer(self):
        session = self.client.session
        session.update(
            {
                "ai_category": self.category.name,
                "ai_subcategory": self.subcategory.name,
                "ai_difficulty": "Easy",
                "ai_num_questions": "invalid",
            }
        )
        session.save()

        response = self.client.get(reverse("quiz_start"))

        self.assertRedirects(response, reverse("categories"))

    def test_quiz_category_page_renders_for_authenticated_users(self):
        response = self.client.get(reverse("quiz_categories"))

        self.assertEqual(response.status_code, 200)

    def test_quiz_results_page_renders_for_attempt_owner(self):
        self.set_quiz_session()

        response = self.client.get(reverse("quiz_results"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.question.question_text)

    def test_quiz_results_redirects_without_session_attempt(self):
        response = self.client.get(reverse("quiz_results"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("quiz_start"))

    def test_seed_question_management_command_is_idempotent(self):
        call_command("seed_questions", verbosity=0)
        first_count = AIQuestion.objects.count()
        call_command("seed_questions", verbosity=0)

        self.assertEqual(first_count, len(QUESTION_BANK) + 1)
        self.assertEqual(AIQuestion.objects.count(), first_count)

    def test_quiz_submit_requires_post(self):
        response = self.client.get(reverse("quiz_submit"))

        self.assertEqual(response.status_code, 405)

    def test_correct_submission_saves_answer_and_score(self):
        self.set_quiz_session()

        response = self.client.post(
            reverse("quiz_submit"),
            {f"question_{self.question.pk}": "Newtons"},
        )

        self.assertRedirects(response, reverse("quiz_results"))
        self.attempt.refresh_from_db()
        self.assertTrue(self.attempt.completed)
        self.assertEqual(self.attempt.score_percentage, 100.0)
        saved_answer = UserAnswer.objects.get(attempt=self.attempt, question=self.question)
        self.assertTrue(saved_answer.is_correct)
        self.assertTrue(
            UserActivity.objects.filter(user=self.user, activity_type="Quiz Completed").exists()
        )

    def test_unanswered_quiz_completes_with_zero_score(self):
        self.set_quiz_session()

        response = self.client.post(reverse("quiz_submit"), {})

        self.assertRedirects(response, reverse("quiz_results"))
        self.attempt.refresh_from_db()
        self.assertTrue(self.attempt.completed)
        self.assertEqual(self.attempt.score_percentage, 0)
        self.assertFalse(UserAnswer.objects.filter(attempt=self.attempt).exists())

    def test_wrong_answer_submission_saves_explanation_and_search_reference(self):
        self.set_quiz_session()
        with patch(
            "quizzes.views.call_ai_explanation_api",
            return_value="Newtons measure force.",
        ) as explanation_call:
            response = self.client.post(
                reverse("quiz_submit"),
                {f"question_{self.question.pk}": "Joules"},
            )

        self.assertRedirects(response, reverse("quiz_results"))
        saved_answer = UserAnswer.objects.get(attempt=self.attempt, question=self.question)
        self.assertFalse(saved_answer.is_correct)
        self.assertEqual(saved_answer.explanation, "Newtons measure force.")
        self.assertIn("What+is+force+measured+in%3F", saved_answer.reference_link)
        explanation_call.assert_called_once()

    def test_submission_rejects_questions_outside_attempt_category(self):
        foreign_question = AIQuestion.objects.create(
            category="History",
            subcategory="Ancient Civilizations",
            difficulty="Easy",
            question_text="When did the Roman Empire fall?",
            options=["476", "410", "1453", "800"],
            answer="476",
        )
        self.set_quiz_session(question_ids=[foreign_question.pk])

        response = self.client.post(
            reverse("quiz_submit"),
            {f"question_{foreign_question.pk}": "476"},
        )

        self.assertEqual(response.status_code, 400)
        self.attempt.refresh_from_db()
        self.assertFalse(self.attempt.completed)
        self.assertFalse(UserAnswer.objects.filter(attempt=self.attempt).exists())

    def test_submission_rejects_answers_not_in_the_question_options(self):
        self.set_quiz_session()

        response = self.client.post(
            reverse("quiz_submit"),
            {f"question_{self.question.pk}": "Administrator"},
        )

        self.assertEqual(response.status_code, 400)
        self.attempt.refresh_from_db()
        self.assertFalse(self.attempt.completed)

    def test_completed_attempt_cannot_be_submitted_twice(self):
        self.attempt.completed = True
        self.attempt.score_percentage = 75
        self.attempt.save(update_fields=["completed", "score_percentage"])
        self.set_quiz_session()

        response = self.client.post(
            reverse("quiz_submit"),
            {f"question_{self.question.pk}": "Joules"},
        )

        self.assertRedirects(response, reverse("quiz_results"))
        self.attempt.refresh_from_db()
        self.assertEqual(self.attempt.score_percentage, 75)
        self.assertFalse(UserAnswer.objects.filter(attempt=self.attempt).exists())

    def test_results_are_scoped_to_the_active_user(self):
        other_attempt = UserQuizAttempt.objects.create(
            user=self.other_user,
            category=self.category.name,
            subcategory=self.subcategory.name,
            difficulty="Easy",
            completed=True,
        )
        session = self.client.session
        session["current_attempt_id"] = other_attempt.pk
        session["quiz_question_ids"] = [self.question.pk]
        session.save()

        response = self.client.get(reverse("quiz_results"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("quiz_start"))

    def test_history_page_renders_for_authenticated_user(self):
        response = self.client.get(reverse("history"))

        self.assertEqual(response.status_code, 200)

    def test_explanation_api_rejects_malformed_json(self):
        for body in ("{invalid", "[]"):
            with self.subTest(body=body):
                response = self.client.post(
                    reverse("generate_explanation_ajax"),
                    data=body,
                    content_type="application/json",
                )

                self.assertEqual(response.status_code, 400)
                self.assertFalse(response.json()["success"])

    def test_explanation_api_rejects_missing_and_unknown_answer_ids(self):
        missing = self.client.post(
            reverse("generate_explanation_ajax"),
            data=json.dumps({}),
            content_type="application/json",
        )
        unknown = self.client.post(
            reverse("generate_explanation_ajax"),
            data=json.dumps({"answer_id": 999999}),
            content_type="application/json",
        )

        self.assertEqual(missing.status_code, 400)
        self.assertEqual(unknown.status_code, 404)

    def test_explanation_api_hides_another_users_answer(self):
        other_attempt = UserQuizAttempt.objects.create(
            user=self.other_user,
            category=self.category.name,
            subcategory=self.subcategory.name,
            difficulty="Easy",
        )
        other_answer = UserAnswer.objects.create(
            attempt=other_attempt,
            question=self.question,
            user_answer="Joules",
        )

        response = self.client.post(
            reverse("generate_explanation_ajax"),
            data=json.dumps({"answer_id": other_answer.pk}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)

    def test_explanation_api_caches_the_generated_explanation(self):
        answer = UserAnswer.objects.create(
            attempt=self.attempt,
            question=self.question,
            user_answer="Joules",
        )
        payload = json.dumps({"answer_id": answer.pk})
        with patch(
            "quizzes.views.call_ai_explanation_api", return_value="Because force uses newtons."
        ) as ai_call:
            first_response = self.client.post(
                reverse("generate_explanation_ajax"),
                data=payload,
                content_type="application/json",
            )
            second_response = self.client.post(
                reverse("generate_explanation_ajax"),
                data=payload,
                content_type="application/json",
            )

        self.assertEqual(first_response.status_code, 200)
        self.assertFalse(first_response.json()["cached"])
        self.assertEqual(second_response.status_code, 200)
        self.assertTrue(second_response.json()["cached"])
        ai_call.assert_called_once()

    def test_explanation_api_reports_provider_failure(self):
        answer = UserAnswer.objects.create(
            attempt=self.attempt,
            question=self.question,
            user_answer="Joules",
        )
        with patch(
            "quizzes.views.call_ai_explanation_api",
            side_effect=RuntimeError("provider unavailable"),
        ):
            response = self.client.post(
                reverse("generate_explanation_ajax"),
                data=json.dumps({"answer_id": answer.pk}),
                content_type="application/json",
            )

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.json()["success"])
